# Workforce Policy Advisor

RAG-powered HR policy Q&A demo — a **2-hour portfolio project** aligned with GenAI / people analytics consulting roles.

Answers are grounded in a small corpus of fictional workforce policies (leave, performance, I&D, remote work, onboarding) with **source citations**.

## Tech stack

| Layer | Tool |
|-------|------|
| Language | Python 3.10+ |
| Orchestration | LangChain |
| Vector store | FAISS |
| Embeddings | Hugging Face `all-MiniLM-L6-v2` |
| LLM | OpenAI `gpt-4o-mini` **or** local Ollama |
| UI | Streamlit |

## 9:00 – 11:00 runbook

Use this schedule for your portfolio sprint.

| Time | Task | Command / action |
|------|------|------------------|
| **9:00** | Setup | `cd workforce-policy-advisor && python3.11 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt` |
| **9:10** | Configure LLM | `cp .env.example .env` → add `OPENAI_API_KEY` (uses OpenAI embeddings + chat; no HuggingFace download) **or** use Ollama + local embeddings |
| **9:15** | Smoke test | `python evaluate.py` (first run downloads embedding model ~90MB) |
| **9:30** | Read policies | Skim `data/*.md` — know what answers to expect |
| **9:40** | Launch UI | `streamlit run app.py` → open browser |
| **9:50** | Demo pass | Ask the 5 sidebar sample questions; check citations |
| **10:10** | Customize | Edit one policy file → sidebar **Rebuild FAISS index** → re-ask |
| **10:25** | Record demo | Screenshot chat + sources panel; optional 90-sec screen recording |
| **10:40** | GitHub | `git init`, push public repo, paste README link on resume |
| **10:50** | Interview prep | Practice 2-min pitch (see below) |
| **11:00** | Done | |

## Quick start (Windows)

Use this guide on **Windows with PowerShell** and **Python 3.12**.

### 1. Open project folder

```powershell
cd workforce-policy-advisor
```

### 2. Create virtual environment (Python 3.12)

If `.venv` is broken or was created with the wrong Python version, recreate it:

```powershell
deactivate
Remove-Item -Recurse -Force .venv
python3.12 -m venv .venv
```

If `python3.12` is not found, use the full path:

```powershell
& "$env:LOCALAPPDATA\Microsoft\WindowsApps\python3.12.exe" -m venv .venv
```

### 3. Install dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -c "import dotenv; print('dotenv OK')"
```

You should see `dotenv OK`. If `import dotenv` fails, packages are not installed in the venv — rerun the `pip install` commands above.

### 4. Configure `.env`

```powershell
Copy-Item .env.example .env
notepad .env
```

**Option A — OpenAI (if API billing is active):**

```env
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

**Option B — Ollama (no API key):**

```env
OLLAMA_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434
```

Leave `OPENAI_API_KEY` empty or remove it. Install [Ollama](https://ollama.com/) and run `ollama pull llama3.2`.

### 5. Activate venv and smoke test

```powershell
.\.venv\Scripts\Activate.ps1
python evaluate.py
```

Success: `Result: 5/5 passed`

### 6. Start the app

```powershell
streamlit run app.py --server.fileWatcherType none
```

Open **http://localhost:8501** and try a sample question (e.g. *"How many annual leave days do employees with 3 years tenure get?"*). Check the answer and **Retrieved sources**.

### Every time after setup

```powershell
cd workforce-policy-advisor
.\.venv\Scripts\Activate.ps1
streamlit run app.py --server.fileWatcherType none
```

Stop the app with **Ctrl+C**.

### Troubleshooting

| Issue | Fix |
|-------|-----|
| `No module named 'dotenv'` | `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` |
| `greenlet` / MSVC build error | Recreate `.venv` with Python 3.12 |
| `billing_not_active` (OpenAI) | Fix billing at platform.openai.com or use Ollama |
| `torchvision` log spam | Use `--server.fileWatcherType none` |
| `streamlit` not found | Activate venv first |

### Quick start (Linux / macOS)

```bash
cd workforce-policy-advisor
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env with OPENAI_API_KEY, or use Ollama (no key needed)

python evaluate.py
streamlit run app.py
```

### Ollama (no OpenAI key)

```bash
ollama pull llama3.2
# Leave OPENAI_API_KEY empty in .env
export OLLAMA_MODEL=llama3.2
python evaluate.py
```

## Architecture

```
User question
    ↓
Streamlit UI (app.py)
    ↓
LangChain retrieval chain (rag.py)
    ├── HuggingFace embeddings
    ├── FAISS vector search (top-4 chunks)
    └── LLM (OpenAI or Ollama) — grounded answer + citations
    ↓
Policy documents (data/*.md)
```

## Sample questions

1. How many annual leave days do employees with 3 years tenure get? → **18 days**
2. What is the maximum leave carry-over? → **5 days**
3. What are the 2025 I&D targets for women in manager roles? → **40%**
4. What is the default hybrid work model? → **3 days office / 2 remote**
5. How long is new hire probation? → **90 days**

## Production roadmap (Azure)

For a real Accenture client engagement, the next steps would be:

1. **Azure OpenAI** — managed GPT + embeddings with private networking
2. **Azure AI Search** — replace FAISS for managed vector search, ACLs per document
3. **Azure Container Apps / App Service** — host Streamlit or FastAPI API
4. **Microsoft Entra ID** — SSO and role-based access (employee vs HR admin)
5. **Content Safety + App Insights** — guardrails, query logging, latency monitoring
6. **Evaluation pipeline** — golden Q&A set in CI; regression on policy updates

## Guardrails (implemented)

- System prompt restricts answers to retrieved context only
- Refusal message when information is not in policies
- Source citations shown in UI expander
- Queries logged to `queries.jsonl` for audit demo

## 2-minute interview pitch

> "I built a Workforce Policy Advisor — a RAG prototype for HR and people transformation use cases. Employees ask natural-language questions about leave, performance, I&D, and remote work policies. The system retrieves relevant policy chunks with FAISS and Hugging Face embeddings, then generates grounded answers with LangChain and GPT-4o-mini, always citing the source document. I documented the Azure production path including AI Search, Entra ID, and monitoring. This mirrors how I'd approach a T&O client engagement: start with a focused MVP, validate with real policy questions, then harden for enterprise governance."

## Project layout

```
workforce-policy-advisor/
├── app.py              # Streamlit chat UI
├── rag.py              # LangChain + FAISS pipeline
├── evaluate.py         # 5-question smoke test
├── requirements.txt
├── data/               # Fictional HR policy corpus
│   ├── leave_policy.md
│   ├── performance_management.md
│   ├── dei_strategy.md
│   ├── remote_work.md
│   └── onboarding.md
└── README.md
```

## Resume bullet (copy-paste)

> Built a **Workforce Policy Advisor** RAG prototype (Python, **LangChain**, **FAISS**, Hugging Face embeddings, Streamlit) delivering source-grounded HR policy Q&A for people transformation use cases; documented **Azure production** path (OpenAI, AI Search, Entra ID, monitoring).
