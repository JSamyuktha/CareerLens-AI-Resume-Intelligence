import json
from pathlib import Path

def load_knowledge_documents(base_dir: str | None = None) -> list[dict]:
    root = Path(base_dir) if base_dir else Path(__file__).resolve().parents[1] / "knowledge_base"
    documents = []
    for path in root.rglob("*.json"):
        if path.name == "resources.json":
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data if isinstance(data, list) else data.get("items", [])
        for item in items:
            documents.append({
                "id": item.get("id", path.stem),
                "title": item.get("title", ""),
                "content": item.get("content", ""),
                "category": item.get("category", ""),
                "canonical_skill": item.get("canonical_skill", item.get("name", "")),
                "aliases": item.get("aliases", []),
                "related_skills": item.get("related_skills", []),
                "source_url": item.get("source_url", ""),
                "source_type": item.get("source_type", ""),
                "last_reviewed": item.get("last_reviewed", ""),
            })
    return documents
