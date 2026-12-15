from backend.schemas.matching import RequirementMatch

def analyze_gaps(matches: list[RequirementMatch]) -> list[RequirementMatch]:
    return [match for match in matches if match.evidence_status in {"not_found", "partially_supported"}]
