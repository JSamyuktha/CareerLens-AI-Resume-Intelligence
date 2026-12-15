def classification_accuracy(predicted: list[str], expected: list[str]) -> float:
    if not expected:
        return 0.0
    return sum(p == e for p, e in zip(predicted, expected)) / len(expected)
