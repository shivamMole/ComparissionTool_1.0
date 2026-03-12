"""Compare form structure: fields, labels, placeholders, options."""
from typing import Any, Dict, List
from backend.models.comparison import FormDiffResult, FormFieldDiff


def _field_key(f: Dict) -> str:
    return f"{f.get('type','')}:{f.get('name','') or f.get('id','')}"


def compare(source_forms: List[Dict], target_forms: List[Dict], screenshot_name: str) -> FormDiffResult:
    # Flatten all fields across all forms
    src_fields = [field for form in source_forms for field in form.get("fields", [])]
    tgt_fields = [field for form in target_forms for field in form.get("fields", [])]

    src_map = {_field_key(f): f for f in src_fields}
    tgt_map = {_field_key(f): f for f in tgt_fields}

    diffs: List[FormFieldDiff] = []

    # Removed fields
    for key, f in src_map.items():
        if key not in tgt_map:
            diffs.append(FormFieldDiff(
                field_type=f.get("type", ""), name=key,
                change="removed", source_value=f.get("label", key),
            ))

    # Added fields
    for key, f in tgt_map.items():
        if key not in src_map:
            diffs.append(FormFieldDiff(
                field_type=f.get("type", ""), name=key,
                change="added", target_value=f.get("label", key),
            ))

    # Changed fields
    for key in src_map.keys() & tgt_map.keys():
        s, t = src_map[key], tgt_map[key]
        if s.get("placeholder", "") != t.get("placeholder", ""):
            diffs.append(FormFieldDiff(
                field_type=s.get("type", ""), name=key,
                change="placeholder_changed",
                source_value=s.get("placeholder", ""),
                target_value=t.get("placeholder", ""),
            ))
        if s.get("label", "") != t.get("label", ""):
            diffs.append(FormFieldDiff(
                field_type=s.get("type", ""), name=key,
                change="label_changed",
                source_value=s.get("label", ""),
                target_value=t.get("label", ""),
            ))
        if s.get("required") != t.get("required"):
            diffs.append(FormFieldDiff(
                field_type=s.get("type", ""), name=key,
                change="required_changed",
                source_value=str(s.get("required", False)),
                target_value=str(t.get("required", False)),
            ))

    return FormDiffResult(
        screenshot_name=screenshot_name,
        source_field_count=len(src_fields),
        target_field_count=len(tgt_fields),
        diffs=diffs,
    )
