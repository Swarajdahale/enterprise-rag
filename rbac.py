"""
Role-Based Access Control (RBAC) Engine
Enforces strict data access permissions per user role
"""

import json
import os
from typing import List, Optional
from dataclasses import dataclass, field

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
POLICY_PATH = os.path.join(BASE_DIR, "data", "access_policies.json")

# ── Data classes ─────────────────────────────────────────────────────────────

@dataclass
class User:
    user_id: str
    username: str
    role: str
    department: str
    name: str

@dataclass
class AccessDecision:
    granted: bool
    reason: str
    filtered_sources: List[str] = field(default_factory=list)
    redacted_fields: List[str] = field(default_factory=list)

# ── RBAC Engine ───────────────────────────────────────────────────────────────

class RBACEngine:
    def __init__(self):
        self._load_policies()

    def _load_policies(self):
        if not os.path.exists(POLICY_PATH):
            raise FileNotFoundError(
                f"Access policies not found at {POLICY_PATH}. "
                "Run synthetic_data.py first."
            )
        with open(POLICY_PATH) as f:
            policies = json.load(f)

        self.users: dict[str, User] = {}
        for u in policies["users"]:
            self.users[u["username"]] = User(**u)

        self.role_hierarchy: dict[str, List[str]] = policies["role_hierarchy"]
        self.doc_permissions: dict[str, List[str]]  = policies["data_source_permissions"]["documents"]
        self.struct_permissions: dict[str, List[str]] = policies["data_source_permissions"]["structured"]
        self.log_permissions: dict[str, List[str]]   = policies["data_source_permissions"]["logs"]
        self.query_restrictions: dict[str, List[str]] = policies["query_restrictions"]

    def get_user(self, username: str) -> Optional[User]:
        return self.users.get(username)

    def get_effective_roles(self, role: str) -> List[str]:
        """Return all roles the given role has access to (hierarchy)."""
        return self.role_hierarchy.get(role, [role])

    def can_access_source(self, user: User, source_name: str, source_type: str) -> bool:
        """Check if a user can access a specific data source."""
        perm_map = {
            "document": self.doc_permissions,
            "structured": self.struct_permissions,
            "log": self.log_permissions,
        }.get(source_type, {})

        allowed_roles = perm_map.get(source_name, ["employee"])
        effective = self.get_effective_roles(user.role)
        return any(r in allowed_roles for r in effective)

    def filter_chunks(self, user: User, chunks: List[dict]) -> List[dict]:
        """Remove chunks from sources the user cannot access."""
        allowed = []
        denied_sources = set()

        for chunk in chunks:
            src_name = chunk.get("metadata", {}).get("source", "")
            src_type = chunk.get("metadata", {}).get("type", "document")

            if self.can_access_source(user, src_name, src_type):
                allowed.append(chunk)
            else:
                denied_sources.add(src_name)

        if denied_sources:
            print(f"[RBAC] Filtered {len(denied_sources)} source(s) for user "
                  f"'{user.username}' (role={user.role}): {denied_sources}")
        return allowed

    def check_query_sensitivity(self, user: User, query: str) -> AccessDecision:
        """Detect if query touches restricted topics and decide access."""
        query_lower = query.lower()

        topic_keywords = {
            "salary": ["salary", "pay", "compensation", "wage", "grade", "band", "earning"],
            "financial_details": ["revenue", "profit", "ebitda", "financial report",
                                  "earnings", "net income", "q3", "q4", "guidance"],
            "security_infrastructure": ["vpc", "cidr", "subnet", "firewall", "vault",
                                        "eks", "kubernetes", "aws", "infrastructure"],
            "legal_documents": ["gdpr", "dpa", "data protection", "breach notification",
                                "regulatory", "dpo"],
            "employee_pii": ["social security", "ssn", "personal address", "medical",
                             "bank account"],
        }

        effective_roles = self.get_effective_roles(user.role)

        for topic, keywords in topic_keywords.items():
            if any(kw in query_lower for kw in keywords):
                allowed = self.query_restrictions.get(topic, ["employee"])
                if not any(r in allowed for r in effective_roles):
                    return AccessDecision(
                        granted=False,
                        reason=f"Your role '{user.role}' does not have access to "
                               f"'{topic}' information. Contact your administrator.",
                    )

        return AccessDecision(granted=True, reason="Access granted")

    def get_accessible_sources(self, user: User) -> dict:
        """Return all sources accessible to a user, grouped by type."""
        effective = self.get_effective_roles(user.role)

        def accessible(perm_map):
            return [src for src, roles in perm_map.items()
                    if any(r in roles for r in effective)]

        return {
            "documents":  accessible(self.doc_permissions),
            "structured": accessible(self.struct_permissions),
            "logs":       accessible(self.log_permissions),
        }

    def audit_log(self, user: User, query: str, decision: AccessDecision, sources_used: List[str]):
        """Simple console audit trail (production: write to SIEM)."""
        print(
            f"[AUDIT] user={user.username} role={user.role} "
            f"granted={decision.granted} "
            f"sources={sources_used} "
            f"query_preview={query[:60]!r}"
        )
