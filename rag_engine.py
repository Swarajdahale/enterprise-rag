"""
RAG Pipeline Engine
Orchestrates: intent detection → source routing → retrieval → RBAC filtering → generation
"""

import os
import re
from typing import List, Dict, Any

from groq import Groq
from dotenv import load_dotenv

from rbac import RBACEngine, User, AccessDecision
from data_loader import VectorStore

load_dotenv()  # loads GROQ_API_KEY from .env

# ── Model config ──────────────────────────────────────────────────────────────
GROQ_MODEL = "llama-3.3-70b-versatile"   # free tier, strong reasoning

# ── Intent / Query Router ─────────────────────────────────────────────────────

TOPIC_PATTERNS = {
    "hr":        r"\b(leave|vacation|holiday|handbook|onboard|recruit|salary|compens|benefit|employee)\b",
    "finance":   r"\b(revenue|budget|expense|transaction|financial|profit|cost|spend|reimburse|invoice)\b",
    "it":        r"\b(security|password|vpn|infrastructure|cloud|server|incident|alert|network|device|aws|eks)\b",
    "legal":     r"\b(gdpr|compliance|legal|contract|regulation|dpa|data protection|breach|dpo)\b",
    "operations":r"\b(ops|operation|playbook|outage|sev|severity|post.?mortem|project|deployment)\b",
    "logs":      r"\b(log|audit|alert|metric|event|access|login|anomaly|detection)\b",
    "structured":r"\b(employee list|transaction|project list|csv|database|record|how many|count|average)\b",
}

def detect_intent(query: str) -> List[str]:
    """Return ranked list of relevant topic areas for routing."""
    q = query.lower()
    matched = []
    for topic, pattern in TOPIC_PATTERNS.items():
        if re.search(pattern, q, re.IGNORECASE):
            matched.append(topic)
    return matched if matched else ["general"]

def map_intent_to_sources(intents: List[str], accessible: Dict[str, List[str]]) -> List[str]:
    """Map detected intents to source files the user can access."""
    intent_source_map = {
        "hr":         ["hr_employee_handbook.txt", "hr_salary_bands_2024.txt",
                       "hr_recruitment_process.txt", "employees.csv"],
        "finance":    ["finance_q3_2024_report.txt", "finance_expense_policy.txt",
                       "transactions.csv"],
        "it":         ["it_security_policy.txt", "it_infrastructure_overview.txt",
                       "audit_logs.json", "security_alerts.json", "system_metrics.json"],
        "legal":      ["legal_compliance_gdpr.txt"],
        "operations": ["ops_incident_playbook.txt", "projects.csv"],
        "logs":       ["audit_logs.json", "security_alerts.json", "system_metrics.json"],
        "structured": ["employees.csv", "transactions.csv", "projects.csv"],
        "general":    [],  # search all
    }

    all_accessible = (
        accessible.get("documents", [])
        + accessible.get("structured", [])
        + accessible.get("logs", [])
    )

    candidate_sources: List[str] = []
    for intent in intents:
        candidate_sources.extend(intent_source_map.get(intent, []))

    if not candidate_sources:
        return all_accessible

    return [s for s in candidate_sources if s in all_accessible] or all_accessible


# ── Confidence estimator ─────────────────────────────────────────────────────

def compute_confidence(chunks: List[Dict]) -> str:
    if not chunks:
        return "LOW (no supporting sources found)"
    avg_score = sum(c["score"] for c in chunks) / len(chunks)
    if avg_score >= 0.75:
        return f"HIGH ({avg_score:.2f})"
    elif avg_score >= 0.50:
        return f"MEDIUM ({avg_score:.2f})"
    else:
        return f"LOW ({avg_score:.2f})"


# ── Prompt builder ────────────────────────────────────────────────────────────

def build_prompt(query: str, chunks: List[Dict], user: User) -> str:
    context_blocks = []
    for i, c in enumerate(chunks, 1):
        src  = c["metadata"].get("source", "unknown")
        dept = c["metadata"].get("department", "")
        cls_ = c["metadata"].get("classification", "")
        score = c["score"]
        context_blocks.append(
            f"[SOURCE {i}: {src} | dept={dept} | class={cls_} | relevance={score}]\n{c['text'][:800]}"
        )

    context_str = "\n\n---\n\n".join(context_blocks)

    return f"""You are a secure enterprise AI assistant for Acme Corporation.

USER PROFILE:
- Name: {user.name}
- Role: {user.role}
- Department: {user.department}

STRICT RULES:
1. Answer ONLY using the provided context below. Do NOT use external knowledge.
2. If the answer is not in the context, say: "I don't have enough information in the available sources to answer this question."
3. Cite every factual claim with [SOURCE N] where N is the source number.
4. NEVER reveal data from sources not in the context.
5. NEVER speculate or hallucinate figures, names, or policies.
6. If a question involves sensitive data you're not sure about, recommend the user contact the relevant department.

RETRIEVED CONTEXT:
{context_str}

USER QUESTION: {query}

Provide a clear, grounded answer with source citations. End with a brief "Sources Used:" list."""


# ── RAG Engine ────────────────────────────────────────────────────────────────

class RAGEngine:
    def __init__(self, vector_store: VectorStore, rbac: RBACEngine):
        self.vs   = vector_store
        self.rbac = rbac
        self.client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    def query(self, query: str, username: str) -> Dict[str, Any]:
        # 1 ── Authenticate user
        user = self.rbac.get_user(username)
        if not user:
            return {
                "answer": f"User '{username}' not found. Please log in with a valid account.",
                "sources": [],
                "confidence": "N/A",
                "access_granted": False,
                "denied_reason": "Unknown user",
            }

        # 2 ── Sensitivity / RBAC pre-check
        decision: AccessDecision = self.rbac.check_query_sensitivity(user, query)
        if not decision.granted:
            self.rbac.audit_log(user, query, decision, [])
            return {
                "answer": f"🔒 Access Denied: {decision.reason}",
                "sources": [],
                "confidence": "N/A",
                "access_granted": False,
                "denied_reason": decision.reason,
            }

        # 3 ── Intent detection + source routing
        intents  = detect_intent(query)
        accessible = self.rbac.get_accessible_sources(user)
        routed_sources = map_intent_to_sources(intents, accessible)

        # 4 ── Semantic retrieval
        raw_chunks = self.vs.query(
            query_text=query,
            n_results=10,
            source_filter=routed_sources if routed_sources else None,
        )

        # 5 ── RBAC post-filter (belt-and-suspenders)
        filtered_chunks = self.rbac.filter_chunks(user, raw_chunks)
        top_chunks = filtered_chunks[:3]

        # 6 ── Generate answer via Groq
        if not top_chunks:
            answer = ("I couldn't find any relevant information in the sources "
                      "you have access to. Try rephrasing your question or contact "
                      "the relevant department directly.")
            confidence = "LOW (no sources retrieved)"
        else:
            prompt = build_prompt(query, top_chunks, user)
            response = self.client.chat.completions.create(
                model=GROQ_MODEL,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
            answer = response.choices[0].message.content
            confidence = compute_confidence(top_chunks)

        # 7 ── Build citation list
        sources_used = list({
            f"{c['metadata'].get('source','?')} [score={c['score']}]"
            for c in top_chunks
        })

        decision_granted = AccessDecision(granted=True, reason="Access granted")
        self.rbac.audit_log(user, query, decision_granted, sources_used)

        return {
            "answer": answer,
            "sources": sources_used,
            "confidence": confidence,
            "access_granted": True,
            "intents_detected": intents,
            "sources_searched": routed_sources,
            "chunks_retrieved": len(raw_chunks),
            "chunks_after_rbac": len(filtered_chunks),
        }
