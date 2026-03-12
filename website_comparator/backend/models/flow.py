from enum import Enum
from typing import Optional
from pydantic import BaseModel


class FlowAction(str, Enum):
    NAVIGATE = "navigate"
    CLICK = "click"
    FILL = "fill"
    SELECT = "select"
    WAIT = "wait"
    SCREENSHOT = "screenshot"
    HOVER = "hover"
    SCROLL = "scroll"
    ASSERT_TEXT = "assert_text"
    ASSERT_VISIBLE = "assert_visible"


class FlowStep(BaseModel):
    step: int
    action: FlowAction
    selector_or_url: Optional[str] = None
    value: Optional[str] = None
    screenshot_name: Optional[str] = None
    wait_ms: Optional[int] = 0
    description: Optional[str] = None
