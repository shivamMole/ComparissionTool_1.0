"""Compare <img> elements between source and target pages."""
from typing import Any, Dict, List
from urllib.parse import urlparse

from backend.models.comparison import ImageAltChange, ImageDiffResult, ImageItem


def _normalise_src(src: str) -> str:
    """Strip scheme+host so cross-domain comparisons still match on path."""
    try:
        p = urlparse(src)
        return p.path + ("?" + p.query if p.query else "")
    except Exception:
        return src


def compare(source_images: List[Dict], target_images: List[Dict], screenshot_name: str) -> ImageDiffResult:
    src_items = [
        ImageItem(src=img["src"], alt=img["alt"], width=img["display_width"], height=img["display_height"])
        for img in source_images
    ]
    tgt_items = [
        ImageItem(src=img["src"], alt=img["alt"], width=img["display_width"], height=img["display_height"])
        for img in target_images
    ]

    src_by_path = {_normalise_src(i.src): i for i in src_items}
    tgt_by_path = {_normalise_src(i.src): i for i in tgt_items}

    missing_in_target = [i for p, i in src_by_path.items() if p not in tgt_by_path]
    extra_in_target   = [i for p, i in tgt_by_path.items() if p not in src_by_path]

    alt_changes: List[ImageAltChange] = []
    for path, src_img in src_by_path.items():
        if path in tgt_by_path:
            tgt_img = tgt_by_path[path]
            if src_img.alt.strip() != tgt_img.alt.strip():
                alt_changes.append(ImageAltChange(
                    src=src_img.src,
                    source_alt=src_img.alt,
                    target_alt=tgt_img.alt,
                ))

    return ImageDiffResult(
        screenshot_name=screenshot_name,
        source_images=src_items,
        target_images=tgt_items,
        missing_in_target=missing_in_target,
        extra_in_target=extra_in_target,
        alt_changed=alt_changes,
    )
