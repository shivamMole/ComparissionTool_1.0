"""WebSocket endpoint /ws/jobs/{job_id} — stream real-time progress events."""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from backend.models.job import JobStatus
from backend.storage.job_store import job_store

router = APIRouter()

@router.websocket("/ws/jobs/{job_id}")
async def job_progress_ws(websocket: WebSocket, job_id: str):
    await websocket.accept()

    job = job_store.get_job(job_id)
    if job is None:
        # 4000-4999 are app-reserved codes; 4004 is fine for "not found"
        await websocket.close(code=4004, reason=f"Job {job_id!r} not found")
        return

    # If job already finished, send history & close
    if job.status in (JobStatus.COMPLETE, JobStatus.FAILED):
        for event in job.progress_events:
            await websocket.send_json(event.model_dump(mode="json"))
        await websocket.close()  # normal close
        return

    queue = await job_store.get_progress_queue(job_id)

    try:
        while True:
            try:
                # Wait up to 1s for next event
                event = await asyncio.wait_for(queue.get(), timeout=1.0)
                await websocket.send_json(event.model_dump(mode="json"))

                # Stop when done/error
                if event.message == "Comparison complete" or event.message.startswith("ERROR:"):
                    break

            except asyncio.TimeoutError:
                # Keepalive: send a tiny ping to keep proxies from dropping the WS
                try:
                    await websocket.send_text("ping")
                except WebSocketDisconnect:
                    # client is gone
                    break

                # If job is done, drain remaining events then exit
                current_job = job_store.get_job(job_id)
                if current_job and current_job.status in (JobStatus.COMPLETE, JobStatus.FAILED):
                    while not queue.empty():
                        ev = queue.get_nowait()
                        await websocket.send_json(ev.model_dump(mode="json"))
                    break

    except WebSocketDisconnect:
        # client closed — exit quietly
        pass
    finally:
        try:
            await websocket.close()
        except Exception:
            pass