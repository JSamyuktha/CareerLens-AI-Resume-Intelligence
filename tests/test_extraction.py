from extraction.resume_extractor import extract_resume
from extraction.gemini_client import GeminiClient

def test_resume_fallback_does_not_infer():
    data = extract_resume("Python developer. Built an API.", GeminiClient())
    assert "Python" in data.skills
    assert data.contact_details == {}
