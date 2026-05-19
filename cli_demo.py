"""
CLI Demo – Enterprise RAG Intelligence System
Run standalone without FastAPI to verify the pipeline works.
Usage: python cli_demo.py
"""

import os
import sys
from dotenv import load_dotenv
load_dotenv()  # loads GROQ_API_KEY from .env

sys.path.insert(0, os.path.dirname(__file__))

from synthetic_data import generate_all
from data_loader import build_vector_store
from rbac import RBACEngine
from rag_engine import RAGEngine

DEMO_QUERIES = [
    # (username, query, description)
    ("grace_employee", "What is the annual leave policy?",
     "Employee → general HR (should work)"),
    ("grace_employee", "What are the salary bands for each grade?",
     "Employee → confidential salary (should be DENIED)"),
    ("bob_hr",         "What are the salary bands for Grade 6 and 7?",
     "HR → salary bands (should work)"),
    ("carol_finance",  "What was our EBITDA margin in Q3 2024?",
     "Finance → financial report (should work)"),
    ("dave_it",        "Were there any brute force or critical security alerts recently?",
     "IT → security alerts (should work)"),
    ("grace_employee", "What is our VPC CIDR range and Kubernetes version?",
     "Employee → restricted infrastructure (should be DENIED)"),
    ("alice_admin",    "Summarise our GDPR compliance status and any recent security incidents.",
     "Admin → cross-source query (should work)"),
    ("henry_exec",     "What was the Q3 2024 revenue and what is the Q4 guidance?",
     "Executive → financial data (should work)"),
]

def separator(char="─", width=70):
    print(char * width)

def main():
    print("\n" + "═"*70)
    print("  ENTERPRISE RAG INTELLIGENCE SYSTEM – CLI DEMO")
    print("═"*70 + "\n")

    generate_all()
    vs   = build_vector_store()
    rbac = RBACEngine()
    rag  = RAGEngine(vs, rbac)

    for i, (username, query, desc) in enumerate(DEMO_QUERIES, 1):
        separator()
        user = rbac.get_user(username)
        print(f"[{i}/{len(DEMO_QUERIES)}] {desc}")
        print(f"  User  : {username} (role={user.role if user else '?'})")
        print(f"  Query : {query}")
        separator("·")

        result = rag.query(query, username)

        if not result["access_granted"]:
            print(f"  🔒 ACCESS DENIED: {result['denied_reason']}")
        else:
            print(f"  ✅ Access Granted")
            print(f"  Confidence    : {result['confidence']}")
            print(f"  Intents       : {result.get('intents_detected', [])}")
            print(f"  Sources hit   : {result.get('chunks_after_rbac', 0)} chunks")
            print(f"\n  ANSWER:\n")
            for line in result["answer"].split("\n"):
                print(f"    {line}")
            print(f"\n  SOURCES: {result['sources']}")

        print()

    separator("═")
    print("  Demo complete. Run `python main.py` to start the FastAPI server.")
    separator("═")

if __name__ == "__main__":
    main()
