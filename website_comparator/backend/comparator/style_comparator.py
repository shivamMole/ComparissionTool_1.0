"""CSS style comparison with categorised grouping."""
from typing import Any, Dict, List
from backend.config import STYLE_GROUPS
from backend.models.comparison import StyleDiffResult, StylePropertyDiff


def _norm(val: str) -> str:
    return " ".join(str(val).strip().split())


def compare(
    source_styles: Dict[str, Any],
    target_styles: Dict[str, Any],
    screenshot_name: str,
) -> StyleDiffResult:
    all_diffs: List[StylePropertyDiff] = []
    common_keys = set(source_styles.keys()) & set(target_styles.keys())

    for key in sorted(common_keys):
        s_props = source_styles[key]
        t_props = target_styles[key]
        for prop in sorted(set(s_props.keys()) | set(t_props.keys())):
            s_val = _norm(s_props.get(prop, ""))
            t_val = _norm(t_props.get(prop, ""))
            if s_val != t_val:
                all_diffs.append(StylePropertyDiff(
                    selector=key, property=prop,
                    source_value=s_val, target_value=t_val,
                ))

    def _group(name: str) -> List[StylePropertyDiff]:
        props = STYLE_GROUPS.get(name, set())
        return [d for d in all_diffs if d.property in props]

    return StyleDiffResult(
        screenshot_name=screenshot_name,
        diffs=all_diffs,
        color_diffs=_group("color"),
        typography_diffs=_group("typography"),
        spacing_diffs=_group("spacing"),
        border_diffs=_group("border"),
        layout_diffs=_group("layout"),
        effect_diffs=_group("effect"),
    )
