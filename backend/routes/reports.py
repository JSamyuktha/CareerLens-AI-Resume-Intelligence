import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse
from database.repository import get_analysis

router = APIRouter(prefix="/api/v1/analysis", tags=["reports"])

@router.get("/{analysis_id}/report", response_class=PlainTextResponse)
def markdown_report(analysis_id: str):
    report = get_analysis(analysis_id)
    if not report:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    lines = ["# CareerLens AI Analysis", "", "This is an approximate evidence comparison, not a hiring probability.", ""]
    lines.append("## Summary")
    lines.append(json.dumps(report["summary"], indent=2))
    for match in report["requirement_matches"]:
        lines += ["", f"### {match['requirement']} ({match['evidence_status']})",
                  match["explanation"]]
    return "\n".join(lines)
