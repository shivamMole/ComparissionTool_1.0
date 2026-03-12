from typing import List, Optional, Dict, Any
from pydantic import BaseModel


# ── Pixel diff ──────────────────────────────────────────────────────────────

class DiffRegion(BaseModel):
    x: int; y: int; w: int; h: int

class PixelDiffResult(BaseModel):
    screenshot_name: str
    source_path: str
    target_path: str
    diff_path: str
    total_pixels: int
    diff_pixels: int
    diff_percentage: float
    diff_regions: List[DiffRegion] = []


# ── Text / content diff ──────────────────────────────────────────────────────

class TextChange(BaseModel):
    source: str
    target: str

class TextDiffResult(BaseModel):
    screenshot_name: str
    source_text_blocks: List[str]
    target_text_blocks: List[str]
    added: List[str]
    removed: List[str]
    changed: List[TextChange]


# ── Layout / position diff ───────────────────────────────────────────────────

class LayoutPositionDiff(BaseModel):
    selector: str
    dx: float; dy: float; dw: float; dh: float

class LayoutDiffResult(BaseModel):
    screenshot_name: str
    position_diffs: List[LayoutPositionDiff] = []
    missing_in_target: List[str] = []
    missing_in_source: List[str] = []


# ── CSS style diff (grouped) ─────────────────────────────────────────────────

class StylePropertyDiff(BaseModel):
    selector: str
    property: str
    source_value: str
    target_value: str

class StyleDiffResult(BaseModel):
    screenshot_name: str
    diffs: List[StylePropertyDiff] = []
    # Grouped sub-lists for easier rendering
    color_diffs: List[StylePropertyDiff] = []
    typography_diffs: List[StylePropertyDiff] = []
    spacing_diffs: List[StylePropertyDiff] = []
    border_diffs: List[StylePropertyDiff] = []
    layout_diffs: List[StylePropertyDiff] = []
    effect_diffs: List[StylePropertyDiff] = []


# ── Link diff ────────────────────────────────────────────────────────────────

class LinkDiffResult(BaseModel):
    screenshot_name: str
    source_links: List[str]
    target_links: List[str]
    missing_in_target: List[str]
    extra_in_target: List[str]


# ── Meta / SEO diff ──────────────────────────────────────────────────────────

class MetaFieldDiff(BaseModel):
    field: str
    source_value: str
    target_value: str

class MetaDiffResult(BaseModel):
    screenshot_name: str
    source_title: str = ""
    target_title: str = ""
    diffs: List[MetaFieldDiff] = []
    source_meta: Dict[str, str] = {}
    target_meta: Dict[str, str] = {}


# ── Headings diff ────────────────────────────────────────────────────────────

class HeadingItem(BaseModel):
    level: str   # h1 … h6
    text: str

class HeadingChange(BaseModel):
    level: str
    source_text: str
    target_text: str

class HeadingDiffResult(BaseModel):
    screenshot_name: str
    source_headings: List[HeadingItem] = []
    target_headings: List[HeadingItem] = []
    added: List[HeadingItem] = []
    removed: List[HeadingItem] = []
    changed: List[HeadingChange] = []


# ── Image diff ───────────────────────────────────────────────────────────────

class ImageItem(BaseModel):
    src: str
    alt: str
    width: float
    height: float

class ImageAltChange(BaseModel):
    src: str
    source_alt: str
    target_alt: str

class ImageDiffResult(BaseModel):
    screenshot_name: str
    source_images: List[ImageItem] = []
    target_images: List[ImageItem] = []
    missing_in_target: List[ImageItem] = []
    extra_in_target: List[ImageItem] = []
    alt_changed: List[ImageAltChange] = []


# ── Icon diff ────────────────────────────────────────────────────────────────

class IconItem(BaseModel):
    type: str        # svg | icon-font | img-icon
    identifier: str  # class names or aria-label or src
    aria_label: str = ""

class IconDiffResult(BaseModel):
    screenshot_name: str
    source_count: int = 0
    target_count: int = 0
    missing_in_target: List[IconItem] = []
    extra_in_target: List[IconItem] = []


# ── Typography diff ──────────────────────────────────────────────────────────

class TypographyElementDiff(BaseModel):
    element: str      # h1, h2, p, button, a …
    property: str
    source_value: str
    target_value: str

class TypographyDiffResult(BaseModel):
    screenshot_name: str
    diffs: List[TypographyElementDiff] = []


# ── Form diff ────────────────────────────────────────────────────────────────

class FormFieldDiff(BaseModel):
    field_type: str
    name: str
    change: str   # "added" | "removed" | "placeholder_changed" | "label_changed" | "required_changed"
    source_value: str = ""
    target_value: str = ""

class FormDiffResult(BaseModel):
    screenshot_name: str
    source_field_count: int = 0
    target_field_count: int = 0
    diffs: List[FormFieldDiff] = []


# ── Accessibility diff ───────────────────────────────────────────────────────

class AccessibilityIssueDiff(BaseModel):
    element: str
    issue: str     # "alt_text_added" | "alt_text_removed" | "aria_label_changed" | "role_changed"
    source_value: str = ""
    target_value: str = ""

class AccessibilityDiffResult(BaseModel):
    screenshot_name: str
    source_missing_alts: int = 0
    target_missing_alts: int = 0
    diffs: List[AccessibilityIssueDiff] = []


# ── Aggregated step result ───────────────────────────────────────────────────

class StepResult(BaseModel):
    step: int
    screenshot_name: str
    pixel_diff: Optional[PixelDiffResult] = None
    text_diff: Optional[TextDiffResult] = None
    layout_diff: Optional[LayoutDiffResult] = None
    style_diff: Optional[StyleDiffResult] = None
    link_diff: Optional[LinkDiffResult] = None
    # New detailed comparisons
    meta_diff: Optional[MetaDiffResult] = None
    heading_diff: Optional[HeadingDiffResult] = None
    image_diff: Optional[ImageDiffResult] = None
    icon_diff: Optional[IconDiffResult] = None
    typography_diff: Optional[TypographyDiffResult] = None
    form_diff: Optional[FormDiffResult] = None
    accessibility_diff: Optional[AccessibilityDiffResult] = None


# ── Summary ──────────────────────────────────────────────────────────────────

class ComparisonSummary(BaseModel):
    total_screenshots: int
    screenshots_with_pixel_diff: int
    max_pixel_diff_pct: float
    avg_pixel_diff_pct: float
    total_text_blocks_added: int
    total_text_blocks_removed: int
    total_layout_diffs: int
    total_style_diffs: int
    total_link_diffs: int
    total_meta_diffs: int
    total_heading_diffs: int
    total_image_diffs: int
    total_icon_diffs: int
    total_typography_diffs: int
    total_form_diffs: int
    total_accessibility_diffs: int
    overall_score: float  # 0-100, 100 = identical


class ComparisonResult(BaseModel):
    job_id: str
    source_url: str
    target_url: str
    viewport: Dict[str, int]
    steps: List[StepResult]
    summary: ComparisonSummary
