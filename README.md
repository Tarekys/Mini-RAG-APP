# Mini RAG

A modular FastAPI-based Retrieval-Augmented Generation (RAG) application supporting multiple LLM backends, vector databases (Qdrant / PgVector), and Alembic-managed PostgreSQL persistence.

---

## Tech Stack

| Component | Technology |
|-----------|------------|
| API Framework | FastAPI + Uvicorn |
| ORM / Migrations | SQLAlchemy 2.0 (async) + Alembic |
| Database | PostgreSQL |
| Vector DB | Qdrant (local) or PgVector (Postgres extension) |
| LLM Backends | OpenAI-compatible (e.g. Groq) / Cohere |
| Document Parsing | PyPDF2, PyMuPDF, docx2txt |

---

## Prerequisites

### Option A: Local Development
- Python 3.11+
- PostgreSQL server running locally (or remote URL)
- (Optional) Groq / OpenAI / Cohere API keys

### Option B: Docker (Recommended)
- Docker + Docker Compose
- (Optional) Groq / OpenAI / Cohere API keys

---

## Quick Start (Local)

### 1. Clone & Create Environment

```bash
conda create -n fullapp_rag python=3.11 -y
conda activate fullapp_rag
```

### 2. Install Dependencies

```bash
cd src
pip install -r requirements.txt
```

> **Note for Windows:** `psycopg2-binary` is used instead of `psycopg2`.

### 3. Create `.env`

Copy `src/.env.example` to `src/.env` and fill in your values:

```bash
cp src/.env.example src/.env
```

**Required variables:**

| Variable | Example | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://user:pass@localhost:5432/dbname` | Async Postgres DSN |
| `OPENAI_API_KEY` | `gsk_...` | For Groq or OpenAI |
| `OPENAI_BASE_URL` | `https://api.groq.com/openai/v1` | Custom base URL |
| `COHERE_API_KEY` | `...` | Cohere API key |
| `GENERATION_BACKEND` | `OPENAI` | LLM provider name |
| `EMBEDDING_BACKEND` | `COHERE` | Embedding provider name |
| `VECTOR_DB_BACKEND` | `QDRANT` or `PGVECTOR` | Vector store choice |
| `VECTOR_DB_PATH` | `qdrant_db` | Local path (Qdrant) |

> **Alembic sync URL:** When running migrations, Alembic expects a **synchronous** driver (`postgresql+psycopg2://...`). Make sure your `sqlalchemy.url` in `src/models/alembic.ini` uses the sync form.

### 4. Run Alembic Migrations

```bash
cd src/models
alembic upgrade head
```

If this is a fresh database with no prior revisions, you may need to stamp the baseline first:

```bash
alembic stamp head
# then generate & apply
alembic revision --autogenerate -m "initial"
alembic upgrade head
```

### 5. Start the Server

```bash
cd src
uvicorn main:app --reload
```

The API will be available at localhost:8000

---

## Quick Start (Docker)

### 1. Set Environment Variables

Create a `.env` file in the project root with your API keys:

```bash
OPENAI_API_KEY=gsk_your_groq_key_here
OPENAI_BASE_URL=https://api.groq.com/openai/v1
COHERE_API_KEY=your_cohere_key_here
GENERATION_BACKEND=OPENAI
EMBEDDING_BACKEND=COHERE
```

### 2. Build & Run

```bash
docker-compose up --build
```

This starts three services:

| Service | URL | Description |
|---------|-----|-------------|
| App | http://localhost:8000 | FastAPI API |
| PostgreSQL | localhost:5432 | Database with pgvector extension |
| Qdrant | http://localhost:6333 | Vector database (optional) |

The app container automatically runs Alembic migrations on startup before starting Uvicorn.

### 3. Use PgVector Instead of Qdrant

Edit `docker-compose.yml` and change:

```yaml
VECTOR_DB_BACKEND: PGVECTOR
# Remove or comment out QDRANT_URL and qdrant service
```

Then restart:

```bash
docker-compose down
docker-compose up --build
```

---

## API Endpoints Overview

| Router | Endpoint | Purpose |
|--------|----------|---------|
| Base | `GET /api/v1/` | Health check / welcome |
| Data | `POST /api/v1/upload_data/upload/{project_id}` | Upload documents (PDF, DOCX, TXT) |
| Data | `POST /api/v1/upload_data/process/{project_id}` | Chunk & persist uploaded documents |
| NLP | `POST /api/v1/nlp/index/push/{project_id}` | Embed chunks into vector DB |
| NLP | `GET /api/v1/nlp/index/info/{project_id}` | Get vector collection info |
| NLP | `POST /api/v1/nlp/index/search/{project_id}` | Semantic search |
| NLP | `POST /api/v1/nlp/index/answer/{project_id}` | RAG answer generation |

---

## Common Commands

```bash
# Run tests (when added)
pytest

# Generate a new Alembic migration
cd src/models
alembic revision --autogenerate -m "describe_change"

# Apply migrations
alembic upgrade head

# Rollback one step
alembic downgrade -1

# Reset vector DB (Qdrant)
rm -rf src/qdrant_db
```

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `vicorn not found` | Use `uvicorn` (correct spelling). |
| `Collection ... not found` (search/answer) | Call `POST /index/push/{project_id}` first to build the vector index. |
| `relation "datachunk" does not exist` | Run `alembic upgrade head` to create tables. |
| `join() argument must be str... not 'int'` | `project_id` is handled as `str` in `ProjectController.get_project_path`. |
| API key ignored | `pydantic-settings` prioritizes system env vars. Ensure `.env` is loaded with `override=True`. |

---

## License

MIT
