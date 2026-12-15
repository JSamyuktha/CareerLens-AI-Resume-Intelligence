import re
from backend.schemas.matching import ImprovementSuggestion

def generate_improvements(resume_text: str, matches: list) -> list[ImprovementSuggestion]:
    suggestions = []
    lines = [line.strip() for line in resume_text.splitlines() if len(line.strip()) >= 30]
    action_pattern = re.compile(r"\b(developed|built|created|implemented|designed|managed|led)\b", re.I)
    for line in lines:
        if action_pattern.search(line) and len(suggestions) < 5:
            suggestions.append(ImprovementSuggestion(
                original_text=line[:300],
                suggested_rewrite=f"{line[:300].rstrip('.')} [Add a verifiable outcome, metric, and scope if accurate].",
                reason="The bullet has an action-oriented start, but a measurable outcome may strengthen it.",
                missing_facts=["Verified outcome", "Quantitative metric, if available", "Time period, if relevant"],
            ))
    if not suggestions:
        missing = [m.canonical_skill for m in matches if m.evidence_status in {"not_found", "partially_supported"}][:3]
        suggestions.append(ImprovementSuggestion(
            original_text="Skills or project section",
            suggested_rewrite="Skills: " + ", ".join(missing) if missing else "Skills: [Add only skills you can demonstrate]",
            reason="This wording avoids implying proficiency that is not supported by supplied evidence.",
            missing_facts=["Only technologies you used", "Project or work evidence", "Your specific contribution"],
        ))
    return suggestions
