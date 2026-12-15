from pydantic import BaseModel, Field

class JobDescriptionRequest(BaseModel):
    job_description: str = Field(min_length=20)

class JobDescriptionData(BaseModel):
    id: str
    role_title: str
    raw_text: str
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    qualifications: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    education_requirements: list[str] = Field(default_factory=list)
    experience_requirements: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    seniority: str | None = None
