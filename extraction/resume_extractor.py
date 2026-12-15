import re
from backend.schemas.resume import ResumeData, EvidenceSnippet
from extraction.gemini_client import GeminiClient
from extraction.prompts import RESUME_EXTRACTION_PROMPT
from intelligence.skill_normalizer import known_skills

SKILL_HINTS = known_skills()

def extract_resume(text: str, gemini: GeminiClient) -> ResumeData:
    if gemini.api_key:
        result = gemini.generate_json(RESUME_EXTRACTION_PROMPT.format(text=text[:12000]))
        if result:
            try:
                return ResumeData.model_validate(result)
            except Exception:
                pass

    lower = text.lower()
    found = sorted({skill for skill in SKILL_HINTS if re.search(rf"(?<!\w){re.escape(skill.lower())}(?!\w)", lower)})
    lines = [line.strip() for line in text.splitlines() if len(line.strip()) >= 25]
    snippets = [EvidenceSnippet(text=line[:300]) for line in lines[:20]]
    email = re.findall(r"[\w.+-]+@[\w-]+\.[\w.-]+", text)
    return ResumeData(
        skills=found,
        projects=[line for line in lines if re.search(r"project|built|developed", line, re.I)][:10],
        experience=[line for line in lines if re.search(r"experience|engineer|analyst|intern", line, re.I)][:10],
        certifications=[line for line in lines if re.search(r"certif|certificate", line, re.I)][:10],
        contact_details={"email": email[0]} if email else {},
        evidence_snippets=snippets,
    )
