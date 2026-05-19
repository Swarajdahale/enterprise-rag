"""
Enterprise RAG System – FastAPI Application
Endpoints: /query, /users, /health, /sources
"""

import os
import sys
import time
from contextlib import asynccontextmanager
from typing import Optional

from dotenv import load_dotenv
load_dotenv()  # must run before any module that needs env vars

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

sys.path.insert(0, os.path.dirname(__file__))

from synthetic_data import generate_all
from data_loader import build_vector_store
from rbac import RBACEngine
from rag_engine import RAGEngine

# Global singletons
_vector_store = None
_rbac         = None
_rag          = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global _vector_store, _rbac, _rag

    print("\n=== Enterprise RAG System Starting ===")
    generate_all()
    _vector_store = build_vector_store()
    _rbac = RBACEngine()
    _rag = RAGEngine(_vector_store, _rbac)
    print("=== System Ready ===\n")
    yield
    print("=== Shutting down ===")


app = FastAPI(
    title="Enterprise RAG Intelligence System",
    description="Secure, context-aware RAG with RBAC for enterprise data silos",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request / Response models ─────────────────────────────────────────────────

class QueryRequest(BaseModel):
    query: str
    username: str

class QueryResponse(BaseModel):
    answer: str
    sources: list
    confidence: str
    access_granted: bool
    intents_detected: list = []
    sources_searched: list = []
    chunks_retrieved: int  = 0
    chunks_after_rbac: int = 0
    denied_reason: Optional[str] = None
    latency_ms: float = 0.0


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "chunks_indexed": _vector_store.count() if _vector_store else 0,
        "system": "Enterprise RAG Intelligence System v1.0",
    }


@app.get("/users")
def list_users():
    if not _rbac:
        raise HTTPException(503, "System not ready")
    return {
        "users": [
            {"username": u.username, "role": u.role, "department": u.department, "name": u.name}
            for u in _rbac.users.values()
        ],
        "note": "Use any username in /query to test RBAC enforcement",
    }


@app.get("/sources/{username}")
def list_sources(username: str):
    if not _rbac:
        raise HTTPException(503, "System not ready")
    user = _rbac.get_user(username)
    if not user:
        raise HTTPException(404, f"User '{username}' not found")
    return {
        "username": username,
        "role": user.role,
        "accessible_sources": _rbac.get_accessible_sources(user),
    }


@app.post("/query", response_model=QueryResponse)
def query_rag(req: QueryRequest):
    if not _rag:
        raise HTTPException(503, "System not initialised yet")
    if not req.query.strip():
        raise HTTPException(400, "Query cannot be empty")

    t0 = time.time()
    result = _rag.query(req.query, req.username)
    latency = round((time.time() - t0) * 1000, 1)

    return QueryResponse(
        answer=result["answer"],
        sources=result["sources"],
        confidence=result["confidence"],
        access_granted=result["access_granted"],
        intents_detected=result.get("intents_detected", []),
        sources_searched=result.get("sources_searched", []),
        chunks_retrieved=result.get("chunks_retrieved", 0),
        chunks_after_rbac=result.get("chunks_after_rbac", 0),
        denied_reason=result.get("denied_reason"),
        latency_ms=latency,
    )


@app.get("/demo")
def demo_queries():
    return {
        "demo_scenarios": [
            {
                "scenario": "Employee accesses general HR policy",
                "username": "grace_employee",
                "query": "What is the annual leave policy?",
                "expected": "Access granted – general HR info",
            },
            {
                "scenario": "Employee tries to access confidential salary data",
                "username": "grace_employee",
                "query": "What are the salary bands for each grade?",
                "expected": "Access DENIED – salary data restricted to HR/Admin",
            },
            {
                "scenario": "HR manager accesses salary bands",
                "username": "bob_hr",
                "query": "What are the salary bands for each grade?",
                "expected": "Access granted – HR role can see salary data",
            },
            {
                "scenario": "Finance accesses Q3 financial report",
                "username": "carol_finance",
                "query": "What was our EBITDA margin in Q3 2024?",
                "expected": "Access granted – finance role sees financial reports",
            },
            {
                "scenario": "IT accesses security alerts",
                "username": "dave_it",
                "query": "Were there any brute force attempts recently?",
                "expected": "Access granted – IT can see security alerts",
            },
            {
                "scenario": "Employee tries to access infrastructure details",
                "username": "grace_employee",
                "query": "What is our VPC CIDR range and Kubernetes version?",
                "expected": "Access DENIED – infrastructure is IT restricted",
            },
            {
                "scenario": "Admin cross-source query",
                "username": "alice_admin",
                "query": "Summarise our GDPR compliance status and any recent security incidents",
                "expected": "Access granted – admin sees all sources",
            },
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
