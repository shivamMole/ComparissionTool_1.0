"""Comparison pipeline orchestrator.

Runs BrowserRunner on both sites, then applies all comparators, and
assembles a ComparisonResult with a summary.
"""

from __future__ import annotations

import asyncio
from datetime import datetime
from pathlib import Path
from typing import List

from backend.comparator import (
    accessibility_comparator,
    dom_comparator,
    form_comparator,
    heading_comparator,
    icon_comparator,
    image_comparator,
    layout_comparator,
    link_comparator,
    meta_comparator,
    screenshot_comparator,
    style_comparator,
    typography_comparator,
)
from backend.comparator.browser_runner import BrowserRunner, CaptureData
from backend.config import config
from backend.models.comparison import (
    ComparisonResult,
    ComparisonSummary,
    StepResult,
)
from backend.models.flow import FlowAction, FlowStep
from backend.models.job import Job, ProgressEvent
from backend.storage.job_store import job_store


async def run(job: Job, flow_steps: List[FlowStep], job_dir: Path) -> ComparisonResult:
    """Execute the full comparison pipeline for *job* and return the result."""
    viewport = (
        config.VIEWPORT_DESKTOP if job.viewport == "desktop" else config.VIEWPORT_MOBILE
    )
    total_steps = len(flow_steps)
    job.total_steps = total_steps * 2  # source + target execution

    # ------------------------------------------------------------------ #
    # Shared progress callback factory
    # ------------------------------------------------------------------ #
    def make_progress_cb(site_label: str, step_offset: int):
        async def cb(step: int, total: int, message: str, _url: str) -> None:
            event = ProgressEvent(
                job_id=job.job_id,
                step=step_offset + step,
                total_steps=job.total_steps,
                message=f"[{site_label}] {message}",
                site=site_label,
                timestamp=datetime.utcnow(),
            )
            await job_store.push_progress(job.job_id, event)

        return cb

    # ------------------------------------------------------------------ #
    # Phase 1 — Execute on source site
    # ------------------------------------------------------------------ #
    source_dir = job_dir / "source"
    source_runner = BrowserRunner(
        base_url=job.source_url,
        output_dir=source_dir,
        viewport=viewport,
    )
    source_captures = await source_runner.execute_flow(
        flow_steps, progress_cb=make_progress_cb("source", 0)
    )

    # ------------------------------------------------------------------ #
    # Phase 2 — Execute on target site
    # ------------------------------------------------------------------ #
    target_dir = job_dir / "target"
    target_runner = BrowserRunner(
        base_url=job.target_url,
        output_dir=target_dir,
        viewport=viewport,
    )
    target_captures = await target_runner.execute_flow(
        flow_steps, progress_cb=make_progress_cb("target", total_steps)
    )

    # ------------------------------------------------------------------ #
    # Phase 3 — Compare each screenshot step
    # ------------------------------------------------------------------ #
    diff_dir = job_dir / "diffs"
    diff_dir.mkdir(parents=True, exist_ok=True)

    screenshot_steps = [s for s in flow_steps if s.action == FlowAction.SCREENSHOT]
    step_results: List[StepResult] = []

    for flow_step in screenshot_steps:
        name = flow_step.screenshot_name
        src: CaptureData = source_captures.get(name)
        tgt: CaptureData = target_captures.get(name)

        if src is None or tgt is None:
            # One side failed to capture — record partial result
            step_results.append(StepResult(step=flow_step.step, screenshot_name=name))
            continue

        # Run all comparators
        pixel_diff = screenshot_comparator.compare(src.screenshot_path, tgt.screenshot_path, diff_dir)
        text_diff = dom_comparator.compare(
            src.dom_html, tgt.dom_html, name,
            cross_language=getattr(job, "cross_language", False),
        )
        layout_diff = layout_comparator.compare(src.layout_data, tgt.layout_data, name)
        style_diff = style_comparator.compare(src.style_data, tgt.style_data, name)
        link_diff = link_comparator.compare(
            src.dom_html, tgt.dom_html, name,
            source_base_url=job.source_url,
            target_base_url=job.target_url,
        )
        meta_diff = meta_comparator.compare(src.meta_data, tgt.meta_data, name)
        heading_diff = heading_comparator.compare(src.heading_data, tgt.heading_data, name)
        image_diff = image_comparator.compare(src.image_data, tgt.image_data, name)
        icon_diff = icon_comparator.compare(src.icon_data, tgt.icon_data, name)
        typography_diff = typography_comparator.compare(src.typography_data, tgt.typography_data, name)
        form_diff = form_comparator.compare(src.form_data, tgt.form_data, name)
        accessibility_diff = accessibility_comparator.compare(src.accessibility_data, tgt.accessibility_data, name)

        step_results.append(
            StepResult(
                step=flow_step.step,
                screenshot_name=name,
                pixel_diff=pixel_diff,
                text_diff=text_diff,
                layout_diff=layout_diff,
                style_diff=style_diff,
                link_diff=link_diff,
                meta_diff=meta_diff,
                heading_diff=heading_diff,
                image_diff=image_diff,
                icon_diff=icon_diff,
                typography_diff=typography_diff,
                form_diff=form_diff,
                accessibility_diff=accessibility_diff,
            )
        )

    # ------------------------------------------------------------------ #
    # Phase 4 — Build summary and return result
    # ------------------------------------------------------------------ #
    summary = _build_summary(step_results)

    result = ComparisonResult(
        job_id=job.job_id,
        source_url=job.source_url,
        target_url=job.target_url,
        viewport=viewport,
        steps=step_results,
        summary=summary,
    )
    return result


def _build_summary(steps: List[StepResult]) -> ComparisonSummary:
    total = len(steps)
    with_pixel_diff = 0
    pixel_pcts: list[float] = []
    text_added = text_removed = 0
    layout_diffs = style_diffs = link_diffs = 0
    meta_diffs = heading_diffs = image_diffs = icon_diffs = 0
    typography_diffs = form_diffs = accessibility_diffs = 0

    for s in steps:
        if s.pixel_diff:
            pct = s.pixel_diff.diff_percentage
            pixel_pcts.append(pct)
            if pct > 0:
                with_pixel_diff += 1
        if s.text_diff:
            text_added += len(s.text_diff.added)
            text_removed += len(s.text_diff.removed)
        if s.layout_diff:
            layout_diffs += len(s.layout_diff.position_diffs)
        if s.style_diff:
            style_diffs += len(s.style_diff.diffs)
        if s.link_diff:
            link_diffs += len(s.link_diff.missing_in_target) + len(s.link_diff.extra_in_target)
        if s.meta_diff:
            meta_diffs += len(s.meta_diff.diffs)
        if s.heading_diff:
            heading_diffs += len(s.heading_diff.added) + len(s.heading_diff.removed) + len(s.heading_diff.changed)
        if s.image_diff:
            image_diffs += len(s.image_diff.missing_in_target) + len(s.image_diff.extra_in_target) + len(s.image_diff.alt_changed)
        if s.icon_diff:
            icon_diffs += len(s.icon_diff.missing_in_target) + len(s.icon_diff.extra_in_target)
        if s.typography_diff:
            typography_diffs += len(s.typography_diff.diffs)
        if s.form_diff:
            form_diffs += len(s.form_diff.diffs)
        if s.accessibility_diff:
            accessibility_diffs += len(s.accessibility_diff.diffs)

    max_pct = max(pixel_pcts) if pixel_pcts else 0.0
    avg_pct = sum(pixel_pcts) / len(pixel_pcts) if pixel_pcts else 0.0

    # Overall score: weighted blend (lower diff = better score)
    pixel_score = max(0.0, 100.0 - avg_pct * 2)
    text_penalty = min(50.0, (text_added + text_removed) * 2.0)
    layout_penalty = min(30.0, layout_diffs * 1.0)
    overall = max(0.0, min(100.0, pixel_score - text_penalty * 0.2 - layout_penalty * 0.1))

    return ComparisonSummary(
        total_screenshots=total,
        screenshots_with_pixel_diff=with_pixel_diff,
        max_pixel_diff_pct=round(max_pct, 4),
        avg_pixel_diff_pct=round(avg_pct, 4),
        total_text_blocks_added=text_added,
        total_text_blocks_removed=text_removed,
        total_layout_diffs=layout_diffs,
        total_style_diffs=style_diffs,
        total_link_diffs=link_diffs,
        total_meta_diffs=meta_diffs,
        total_heading_diffs=heading_diffs,
        total_image_diffs=image_diffs,
        total_icon_diffs=icon_diffs,
        total_typography_diffs=typography_diffs,
        total_form_diffs=form_diffs,
        total_accessibility_diffs=accessibility_diffs,
        overall_score=round(overall, 2),
    )
