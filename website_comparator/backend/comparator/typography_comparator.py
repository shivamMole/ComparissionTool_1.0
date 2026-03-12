"""Compare per-element-type typography properties."""
from typing import Any, Dict, List
from backend.models.comparison import TypographyDiffResult, TypographyElementDiff

_IMPORTANT = [
    "font-family", "font-size", "font-weight", "font-style",
    "line-height", "letter-spacing", "text-transform",
    "text-decoration", "color",
]


def _norm(v: str) -> str:
    return " ".join(str(v).strip().split())


def compare(
    source_typo: Dict[str, Any],
    target_typo: Dict[str, Any],
    screenshot_name: str,
) -> TypographyDiffResult:
    diffs: List[TypographyElementDiff] = []
    common_tags = set(source_typo.keys()) & set(target_typo.keys())

    for tag in sorted(common_tags):
        s_props = source_typo[tag]
        t_props = target_typo[tag]
        for prop in _IMPORTANT:
            s_val = _norm(s_props.get(prop, ""))
            t_val = _norm(t_props.get(prop, ""))
            if s_val != t_val:
                diffs.append(TypographyElementDiff(
                    element=tag, property=prop,
                    source_value=s_val, target_value=t_val,
                ))

    return TypographyDiffResult(screenshot_name=screenshot_name, diffs=diffs)
