"""FastAPI application entry point.

Run with:
    uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
"""


import sys
import asyncio

# Fix Windows: ProactorEventLoop doesn't support subprocesses
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes_compare import router as compare_router
from backend.api.routes_jobs import router as jobs_router
from backend.api.routes_reports import router as reports_router
from backend.api.routes_screenshots import router as screenshots_router
from backend.api.websocket_progress import router as ws_router
from backend.config import config

# Ensure the jobs directory exists
config.JOBS_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="Website Comparator",
    description="Compare source vs target website for infrastructure migration testing.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173", "http://127.0.0.1:5173",
        "http://localhost:5174", "http://localhost:5175",
        "http://localhost:5176", "http://localhost:5177",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# REST routes under /api prefix
app.include_router(compare_router, prefix="/api")
app.include_router(jobs_router, prefix="/api")
app.include_router(reports_router, prefix="/api")
app.include_router(screenshots_router, prefix="/api")

# WebSocket route (no /api prefix — WS clients connect directly)
app.include_router(ws_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
