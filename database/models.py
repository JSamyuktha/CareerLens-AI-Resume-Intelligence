from datetime import datetime
from sqlalchemy import Column, DateTime, Integer, String, Text
from database.connection import Base

class ResumeRecord(Base):
    __tablename__ = "resumes"
    id = Column(String, primary_key=True)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    extracted_text = Column(Text)
    extracted_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

class JobRecord(Base):
    __tablename__ = "jobs"
    id = Column(String, primary_key=True)
    role_title = Column(String)
    raw_text = Column(Text)
    extracted_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)

class AnalysisRecord(Base):
    __tablename__ = "analyses"
    id = Column(String, primary_key=True)
    resume_id = Column(String)
    job_id = Column(String)
    compatibility_indicator = Column(Integer)
    response_json = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
