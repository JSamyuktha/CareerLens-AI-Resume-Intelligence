import re
from backend.schemas.job import JobDescriptionData
from extraction.gemini_client import GeminiClient
from extraction.prompts import JOB_EXTRACTION_PROMPT
from intelligence.skill_normalizer import known_skills

def extract_job(job_id: str, text: str, gemini: GeminiClient) -> JobDescriptionData:
    if gemini.api_key:
        result = gemini.generate_json(JOB_EXTRACTION_PROMPT.format(text=text[:12000]))
        if result:
            try:
                result["id"] = job_id
                return JobDescriptionData.model_validate(result)
            except Exception:
                pass

    lower = text.lower()
    all_skills = sorted({skill for skill in known_skills()
                         if re.search(rf"(?<!\w){re.escape(skill.lower())}(?!\w)", lower)})
    preferred_markers = ("preferred", "nice to have", "bonus")
    required, preferred = [], []
    for skill in all_skills:
        position = lower.find(skill.lower())
        context = lower[max(0, position - 180):position + 180]
        (preferred if any(marker in context for marker in preferred_markers) else required).append(skill)
    role_match = re.search(r"(?:role|position|title)\s*[:\-]\s*(.+)", text, re.I)
    role_title = role_match.group(1).strip().splitlines()[0][:120] if role_match else (
        "AI / Technology Role" if "ai" in lower or "machine learning" in lower else "Target Role"
    )
    responsibilities = [line.strip() for line in text.splitlines()
                        if len(line.strip()) > 20][:12]
    return JobDescriptionData(
        id=job_id,
        role_title=role_title,
        raw_text=text,
        required_skills=required,
        preferred_skills=preferred,
        qualifications=[],
        responsibilities=responsibilities,
        tools=[skill for skill in all_skills if skill.lower() in {"python", "sql", "fastapi", "docker", "git", "aws", "qdrant"}],
    )
