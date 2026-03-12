from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings


# Property groups used for categorised style diff reporting
COLOR_PROPERTIES = [
    "color", "background-color",
    "border-color", "border-top-color", "border-right-color",
    "border-bottom-color", "border-left-color",
    "outline-color", "text-decoration-color", "caret-color",
]

TYPOGRAPHY_PROPERTIES = [
    "font-family", "font-size", "font-weight", "font-style", "font-variant",
    "line-height", "letter-spacing", "word-spacing",
    "text-transform", "text-decoration", "text-align",
    "text-shadow", "white-space", "word-break",
]

SPACING_PROPERTIES = [
    "margin-top", "margin-right", "margin-bottom", "margin-left",
    "padding-top", "padding-right", "padding-bottom", "padding-left",
    "gap", "row-gap", "column-gap",
]

BORDER_PROPERTIES = [
    "border-radius",
    "border-top-left-radius", "border-top-right-radius",
    "border-bottom-right-radius", "border-bottom-left-radius",
    "border-width", "border-style",
    "border-top", "border-right", "border-bottom", "border-left",
    "outline", "outline-width", "outline-style",
]

LAYOUT_PROPERTIES = [
    "display", "position", "z-index", "float", "clear",
    "overflow", "overflow-x", "overflow-y",
    "flex-direction", "flex-wrap", "justify-content",
    "align-items", "align-self", "flex", "flex-grow", "flex-shrink",
    "grid-template-columns", "grid-template-rows",
    "width", "height", "min-width", "min-height", "max-width", "max-height",
]

EFFECT_PROPERTIES = [
    "box-shadow", "opacity", "visibility", "cursor",
    "background-image", "background-size", "background-position", "background-repeat",
    "transform", "transition", "animation",
]


class Settings(BaseSettings):
    # Storage
    JOBS_DIR: Path = Path("jobs")

    # Viewports
    VIEWPORT_DESKTOP: dict = {"width": 1920, "height": 1080}
    VIEWPORT_MOBILE: dict = {"width": 375, "height": 812}

    # Playwright timeouts (milliseconds)
    BROWSER_TIMEOUT_MS: int = 30_000
    NAVIGATION_TIMEOUT_MS: int = 60_000
    HEADLESS: bool = True

    # Screenshot comparison
    PIXEL_DIFF_THRESHOLD: int = 45
    MAX_DIFF_REGIONS: int = 50
    # Milliseconds to wait after networkidle before taking a screenshot.
    # Gives lazy-loaded content, cookie banners, and animations time to settle.
    SCREENSHOT_STABILIZE_MS: int = 1500

    # Auto-crawl (used when no Excel flow file is provided)
    MAX_CRAWL_PAGES: int = 30       # maximum pages to crawl per run
    CRAWL_WAIT_MS: int = 800        # wait after page load before link extraction
    CRAWL_SAME_DOMAIN_ONLY: bool = True

    # All CSS properties captured (union of all groups)
    CSS_PROPERTIES: List[str] = (
        COLOR_PROPERTIES
        + TYPOGRAPHY_PROPERTIES
        + SPACING_PROPERTIES
        + BORDER_PROPERTIES
        + LAYOUT_PROPERTIES
        + EFFECT_PROPERTIES
    )

    # Typography properties captured per element type
    TYPOGRAPHY_PROPERTIES: List[str] = TYPOGRAPHY_PROPERTIES + COLOR_PROPERTIES[:2]

    class Config:
        env_prefix = "WC_"


config = Settings()

# Expose group sets for the style_comparator categorisation
STYLE_GROUPS = {
    "color": set(COLOR_PROPERTIES),
    "typography": set(TYPOGRAPHY_PROPERTIES),
    "spacing": set(SPACING_PROPERTIES),
    "border": set(BORDER_PROPERTIES),
    "layout": set(LAYOUT_PROPERTIES),
    "effect": set(EFFECT_PROPERTIES),
}
