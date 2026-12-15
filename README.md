# CareerLens AI

CareerLens AI is an evidence-grounded resume intelligence and skill-gap analysis application.
It is not an ATS replacement and does not predict hiring outcomes.

## Features

- PDF and DOCX resume parsing
- Optional Gemini structured extraction with a deterministic fallback
- Curated skill knowledge base
- Sentence Transformer embeddings, BM25, RRF fusion, and cross-encoder reranking
- Explainable requirement matching and evidence classification
- Truthful resume rewrite suggestions
- Prioritized learning roadmap
- FastAPI API and Streamlit dashboard
- SQLite persistence and JSON/Markdown report exports

## Requirements

- Python 3.11+
- uv
- Optional Gemini API key
- Optional Qdrant server

## Setup

```powershell
uv sync
Copy-Item .env.example .env
```

Add a Gemini key to `.env` only if you want LLM extraction. Configure `GEMINI_API_KEY=`.
The application remains usable without an API key by using deterministic resume and job analysis.

## Run

Start the API:

```powershell
uv run uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

In a second terminal, start the UI:

```powershell
uv run streamlit run app.py
```

- UI: http://localhost:8501
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs

## Knowledge Base Index

```powershell
uv run python scripts/build_knowledge_base.py
```

Optional model-based RAG dependencies can be installed with:

```powershell
uv sync --extra rag
```

## Tests and Evaluation

```powershell
uv run pytest
uv run python -m evaluation.run_evaluation
```

## Privacy

Do not upload sensitive real resumes to development deployments. API keys belong in `.env`,
which is ignored by Git. Uploaded files are stored only in local `storage/` and can be deleted
through `DELETE /api/v1/resumes/{resume_id}`.

## Limitations

The compatibility indicator is a documented approximate coverage measure, not an employment
prediction or objective ATS score. Semantic similarity is not evidence of proficiency.
