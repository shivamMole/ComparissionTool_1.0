import asyncio
from typing import Dict, Optional
from datetime import datetime

from backend.models.job import Job, JobStatus, ProgressEvent


class JobStore:
    """In-memory job store with per-job asyncio queues for WebSocket streaming."""

    def __init__(self) -> None:
        self._jobs: Dict[str, Job] = {}
        self._queues: Dict[str, asyncio.Queue] = {}

    def create_job(self, job: Job) -> None:
        self._jobs[job.job_id] = job
        self._queues[job.job_id] = asyncio.Queue()

    def get_job(self, job_id: str) -> Optional[Job]:
        return self._jobs.get(job_id)

    def list_jobs(self) -> list[Job]:
        return list(self._jobs.values())

    def mark_running(self, job_id: str) -> None:
        job = self._jobs[job_id]
        job.status = JobStatus.RUNNING
        job.started_at = datetime.utcnow()

    def mark_complete(self, job_id: str) -> None:
        job = self._jobs[job_id]
        job.status = JobStatus.COMPLETE
        job.completed_at = datetime.utcnow()

    def mark_failed(self, job_id: str, error: str) -> None:
        job = self._jobs[job_id]
        job.status = JobStatus.FAILED
        job.completed_at = datetime.utcnow()
        job.error = error

    async def push_progress(self, job_id: str, event: ProgressEvent) -> None:
        job = self._jobs[job_id]
        job.progress_events.append(event)
        job.current_step = event.step
        job.current_message = event.message
        # Non-blocking put — queue is never full in normal operation
        await self._queues[job_id].put(event)

    async def get_progress_queue(self, job_id: str) -> asyncio.Queue:
        return self._queues[job_id]


# Module-level singleton used by all routers and the pipeline
job_store = JobStore()
