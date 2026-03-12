"""Layout comparison: compare element bounding boxes between source and target."""

from __future__ import annotations

from typing import Any, Dict, List

from backend.models.comparison import LayoutDiffResult, LayoutPositionDiff

# Minimum delta (pixels) to report as a layout difference
_POSITION_THRESHOLD = 5
_SIZE_THRESHOLD = 5


def compare(
    source_layout: Dict[str, Any],
    target_layout: Dict[str, Any],
    screenshot_name: str,
) -> LayoutDiffResult:
    src_keys = set(source_layout.keys())
    tgt_keys = set(target_layout.keys())

    missing_in_target = sorted(src_keys - tgt_keys)
    missing_in_source = sorted(tgt_keys - src_keys)

    position_diffs: List[LayoutPositionDiff] = []
    common_keys = src_keys & tgt_keys

    for key in sorted(common_keys):
        s = source_layout[key]
        t = target_layout[key]

        dx = abs(t.get("x", 0) - s.get("x", 0))
        dy = abs(t.get("y", 0) - s.get("y", 0))
        dw = abs(t.get("width", 0) - s.get("width", 0))
        dh = abs(t.get("height", 0) - s.get("height", 0))

        if dx > _POSITION_THRESHOLD or dy > _POSITION_THRESHOLD or dw > _SIZE_THRESHOLD or dh > _SIZE_THRESHOLD:
            position_diffs.append(
                LayoutPositionDiff(
                    selector=key,
                    dx=round(dx, 1),
                    dy=round(dy, 1),
                    dw=round(dw, 1),
                    dh=round(dh, 1),
                )
            )

    return LayoutDiffResult(
        screenshot_name=screenshot_name,
        position_diffs=position_diffs,
        missing_in_target=missing_in_target,
        missing_in_source=missing_in_source,
    )
