"""Compare accessibility attributes: alt texts, ARIA labels, roles."""
from typing import Any, Dict, List
from backend.models.comparison import AccessibilityDiffResult, AccessibilityIssueDiff


def compare(
    source_a11y: Dict[str, Any],
    target_a11y: Dict[str, Any],
    screenshot_name: str,
) -> AccessibilityDiffResult:
    diffs: List[AccessibilityIssueDiff] = []

    src_missing = {i["src"] for i in source_a11y.get("images_without_alt", [])}
    tgt_missing = {i["src"] for i in target_a11y.get("images_without_alt", [])}

    # Images that gained alt text in target (good)
    for src in src_missing - tgt_missing:
        diffs.append(AccessibilityIssueDiff(
            element=f"img[{src}]", issue="alt_text_added",
            source_value="(missing)", target_value="(present)",
        ))

    # Images that lost alt text in target (regression)
    for src in tgt_missing - src_missing:
        diffs.append(AccessibilityIssueDiff(
            element=f"img[{src}]", issue="alt_text_removed",
            source_value="(present)", target_value="(missing)",
        ))

    # Changed ARIA labels
    src_labels = {f"{e['tag']}#{e['id']}": e["label"] for e in source_a11y.get("aria_labels", [])}
    tgt_labels = {f"{e['tag']}#{e['id']}": e["label"] for e in target_a11y.get("aria_labels", [])}
    for key in src_labels.keys() & tgt_labels.keys():
        if src_labels[key] != tgt_labels[key]:
            diffs.append(AccessibilityIssueDiff(
                element=key, issue="aria_label_changed",
                source_value=src_labels[key], target_value=tgt_labels[key],
            ))

    # Changed ARIA roles
    src_roles = {f"{e['tag']}#{e['id']}": e["role"] for e in source_a11y.get("aria_roles", [])}
    tgt_roles = {f"{e['tag']}#{e['id']}": e["role"] for e in target_a11y.get("aria_roles", [])}
    for key in src_roles.keys() & tgt_roles.keys():
        if src_roles[key] != tgt_roles[key]:
            diffs.append(AccessibilityIssueDiff(
                element=key, issue="role_changed",
                source_value=src_roles[key], target_value=tgt_roles[key],
            ))

    return AccessibilityDiffResult(
        screenshot_name=screenshot_name,
        source_missing_alts=len(src_missing),
        target_missing_alts=len(tgt_missing),
        diffs=diffs,
    )
