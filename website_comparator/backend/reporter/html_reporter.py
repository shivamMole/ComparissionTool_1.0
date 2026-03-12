"""Render a ComparisonResult to a self-contained HTML report using Jinja2."""

from __future__ import annotations

import base64
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from backend.models.comparison import ComparisonResult

_TEMPLATES_DIR = Path(__file__).parent / "templates"


def _encode_image(path: str | Path) -> str:
    """Return a base64 data URI for an image file, or an empty string if missing."""
    p = Path(path)
    if not p.exists():
        return ""
    data = base64.b64encode(p.read_bytes()).decode("ascii")
    ext = p.suffix.lstrip(".").lower()
    mime = "image/png" if ext == "png" else f"image/{ext}"
    return f"data:{mime};base64,{data}"


def render(result: ComparisonResult, output_path: Path) -> None:
    """Render the result to a standalone HTML file at *output_path*."""
    env = Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
    )
    env.globals["encode_image"] = _encode_image

    template = env.get_template("report.html.j2")
    html = template.render(result=result)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html, encoding="utf-8")
