def compatibility_indicator(matches: list) -> int:
    if not matches:
        return 0
    weights = {"supported": 1.0, "partially_supported": 0.5, "needs_verification": 0.25, "not_found": 0.0}
    importance_weights = {"mandatory": 1.0, "preferred": 0.5}
    numerator = sum(weights.get(m.evidence_status, 0) * importance_weights.get(m.importance, 0.5)
                    for m in matches)
    denominator = sum(importance_weights.get(m.importance, 0.5) for m in matches)
    return round(100 * numerator / denominator) if denominator else 0
