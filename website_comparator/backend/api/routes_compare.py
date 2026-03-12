"""POST /api/compare — accept a comparison job and start it asynchronously.
POST /api/parse-url-pairs — parse an Excel file and return URL pair rows.
"""

from __future__ import annotations

import asyncio
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, BackgroundTasks, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from backend.comparator.excel_parser import parse_flow
from backend.comparator.pipeline import run as run_pipeline
from backend.comparator.site_crawler import crawl as crawl_site, url_to_name
from backend.comparator.url_pairs_parser import parse_url_pairs, UrlPair
from backend.config import config
from backend.models.flow import FlowAction, FlowStep
from backend.models.job import Job, JobStatus, ProgressEvent
from backend.reporter import html_reporter, json_reporter
from backend.storage.job_store import job_store

router = APIRouter()


class CompareResponse(BaseModel):
    job_id: str
    status: str
    created_at: datetime
    ws_url: str


class ParseUrlPairsResponse(BaseModel):
    pairs: List[UrlPair]
    count: int


async def _crawl_flow(
    source_url: str,
    job_id: str,
) -> list[FlowStep]:
    """Crawl the source site and build a flow that visits every discovered page."""
    async def progress_cb(count: int, message: str) -> None:
        await job_store.push_progress(
            job_id,
            ProgressEvent(
                job_id=job_id,
                step=count,
                total_steps=config.MAX_CRAWL_PAGES,
                message=f"[crawl] {message}",
                site="crawler",
                timestamp=datetime.utcnow(),
            ),
        )

    urls = await crawl_site(source_url, progress_cb=progress_cb)

    seen_names: set = set()
    steps: list[FlowStep] = []
    step_num = 1

    for url in urls:
        name = url_to_name(url, source_url, seen_names)
        steps.append(FlowStep(
            step=step_num,
            action=FlowAction.NAVIGATE,
            selector_or_url=url,
            wait_ms=1200,
        ))
        step_num += 1
        steps.append(FlowStep(
            step=step_num,
            action=FlowAction.SCREENSHOT,
            screenshot_name=name,
        ))
        step_num += 1

    if not steps:
        steps = [
            FlowStep(step=1, action=FlowAction.NAVIGATE, selector_or_url=source_url, wait_ms=1500),
            FlowStep(step=2, action=FlowAction.SCREENSHOT, screenshot_name="homepage"),
        ]

    return steps


@router.post("/compare", response_model=CompareResponse, status_code=202)
async def start_comparison(
    background_tasks: BackgroundTasks,
    source_url: str = Form(...),
    target_url: str = Form(...),
    flow_file: Optional[UploadFile] = File(None),
    viewport: str = Form("desktop"),
    label: Optional[str] = Form(None),
    cross_language: bool = Form(False),
):
    job = Job(
        source_url=source_url,
        target_url=target_url,
        viewport=viewport,
        label=label or None,
        cross_language=cross_language,
    )
    job_store.create_job(job)

    job_dir = config.JOBS_DIR / job.job_id
    job_dir.mkdir(parents=True, exist_ok=True)

    flow_path: Optional[Path] = None
    if flow_file and flow_file.filename:
        if not flow_file.filename.endswith((".xlsx", ".xlsm")):
            raise HTTPException(status_code=400, detail="Flow file must be an Excel .xlsx file")
        flow_path = job_dir / "flow.xlsx"
        with open(flow_path, "wb") as fh:
            shutil.copyfileobj(flow_file.file, fh)

    background_tasks.add_task(_run_job, job.job_id, flow_path, job_dir)

    return CompareResponse(
        job_id=job.job_id,
        status=job.status.value,
        created_at=job.created_at,
        ws_url=f"/ws/jobs/{job.job_id}",
    )


@router.post("/parse-url-pairs", response_model=ParseUrlPairsResponse)
async def parse_url_pairs_endpoint(
    file: UploadFile = File(...),
):
    """Accept an Excel file and return the list of URL pairs found in it.

    Expected columns: source_url, target_url, label (optional).
    The frontend uses this to populate the multi-row comparison table.
    """
    if not file.filename or not file.filename.endswith((".xlsx", ".xlsm")):
        raise HTTPException(status_code=400, detail="File must be an Excel .xlsx file")

    tmp_path = config.JOBS_DIR / f"_tmp_{file.filename}"
    try:
        with open(tmp_path, "wb") as fh:
            shutil.copyfileobj(file.file, fh)
        pairs = parse_url_pairs(tmp_path)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    finally:
        tmp_path.unlink(missing_ok=True)

    return ParseUrlPairsResponse(pairs=pairs, count=len(pairs))


async def _run_job(job_id: str, flow_path: Optional[Path], job_dir: Path) -> None:
    """Background task: parse flow (or use default), run pipeline, save reports."""
    job = job_store.get_job(job_id)
    if job is None:
        return

    job_store.mark_running(job_id)
    try:
        if flow_path:
            flow_steps = parse_flow(flow_path)
        else:
            await job_store.push_progress(
                job_id,
                ProgressEvent(
                    job_id=job_id,
                    step=0,
                    total_steps=config.MAX_CRAWL_PAGES,
                    message=f"Auto-crawling source site (up to {config.MAX_CRAWL_PAGES} pages)…",
                    site="crawler",
                    timestamp=datetime.utcnow(),
                ),
            )
            flow_steps = await _crawl_flow(job.source_url, job_id)
        result = await run_pipeline(job, flow_steps, job_dir)

        json_reporter.save(result, job_dir / "result.json")
        html_reporter.render(result, job_dir / "report.html")

        await job_store.push_progress(
            job_id,
            ProgressEvent(
                job_id=job_id,
                step=job.total_steps,
                total_steps=job.total_steps,
                message="Comparison complete",
                site="comparison",
                timestamp=datetime.utcnow(),
            ),
        )
        job_store.mark_complete(job_id)

    except Exception as exc:
        await job_store.push_progress(
            job_id,
            ProgressEvent(
                job_id=job_id,
                step=0,
                total_steps=0,
                message=f"ERROR: {exc}",
                site="system",
                timestamp=datetime.utcnow(),
            ),
        )
        job_store.mark_failed(job_id, str(exc))
