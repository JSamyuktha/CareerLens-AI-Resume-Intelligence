# Architecture

Streamlit sends resume and job inputs to FastAPI. FastAPI coordinates:

1. Upload validation and PDF/DOCX parsing
2. Gemini or deterministic structured extraction
3. Curated knowledge loading, embedding, BM25, RRF, and reranking
4. Requirement-by-requirement evidence matching
5. Resume suggestions and roadmap generation
6. SQLite persistence

The custom RAG pipeline uses no end-to-end RAG framework. LLM output is not required for core
deterministic matching and is validated with Pydantic when enabled.
