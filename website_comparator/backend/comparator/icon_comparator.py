"""Compare icons (SVG, icon-font, img-icon) between source and target."""
from typing import Any, Dict, List
from backend.models.comparison import IconDiffResult, IconItem


def compare(source_icons: List[Dict], target_icons: List[Dict], screenshot_name: str) -> IconDiffResult:
    def to_item(d: Dict) -> IconItem:
        return IconItem(type=d.get("type", ""), identifier=d.get("identifier", ""), aria_label=d.get("aria_label", ""))

    src_items = [to_item(d) for d in source_icons]
    tgt_items = [to_item(d) for d in target_icons]

    src_ids = {i.identifier for i in src_items}
    tgt_ids = {i.identifier for i in tgt_items}

    missing_in_target = [i for i in src_items if i.identifier not in tgt_ids]
    extra_in_target   = [i for i in tgt_items if i.identifier not in src_ids]

    return IconDiffResult(
        screenshot_name=screenshot_name,
        source_count=len(src_items),
        target_count=len(tgt_items),
        missing_in_target=missing_in_target,
        extra_in_target=extra_in_target,
    )
