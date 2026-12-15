from datetime import datetime
from pydantic import BaseModel, Field

class EvidenceSnippet(BaseModel):
    text: str
    section: str | None = None
    page: int | None = None

class ResumeData(BaseModel):
    candidate_name: str | None = None
    contact_details: dict[str, str] = Field(default_factory=dict)
    education: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    experience: list[str] = Field(default_factory=list)
    internships: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    evidence_snippets: list[EvidenceSnippet] = Field(default_factory=list)

class ResumeUploadResponse(BaseModel):
    resume_id: str
    filename: str
    status: str

class ResumeExtractResponse(BaseModel):
    resume_id: str
    status: str
    filename: str
    extracted_text_preview: str
    data: ResumeData
    parsing_errors: list[str] = Field(default_factory=list)
