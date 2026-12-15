import json
from pathlib import Path
from backend.schemas.analysis import RoadmapItem

def get_resources(topic: str) -> list[dict]:
    path = Path(__file__).resolve().parents[1] / "knowledge_base" / "learning_resources" / "resources.json"
    try:
        resources = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return []
    exact = [r for r in resources if r["topic"].lower() == topic.lower()]
    return exact or [r for r in resources if r["topic"].lower() in topic.lower()][:2]

def generate_roadmap(matches: list) -> list[RoadmapItem]:
    items = []
    gaps = [m for m in matches if m.evidence_status in {"not_found", "partially_supported", "needs_verification"}]
    gaps.sort(key=lambda m: (0 if m.importance == "mandatory" else 1,
                             {"not_found": 0, "partially_supported": 1, "needs_verification": 2}.get(m.evidence_status, 3)))
    for match in gaps[:8]:
        skill = match.canonical_skill
        priority = "High" if match.importance == "mandatory" else "Medium"
        items.append(RoadmapItem(
            skill=skill,
            why_it_matters=f"This requirement is {match.importance} for the selected role.",
            current_status=match.evidence_status,
            practical_exercise=f"Complete a small, documented project that demonstrates {skill} and add truthful scope and outcomes.",
            resources=get_resources(skill),
            priority=priority,
        ))
    return items
