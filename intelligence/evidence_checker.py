def classify_evidence(skill: str, evidence_text: str, source_type: str) -> str:
    strong_markers = ("built", "developed", "implemented", "deployed", "created", "designed",
                      "managed", "led", "optimized", "evaluated")
    text = evidence_text.lower()
    if any(marker in text for marker in strong_markers):
        return "supported"
    if skill.lower() in text:
        return "partially_supported"
    return "needs_verification"
