"""
Data Loader – ingests multi-format enterprise data and builds a ChromaDB vector store.
Supports: plain-text docs, CSV, JSON logs.
"""

import os
import json
import csv
import re
from typing import List, Dict, Any

import chromadb
from chromadb.utils import embedding_functions

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR  = os.path.join(BASE_DIR, "data")
DOCS_DIR  = os.path.join(DATA_DIR, "documents")
STRUCT_DIR = os.path.join(DATA_DIR, "structured")
LOGS_DIR  = os.path.join(DATA_DIR, "logs")

# Metadata about documents (keeps doc_permissions separate from runtime loader)
DOCUMENT_METADATA = {
    "hr_employee_handbook.txt":    {"department": "HR",      "classification": "internal",     "type": "document"},
    "hr_salary_bands_2024.txt":    {"department": "HR",      "classification": "confidential", "type": "document"},
    "hr_recruitment_process.txt":  {"department": "HR",      "classification": "internal",     "type": "document"},
    "finance_q3_2024_report.txt":  {"department": "Finance", "classification": "confidential", "type": "document"},
    "finance_expense_policy.txt":  {"department": "Finance", "classification": "internal",     "type": "document"},
    "it_security_policy.txt":      {"department": "IT",      "classification": "internal",     "type": "document"},
    "it_infrastructure_overview.txt": {"department": "IT",   "classification": "restricted",   "type": "document"},
    "legal_compliance_gdpr.txt":   {"department": "Legal",   "classification": "confidential", "type": "document"},
    "ops_incident_playbook.txt":   {"department": "Operations", "classification": "internal",  "type": "document"},
}


# ── Chunking ──────────────────────────────────────────────────────────────────

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 80) -> List[str]:
    """Split text into overlapping chunks."""
    words  = text.split()
    chunks = []
    start  = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        start += chunk_size - overlap
    return chunks


# ── Loaders ───────────────────────────────────────────────────────────────────

def load_text_documents() -> List[Dict[str, Any]]:
    chunks = []
    if not os.path.isdir(DOCS_DIR):
        return chunks

    for filename in os.listdir(DOCS_DIR):
        if not filename.endswith(".txt"):
            continue
        path = os.path.join(DOCS_DIR, filename)
        with open(path) as f:
            text = f.read()

        meta = DOCUMENT_METADATA.get(filename, {
            "department": "General",
            "classification": "internal",
            "type": "document",
        })

        for i, chunk in enumerate(chunk_text(text)):
            chunks.append({
                "text": chunk,
                "metadata": {
                    "source": filename,
                    "type": "document",
                    "chunk_index": i,
                    **meta,
                },
            })

    print(f"[Loader] Text documents → {len(chunks)} chunks")
    return chunks


def load_csv_files() -> List[Dict[str, Any]]:
    chunks = []
    if not os.path.isdir(STRUCT_DIR):
        return chunks

    csv_meta = {
        "employees.csv":    {"department": "HR",      "classification": "confidential", "type": "structured"},
        "transactions.csv": {"department": "Finance", "classification": "confidential", "type": "structured"},
        "projects.csv":     {"department": "Operations", "classification": "internal", "type": "structured"},
    }

    for filename in os.listdir(STRUCT_DIR):
        if not filename.endswith(".csv"):
            continue
        path = os.path.join(STRUCT_DIR, filename)
        meta = csv_meta.get(filename, {"department": "General", "classification": "internal", "type": "structured"})

        rows = []
        with open(path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(row)

        # Aggregate rows into text chunks (50 rows each)
        batch_size = 50
        for batch_start in range(0, len(rows), batch_size):
            batch = rows[batch_start: batch_start + batch_size]
            text  = f"Dataset: {filename}\n"
            text += "\n".join(", ".join(f"{k}={v}" for k, v in row.items()) for row in batch)

            chunks.append({
                "text": text,
                "metadata": {
                    "source": filename,
                    "chunk_index": batch_start // batch_size,
                    **meta,
                },
            })

    print(f"[Loader] CSV files → {len(chunks)} chunks")
    return chunks


def load_json_logs() -> List[Dict[str, Any]]:
    chunks = []
    if not os.path.isdir(LOGS_DIR):
        return chunks

    log_meta = {
        "audit_logs.json":      {"department": "IT",       "classification": "confidential", "type": "log"},
        "security_alerts.json": {"department": "IT",       "classification": "restricted",   "type": "log"},
        "system_metrics.json":  {"department": "IT",       "classification": "internal",     "type": "log"},
    }

    for filename in os.listdir(LOGS_DIR):
        if not filename.endswith(".json"):
            continue
        path = os.path.join(LOGS_DIR, filename)
        meta = log_meta.get(filename, {"department": "IT", "classification": "internal", "type": "log"})

        with open(path) as f:
            data = json.load(f)

        if not isinstance(data, list):
            data = [data]

        # 20 log entries per chunk
        batch_size = 20
        for i in range(0, len(data), batch_size):
            batch = data[i: i + batch_size]
            text  = f"Log file: {filename}\n"
            text += "\n".join(json.dumps(entry) for entry in batch)

            chunks.append({
                "text": text,
                "metadata": {
                    "source": filename,
                    "chunk_index": i // batch_size,
                    **meta,
                },
            })

    print(f"[Loader] JSON logs → {len(chunks)} chunks")
    return chunks


# ── Vector Store ──────────────────────────────────────────────────────────────

class VectorStore:
    COLLECTION_NAME = "enterprise_rag"

    def __init__(self):
        self.client = chromadb.Client()           # in-memory; swap for PersistentClient in prod
        self.ef = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"        # fast, good quality for enterprise text
        )
        self.collection = self.client.get_or_create_collection(
            name=self.COLLECTION_NAME,
            embedding_function=self.ef,
            metadata={"hnsw:space": "cosine"},
        )

    def ingest(self, chunks: List[Dict[str, Any]]):
        if not chunks:
            return

        documents = [c["text"]     for c in chunks]
        metadatas = [c["metadata"] for c in chunks]
        ids       = [
            f"{m.get('source','src')}__chunk{m.get('chunk_index',i)}"
            for i, m in enumerate(metadatas)
        ]

        # De-duplicate IDs (ChromaDB raises on dups)
        seen, u_docs, u_meta, u_ids = set(), [], [], []
        for doc, meta, _id in zip(documents, metadatas, ids):
            if _id not in seen:
                seen.add(_id)
                u_docs.append(doc)
                u_meta.append(meta)
                u_ids.append(_id)

        BATCH = 100
        for start in range(0, len(u_ids), BATCH):
            self.collection.add(
                documents=u_docs[start: start + BATCH],
                metadatas=u_meta[start: start + BATCH],
                ids=u_ids[start: start + BATCH],
            )

        print(f"[VectorStore] Ingested {len(u_ids)} unique chunks")

    def query(self, query_text: str, n_results: int = 10,
              source_filter: List[str] | None = None) -> List[Dict[str, Any]]:
        """Semantic search; optionally restrict to allowed sources."""
        where = None
        if source_filter:
            if len(source_filter) == 1:
                where = {"source": {"$eq": source_filter[0]}}
            else:
                where = {"source": {"$in": source_filter}}

        kwargs: dict = dict(
            query_texts=[query_text],
            n_results=min(n_results, self.collection.count() or 1),
            include=["documents", "metadatas", "distances"],
        )
        if where:
            kwargs["where"] = where

        results = self.collection.query(**kwargs)

        chunks = []
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            chunks.append({
                "text": doc,
                "metadata": meta,
                "score": round(1 - dist, 4),   # cosine similarity
            })

        # Sort by score descending
        chunks.sort(key=lambda x: x["score"], reverse=True)
        return chunks

    def count(self) -> int:
        return self.collection.count()


# ── Build store ───────────────────────────────────────────────────────────────

def build_vector_store() -> VectorStore:
    print("\n[DataLoader] Building vector store …")
    store  = VectorStore()
    chunks = (
        load_text_documents()
        + load_csv_files()
        + load_json_logs()
    )
    store.ingest(chunks)
    print(f"[DataLoader] Total chunks indexed: {store.count()}\n")
    return store
