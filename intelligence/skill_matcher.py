import re
from intelligence.skill_normalizer import normalize_skill, load_aliases
from intelligence.evidence_checker import classify_evidence

def find_evidence(requirement: str, resume_text: str, resume_skills: list[str]) -> tuple[str, str | None, str | None]:
    canonical = normalize_skill(requirement)
    aliases = load_aliases()
    candidates = {canonical.lower()}
    for alias, mapped in aliases.items():
        if mapped.lower() == canonical.lower():
            candidates.add(alias)
    lower_text = resume_text.lower()
    lower_skills = {s.lower() for s in resume_skills}
    for candidate in candidates:
        if candidate in lower_skills:
            pattern = rf"(?<!\w){re.escape(candidate)}(?!\w)"
            if re.search(pattern, lower_text):
                for line in resume_text.splitlines():
                    if re.search(pattern, line.lower()):
                        return classify_evidence(candidate, line, "skills/project evidence"), line.strip(), "resume section"
            return "supported", None, "skills section"
    for line in resume_text.splitlines():
        for candidate in candidates:
            if re.search(rf"(?<!\w){re.escape(candidate)}(?!\w)", line.lower()):
                return classify_evidence(candidate, line, "resume text"), line.strip(), "resume section"
    return "not_found", None, None
