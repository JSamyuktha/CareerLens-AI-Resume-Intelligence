import json
import re
from functools import lru_cache
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1] / "knowledge_base"

@lru_cache
def load_aliases() -> dict[str, str]:
    aliases: dict[str, str] = {}
    for path in BASE_DIR.glob("**/*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            items = data if isinstance(data, list) else data.get("items", [])
            for item in items:
                canonical = item.get("canonical_skill", item.get("name", ""))
                if not canonical:
                    continue
                aliases[canonical.lower()] = canonical
                for alias in item.get("aliases", []):
                    aliases[alias.lower()] = canonical
        except Exception:
            continue
    return aliases

@lru_cache
def known_skills() -> tuple[str, ...]:
    curated = load_aliases()
    base = {"Python", "SQL", "FastAPI", "Docker", "Git", "AWS", "Machine Learning",
            "Deep Learning", "RAG", "BM25", "Sentence Transformers", "Qdrant",
            "Pandas", "NumPy", "PyTorch", "TensorFlow", "Scikit-learn",
            "Natural Language Processing", "Vector Database", "Embeddings",
            "Semantic Search", "PostgreSQL", "MongoDB", "REST APIs", "LLMs",
            "Prompt Engineering", "Pydantic", "Streamlit", "Cross-Encoder"}
    return tuple(sorted(set(base) | set(curated.values())))

def normalize_skill(skill: str) -> str:
    aliases = load_aliases()
    cleaned = re.sub(r"\s+", " ", skill.strip())
    return aliases.get(cleaned.lower(), cleaned.title())
