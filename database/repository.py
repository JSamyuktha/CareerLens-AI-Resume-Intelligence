import json
from database.connection import SessionLocal, engine, Base
from database.models import ResumeRecord, JobRecord, AnalysisRecord

Base.metadata.create_all(engine)

def save_resume(resume_id: str, filename: str, file_type: str, text: str, data: dict) -> None:
    with SessionLocal() as session:
        session.merge(ResumeRecord(id=resume_id, filename=filename, file_type=file_type,
                                   extracted_text=text, extracted_json=json.dumps(data)))
        session.commit()

def get_resume(resume_id: str) -> dict | None:
    with SessionLocal() as session:
        row = session.get(ResumeRecord, resume_id)
        if not row:
            return None
        return {"id": row.id, "filename": row.filename, "file_type": row.file_type,
                "extracted_text": row.extracted_text,
                "data": json.loads(row.extracted_json) if row.extracted_json else {}}

def delete_resume(resume_id: str) -> bool:
    with SessionLocal() as session:
        row = session.get(ResumeRecord, resume_id)
        if not row:
            return False
        session.delete(row)
        session.commit()
        return True

def save_job(job_id: str, role_title: str, raw_text: str, data: dict) -> None:
    with SessionLocal() as session:
        session.merge(JobRecord(id=job_id, role_title=role_title, raw_text=raw_text,
                                extracted_json=json.dumps(data)))
        session.commit()

def get_job(job_id: str) -> dict | None:
    with SessionLocal() as session:
        row = session.get(JobRecord, job_id)
        if not row:
            return None
        return {"id": row.id, "role_title": row.role_title, "raw_text": row.raw_text,
                "data": json.loads(row.extracted_json) if row.extracted_json else {}}

def save_analysis(analysis_id: str, resume_id: str, job_id: str, indicator: int, response: dict) -> None:
    with SessionLocal() as session:
        session.merge(AnalysisRecord(id=analysis_id, resume_id=resume_id, job_id=job_id,
                                     compatibility_indicator=indicator,
                                     response_json=json.dumps(response)))
        session.commit()

def get_analysis(analysis_id: str) -> dict | None:
    with SessionLocal() as session:
        row = session.get(AnalysisRecord, analysis_id)
        return json.loads(row.response_json) if row and row.response_json else None
