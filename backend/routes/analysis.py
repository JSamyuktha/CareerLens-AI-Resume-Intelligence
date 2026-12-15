import uuid
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.schemas.analysis import AnalysisRunResponse, AnalysisResponse, AnalysisSummary
from backend.schemas.matching import RequirementMatch
from database.repository import get_resume, get_job, save_analysis, get_analysis
from intelligence.skill_normalizer import normalize_skill
from intelligence.skill_matcher import find_evidence
from intelligence.scoring import compatibility_indicator
from intelligence.resume_improver import generate_improvements
from intelligence.roadmap_generator import generate_roadmap
from backend.schemas.matching import ImprovementSuggestion
from rag.retriever import get_retriever

router = APIRouter(prefix="/api/v1/analysis", tags=["analysis"])

class RunAnalysisRequest(BaseModel):
    resume_id: str
    job_id: str

@router.post("/run", response_model=AnalysisRunResponse)
def run_analysis(request: RunAnalysisRequest):
    resume = get_resume(request.resume_id)
    job = get_job(request.job_id)
    if not resume or not job:
        raise HTTPException(status_code=404, detail="Resume or job description not found.")
    resume_text = resume["extracted_text"] or ""
    resume_data = resume["data"] or {}
    job_data = job["data"] or {}
    retriever = get_retriever()
    matches = []
    retrieval_sources = []
    required = job_data.get("required_skills", [])
    preferred = job_data.get("preferred_skills", [])
    for skill in required + preferred:
        status, evidence, location = find_evidence(skill, resume_text, resume_data.get("skills", []))
        sources = retriever.retrieve(skill)
        retrieval_sources.extend(sources)
        matches.append(RequirementMatch(
            requirement=skill,
            canonical_skill=normalize_skill(skill),
            importance="mandatory" if skill in required else "preferred",
            evidence_status=status,
            evidence_text=evidence,
            source_location=location,
            explanation=("Direct or contextual resume evidence was found." if status == "supported"
                         else "The requirement is only partially demonstrated or needs clarification."
                         if status in {"partially_supported", "needs_verification"}
                         else "No explicit or contextual resume evidence was found."),
            confidence=0.75 if status == "supported" else 0.45 if status == "partially_supported" else 0.2,
            recommended_next_action=("Keep this evidence specific and verifiable." if status == "supported"
                                     else "Add a concrete project or work example only if truthful."
                                     if status == "partially_supported"
                                     else "Build relevant evidence or mark this as a learning gap."),
            retrieved_sources=sources,
        ))
    indicator = compatibility_indicator(matches)
    summary = AnalysisSummary(
        compatibility_indicator=indicator,
        matched_requirements=sum(m.evidence_status == "supported" for m in matches),
        partially_supported_requirements=sum(m.evidence_status == "partially_supported" for m in matches),
        not_found_requirements=sum(m.evidence_status == "not_found" for m in matches),
        needs_verification_requirements=sum(m.evidence_status == "needs_verification" for m in matches),
        formula="Mandatory requirements weighted 1.0; preferred 0.5. Supported=1.0, partially supported=0.5, needs verification=0.25, not found=0.",
    )
    improvements = generate_improvements(resume_text, matches)
    roadmap = generate_roadmap(matches)
    analysis_id = str(uuid.uuid4())
    response = AnalysisResponse(
        analysis_id=analysis_id,
        resume_id=request.resume_id,
        job=job["data"],
        summary=summary,
        requirement_matches=matches,
        improvements=improvements,
        roadmap=roadmap,
        retrieval_sources=list({source["source_id"]: source for source in retrieval_sources}.values()),
        limitations=["This is an approximate evidence comparison, not a hiring probability or ATS score.",
                     "The supplied resume and documents are the only candidate evidence considered.",
                     "Semantic associations do not prove proficiency."],
    )
    save_analysis(analysis_id, request.resume_id, request.job_id, indicator, response.model_dump())
    return AnalysisRunResponse(
        analysis_id=analysis_id,
        status="completed",
        summary=summary,
        results_url=f"/api/v1/analysis/{analysis_id}",
    )

@router.get("/{analysis_id}", response_model=AnalysisResponse)
def get_analysis_results(analysis_id: str):
    response = get_analysis(analysis_id)
    if not response:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return response

@router.get("/{analysis_id}/roadmap")
def get_roadmap(analysis_id: str):
    response = get_analysis(analysis_id)
    if not response:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return {"analysis_id": analysis_id, "roadmap": response["roadmap"]}

@router.post("/{analysis_id}/improvements")
def get_improvements(analysis_id: str):
    response = get_analysis(analysis_id)
    if not response:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return {"analysis_id": analysis_id, "improvements": response["improvements"]}
