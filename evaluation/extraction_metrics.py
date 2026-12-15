def prf(actual: set[str], expected: set[str]) -> dict[str, float]:
    precision = len(actual & expected) / len(actual) if actual else 0.0
    recall = len(actual & expected) / len(expected) if expected else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"precision": precision, "recall": recall, "f1": f1}
