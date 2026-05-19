# Enterprise RAG Intelligence System

A production-grade Retrieval-Augmented Generation (RAG) pipeline with strict Role-Based Access Control (RBAC) for enterprise data silos.

## Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                    ENTERPRISE RAG SYSTEM                          │
│                                                                   │
│  ┌─────────┐    ┌──────────┐    ┌─────────────┐    ┌──────────┐ │
│  │  User   │───▶│  RBAC    │───▶│   Intent    │───▶│ Semantic │ │
│  │  Query  │    │  Check   │    │  Detection  │    │ Retrieval│ │
│  └─────────┘    └──────────┘    └─────────────┘    └──────────┘ │
│                      │                                    │       │
│               Access Denied                        ┌──────▼────┐ │
│                   Response                         │ RBAC Post │ │
│                                                    │  Filter   │ │
│  ┌─────────────────────────┐                       └──────┬────┘ │
│  │  Multi-Format Data      │                              │       │
│  │  · Text Docs            │                       ┌──────▼────┐ │
│  │  · CSV / Structured     │                       │  Groq LLM │ │
│  │  · JSON Logs / Alerts   │                       │  (free)   │ │
│  └─────────────────────────┘                       └──────┬────┘ │
│                                                           │       │
│  ┌─────────────────────────┐                      ┌──────▼────┐  │
│  │  ChromaDB Vector Store  │                      │  Grounded │  │
│  │  (sentence-transformers)│                      │  Response │  │
│  └─────────────────────────┘                      └───────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

## Tech Stack (100% Free & Open Source)

| Component | Library | Cost |
|---|---|---|
| LLM | Groq API (llama-3.3-70b-versatile) | Free tier |
| Vector DB | ChromaDB | Free / OSS |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) | Free / local |
| API server | FastAPI + uvicorn | Free / OSS |
| Dataset | Auto-generated via synthetic_data.py | Free |

## Project Structure

```
enterprise_rag/
├── main.py              # FastAPI app (all endpoints)
├── rag_engine.py        # Core RAG pipeline (uses Groq)
├── rbac.py              # RBAC engine + access decisions
├── data_loader.py       # Multi-format loader + ChromaDB vector store
├── synthetic_data.py    # Synthetic enterprise dataset generator
├── cli_demo.py          # CLI demo runner
├── demo_ui.html         # Browser chat interface
├── requirements.txt
├── .env.example         # Copy to .env and add your key
├── .gitignore           # Excludes .env and data/ from git
└── data/                # Auto-generated on first run (gitignored)
    ├── documents/
    ├── structured/
    ├── logs/
    └── access_policies.json
```

## Quick Start

### 1. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows:
```bash
venv\Scripts\activate
```

Mac/Linux:
```bash
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal line.

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

> If you get a NumPy/ChromaDB error, run:
> ```bash
> pip uninstall chromadb numpy -y
> pip install chromadb==0.4.24 numpy==1.26.4
> ```

### 3. Get a free Groq API key

1. Go to https://console.groq.com
2. Sign up (free, no credit card needed)
3. Click **API Keys** in the left sidebar
4. Click **Create API Key**, copy it (starts with `gsk_...`)

### 4. Set your API key

Create a `.env` file in the project root:
```
GROQ_API_KEY=gsk_your_actual_key_here
```

> **Never commit `.env` to git.** It is already in `.gitignore`.

### 5a. CLI Demo (no server required)

Quickest way to verify everything works:
```bash
python cli_demo.py
```

Runs 8 pre-configured scenarios covering allowed and denied queries. The dataset is auto-generated on first run — no manual setup needed.

### 5b. Run the API Server

```bash
python main.py
```

Server starts at `http://127.0.0.1:8000`. Do NOT open `http://0.0.0.0:8000` in browser — use `127.0.0.1` or `localhost`.

### 5c. Open the Swagger API Docs

With the server running, open in your browser:
```
http://127.0.0.1:8000/docs
```

This gives you an interactive UI to test all endpoints. To test a query:
1. Click **POST /query**
2. Click **Try it out**
3. Paste this in the body:
```json
{
  "query": "What is the annual leave policy?",
  "username": "grace_employee"
}
```
4. Click **Execute**

### 5d. Open the Chat Demo UI

You need **two terminals** open at the same time:

**Terminal 1** — keep the API server running:
```bash
venv\Scripts\activate
python main.py
```

**Terminal 2** — serve the frontend:
```bash
venv\Scripts\activate
python -m http.server 3000
```

Then open in your browser:
```
http://localhost:3000/demo_ui.html
```

> Do NOT open `demo_ui.html` by double-clicking it — it will show an API Error because browsers block `file://` to `http://` requests. Always serve it through `python -m http.server`.

---

## Dataset

Everything in `data/` is **auto-generated** by `synthetic_data.py` on first run:

- 9 text documents (HR, Finance, IT, Legal, Ops)
- 200 employee records (CSV)
- 500 financial transactions (CSV)
- 50 project records (CSV)
- 300 audit log entries (JSON)
- 100 security alerts (JSON)
- 200 system metric snapshots (JSON)
- Access policy manifest (JSON)

Total: ~1,500 vector chunks indexed in ChromaDB.

You do not need to upload or prepare any data — just run the CLI or start the server.

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | System health + chunk count |
| `GET` | `/users` | List all demo users |
| `GET` | `/sources/{username}` | Sources accessible to user |
| `POST` | `/query` | Main RAG query endpoint |
| `GET` | `/demo` | Pre-built demo scenarios |

### Query Request

```json
{
  "query": "What is our annual leave policy?",
  "username": "grace_employee"
}
```

### Query Response

```json
{
  "answer": "According to the Employee Handbook [SOURCE 1]...",
  "sources": ["hr_employee_handbook.txt [score=0.87]"],
  "confidence": "HIGH (0.87)",
  "access_granted": true,
  "intents_detected": ["hr"],
  "sources_searched": ["hr_employee_handbook.txt", "employees.csv"],
  "chunks_retrieved": 8,
  "chunks_after_rbac": 8,
  "latency_ms": 980.2
}
```

---

## Demo Users & Roles

| Username | Role | Can Access |
|---|---|---|
| `alice_admin` | admin | Everything |
| `henry_exec` | executive | Finance, manager docs |
| `bob_hr` | hr | HR docs + salary bands |
| `carol_finance` | finance | Finance reports + transactions |
| `dave_it` | it | IT docs, audit logs, security alerts |
| `eve_legal` | legal | Legal docs, GDPR |
| `frank_manager` | manager | HR policy, projects, employees |
| `grace_employee` | employee | Public HR, expense policy, projects |

---

## RBAC Enforcement

Access control operates at two levels:

1. **Pre-query sensitivity check** – Detects sensitive topics (salary, financial details, security infrastructure, PII) and blocks non-authorized roles before any retrieval happens.

2. **Post-retrieval chunk filter** – After semantic retrieval, each chunk's source is checked against the user's accessible sources. Unauthorized chunks are silently filtered.

### Example Denied Scenario

```
User: grace_employee (role=employee)
Query: "What are the salary bands?"

→ Sensitivity check detects topic: salary
→ Allowed roles: [admin, hr]
→ User role: employee → NOT in allowed list
→ Response: "Access Denied: Your role 'employee' does not have access to 'salary' information."
→ No retrieval performed, no data exposed
```

---

## Deployment Notes

When deploying to a hosting service (Render, Railway, Fly.io, etc.):

- **Do NOT upload your `.env` file**
- Set `GROQ_API_KEY` in your hosting provider's **Environment Variables / Secrets** panel
- The `data/` folder is gitignored — it will be regenerated automatically on startup