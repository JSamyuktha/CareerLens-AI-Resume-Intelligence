import uuid
from fastapi import APIRouter
from backend.schemas.job import JobDescriptionRequest, JobDescriptionData
from extraction.gemini_client import GeminiClient
from extraction.job_extractor import extract_job
from database.repository import save_job
from backend.config import get_settings

router = APIRouter(prefix="/api/v1/jobs", tags=["jobs"])
settings = get_settings()
gemini = GeminiClient(settings.gemini_api_key, settings.gemini_model)

@router.post("/analyze", response_model=JobDescriptionData)
def analyze_job(request: JobDescriptionRequest):
    job_id = str(uuid.uuid4())
    data = extract_job(job_id, request.job_description, gemini)
    save_job(job_id, data.role_title, data.raw_text, data.model_dump())
    return data
