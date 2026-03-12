"""GET /api/jobs — list jobs and get job status."""

from fastapi import APIRouter, HTTPException
from backend.models.job import Job
from backend.storage.job_store import job_store

router = APIRouter()


@router.get("/jobs", response_model=list[Job])
async def list_jobs():
    return job_store.list_jobs()


@router.get("/jobs/{job_id}", response_model=Job)
async def get_job(job_id: str):
    job = job_store.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job {job_id!r} not found")
    return job
