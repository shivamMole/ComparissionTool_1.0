from enum import Enum
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
import uuid


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETE = "complete"
    FAILED = "failed"


class ProgressEvent(BaseModel):
    job_id: str
    step: int
    total_steps: int
    message: str
    site: str  # "source" | "target" | "comparison"
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Job(BaseModel):
    job_id: str = Field(default_factory=lambda: str(uuid.uuid4())[:8])
    source_url: str
    target_url: str
    viewport: str = "desktop"
    label: Optional[str] = None
    cross_language: bool = False
    status: JobStatus = JobStatus.PENDING
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    total_steps: int = 0
    current_step: int = 0
    current_message: str = ""
    error: Optional[str] = None
    progress_events: List[ProgressEvent] = []
