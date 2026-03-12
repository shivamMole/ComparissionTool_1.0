"""Compare page meta / SEO data."""
from typing import Any, Dict, List
from backend.models.comparison import MetaDiffResult, MetaFieldDiff

_FIELDS = [
    "title", "description", "keywords", "author", "robots", "viewport",
    "og_title", "og_description", "og_image", "og_url", "og_type",
    "twitter_title", "twitter_desc", "twitter_image",
    "canonical", "favicon", "charset", "lang",
]


def compare(source_meta: Dict[str, Any], target_meta: Dict[str, Any], screenshot_name: str) -> MetaDiffResult:
    diffs: List[MetaFieldDiff] = []
    for field in _FIELDS:
        s_val = str(source_meta.get(field, "")).strip()
        t_val = str(target_meta.get(field, "")).strip()
        if s_val != t_val:
            diffs.append(MetaFieldDiff(field=field, source_value=s_val, target_value=t_val))
    return MetaDiffResult(
        screenshot_name=screenshot_name,
        source_title=str(source_meta.get("title", "")).strip(),
        target_title=str(target_meta.get("title", "")).strip(),
        diffs=diffs,
        source_meta={f: str(source_meta.get(f, "")) for f in _FIELDS},
        target_meta={f: str(target_meta.get(f, "")) for f in _FIELDS},
    )
