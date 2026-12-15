from backend.schemas.resume import ResumeData
from intelligence.skill_matcher import find_evidence

def test_exact_skill_is_partially_supported_without_project_action():
    status, evidence, _ = find_evidence("Python", "Skills: Python", ["Python"])
    assert status in {"supported", "partially_supported"}

def test_missing_skill_not_found():
    status, evidence, _ = find_evidence("Docker", "Python developer.", ["Python"])
    assert status == "not_found"
