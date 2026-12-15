from intelligence.evidence_checker import classify_evidence

def test_project_action_is_supported():
    assert classify_evidence("Python", "Built a Python API", "project") == "supported"
