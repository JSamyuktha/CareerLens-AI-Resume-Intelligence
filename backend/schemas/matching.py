from pydantic import BaseModel, Field

class RequirementMatch(BaseModel):
    requirement: str
    canonical_skill: str
    importance: str
    evidence_status: str
    evidence_text: str | None = None
    source_location: str | None = None
    explanation: str
    confidence: float
    recommended_next_action: str
    retrieved_sources: list[dict] = Field(default_factory=list)

class ImprovementSuggestion(BaseModel):
    original_text: str
    suggested_rewrite: str
    reason: str
    missing_facts: list[str] = Field(default_factory=list)
