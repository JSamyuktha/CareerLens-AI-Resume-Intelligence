from pydantic import BaseModel, Field
from backend.schemas.job import JobDescriptionData
from backend.schemas.matching import RequirementMatch, ImprovementSuggestion

class RoadmapItem(BaseModel):
    skill: str
    why_it_matters: str
    current_status: str
    practical_exercise: str
    resources: list[dict] = Field(default_factory=list)
    priority: str

class AnalysisSummary(BaseModel):
    compatibility_indicator: int
    matched_requirements: int
    partially_supported_requirements: int
    not_found_requirements: int
    needs_verification_requirements: int
    formula: str

class AnalysisRunResponse(BaseModel):
    analysis_id: str
    status: str
    summary: AnalysisSummary
    results_url: str

class AnalysisResponse(BaseModel):
    analysis_id: str
    resume_id: str
    job: JobDescriptionData
    summary: AnalysisSummary
    requirement_matches: list[RequirementMatch]
    improvements: list[ImprovementSuggestion]
    roadmap: list[RoadmapItem]
    retrieval_sources: list[dict] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
