"""GET /api/reports/{job_id} — retrieve comparison report (JSON or HTML)."""

from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse, JSONResponse

from backend.config import config
from backend.models.comparison import ComparisonResult
from backend.reporter.json_reporter import load as load_json
from backend.storage.job_store import job_store

router = APIRouter()


@router.get("/reports/{job_id}")
async def get_report(
    job_id: str,
    format: str = Query("json", regex="^(json|html)$"),
):
    job = job_store.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job {job_id!r} not found")

    if job.status.value not in ("complete", "failed"):
        raise HTTPException(status_code=409, detail="Report not ready — job still running")

    job_dir = config.JOBS_DIR / job_id

    if format == "html":
        html_path = job_dir / "report.html"
        if not html_path.exists():
            raise HTTPException(status_code=404, detail="HTML report not found")
        return FileResponse(
            path=str(html_path),
            media_type="text/html",
            filename=f"comparison_report_{job_id}.html",
        )

    json_path = job_dir / "result.json"
    if not json_path.exists():
        raise HTTPException(status_code=404, detail="JSON result not found")
    result: ComparisonResult = load_json(json_path)
    return JSONResponse(content=result.model_dump(mode="json"))
