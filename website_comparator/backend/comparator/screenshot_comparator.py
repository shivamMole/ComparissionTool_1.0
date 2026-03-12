"""Pixel-level screenshot comparison using Pillow and numpy."""

from __future__ import annotations

from pathlib import Path
from typing import List

import numpy as np
from PIL import Image

from backend.config import config
from backend.models.comparison import DiffRegion, PixelDiffResult


def _pad_to(arr: np.ndarray, h: int, w: int) -> np.ndarray:
    """Pad a numpy image array with white (255) to reach (h, w, 3)."""
    pad_h = h - arr.shape[0]
    pad_w = w - arr.shape[1]
    return np.pad(arr, ((0, pad_h), (0, pad_w), (0, 0)), constant_values=255)


def _find_diff_regions(diff_mask: np.ndarray, max_regions: int) -> List[DiffRegion]:
    """Find bounding boxes of contiguous changed-pixel blobs via simple row/col scanning."""
    rows = np.any(diff_mask, axis=1)
    cols = np.any(diff_mask, axis=0)

    if not rows.any():
        return []

    # Split into horizontal bands separated by all-zero rows
    regions: List[DiffRegion] = []
    in_band = False
    band_start = 0

    for row_idx, active in enumerate(rows):
        if active and not in_band:
            in_band = True
            band_start = row_idx
        elif not active and in_band:
            in_band = False
            band_slice = diff_mask[band_start:row_idx, :]
            active_cols = np.where(np.any(band_slice, axis=0))[0]
            if len(active_cols) > 0:
                regions.append(
                    DiffRegion(
                        x=int(active_cols[0]),
                        y=band_start,
                        w=int(active_cols[-1] - active_cols[0] + 1),
                        h=row_idx - band_start,
                    )
                )
            if len(regions) >= max_regions:
                break

    if in_band:
        band_slice = diff_mask[band_start:, :]
        active_cols = np.where(np.any(band_slice, axis=0))[0]
        if len(active_cols) > 0:
            regions.append(
                DiffRegion(
                    x=int(active_cols[0]),
                    y=band_start,
                    w=int(active_cols[-1] - active_cols[0] + 1),
                    h=diff_mask.shape[0] - band_start,
                )
            )

    return regions[:max_regions]


def compare(source_path: Path, target_path: Path, diff_dir: Path) -> PixelDiffResult:
    """Compare two screenshots and write a diff image. Returns a PixelDiffResult."""
    diff_dir.mkdir(parents=True, exist_ok=True)

    src_img = np.array(Image.open(source_path).convert("RGB"))
    tgt_img = np.array(Image.open(target_path).convert("RGB"))

    # Normalise to the same canvas size (pad shorter with white)
    h = max(src_img.shape[0], tgt_img.shape[0])
    w = max(src_img.shape[1], tgt_img.shape[1])
    src_arr = _pad_to(src_img, h, w)
    tgt_arr = _pad_to(tgt_img, h, w)

    # Per-pixel L1 distance (sum of absolute channel deltas)
    diff_magnitude = np.abs(src_arr.astype(np.int32) - tgt_arr.astype(np.int32)).sum(axis=2)
    diff_mask = diff_magnitude > config.PIXEL_DIFF_THRESHOLD

    diff_pixels = int(diff_mask.sum())
    total_pixels = h * w
    diff_pct = round(diff_pixels / total_pixels * 100, 4) if total_pixels > 0 else 0.0

    # Build diff image: source with red highlights over changed regions
    diff_rgba = np.concatenate([src_arr, np.full((h, w, 1), 255, dtype=np.uint8)], axis=2)
    diff_rgba[diff_mask] = [255, 50, 50, 210]

    diff_path = diff_dir / f"{source_path.stem}_diff.png"
    Image.fromarray(diff_rgba.astype(np.uint8), "RGBA").save(str(diff_path))

    diff_regions = _find_diff_regions(diff_mask, config.MAX_DIFF_REGIONS)

    return PixelDiffResult(
        screenshot_name=source_path.stem,
        source_path=str(source_path),
        target_path=str(target_path),
        diff_path=str(diff_path),
        total_pixels=total_pixels,
        diff_pixels=diff_pixels,
        diff_percentage=diff_pct,
        diff_regions=diff_regions,
    )
