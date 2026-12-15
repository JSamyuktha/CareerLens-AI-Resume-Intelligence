import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.config import get_settings
from backend.schemas.resume import ResumeUploadResponse, ResumeExtractResponse
from ingestion.file_validator import validate_upload
from ingestion.pdf_parser import parse_pdf
from ingestion.docx_parser import parse_docx
from extraction.gemini_client import GeminiClient
from extraction.resume_extractor import extract_resume
from database.repository import save_resume, get_resume, delete_resume
from database.repository import get_analysis
from pydantic import BaseModel

router = APIRouter(prefix="/api/v1/resumes", tags=["resumes"])
settings = get_settings()
gemini = GeminiClient(settings.gemini_api_key, settings.gemini_model)

class ImprovementRequest(BaseModel):
    job_id: str
    analysis_id: str

@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    content = await file.read()
    valid, error = validate_upload(file.filename or "", content, settings.max_upload_mb)
    if not valid:
        raise HTTPException(status_code=400, detail=error)
    resume_id = str(uuid.uuid4())
    suffix = Path(file.filename).suffix.lower()
    target = Path("storage") / f"{resume_id}{suffix}"
    target.write_bytes(content)
    save_resume(resume_id, file.filename or "resume", suffix, "", {})
    return ResumeUploadResponse(resume_id=resume_id, filename=file.filename or "resume", status="uploaded")

@router.post("/{resume_id}/extract", response_model=ResumeExtractResponse)
def extract_resume_info(resume_id: str):
    record = get_resume(resume_id)
    if not record:
        raise HTTPException(status_code=404, detail="Resume not found.")
    suffix = record["file_type"]
    target = Path("storage") / f"{resume_id}{suffix}"
    if not target.exists():
        raise HTTPException(status_code=404, detail="Uploaded resume file is unavailable.")
    if suffix == ".pdf":
        text, errors, locations = parse_pdf(str(target))
    else:
        text, errors, locations = parse_docx(str(target))
    data = extract_resume(text, gemini)
    save_resume(resume_id, record["filename"], suffix, text, data.model_dump())
    return ResumeExtractResponse(
        resume_id=resume_id,
        status="extracted" if text and not errors else "unsupported",
        filename=record["filename"],
        extracted_text_preview=text[:1000],
        data=data,
        parsing_errors=errors,
    )

@router.delete("/{resume_id}")
def remove_resume(resume_id: str):
    if not delete_resume(resume_id):
        raise HTTPException(status_code=404, detail="Resume not found.")
    for target in Path("storage").glob(f"{resume_id}.*"):
        target.unlink(missing_ok=True)
    return {"resume_id": resume_id, "status": "deleted"}

@router.post("/{resume_id}/improvements")
def resume_improvements(resume_id: str, request: ImprovementRequest):
    if not get_resume(resume_id):
        raise HTTPException(status_code=404, detail="Resume not found.")
    analysis = get_analysis(request.analysis_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return {"resume_id": resume_id, "job_id": request.job_id,
            "analysis_id": request.analysis_id,
            "improvements": analysis["improvements"]}
