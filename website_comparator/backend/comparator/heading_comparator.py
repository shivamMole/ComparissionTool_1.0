"""Compare heading hierarchy (h1–h6)."""
import difflib
from typing import Any, Dict, List
from backend.models.comparison import HeadingDiffResult, HeadingItem, HeadingChange


def compare(source_headings: List[Dict], target_headings: List[Dict], screenshot_name: str) -> HeadingDiffResult:
    src_items = [HeadingItem(level=h["level"], text=h["text"]) for h in source_headings]
    tgt_items = [HeadingItem(level=h["level"], text=h["text"]) for h in target_headings]

    src_texts = [f"{h.level}:{h.text}" for h in src_items]
    tgt_texts = [f"{h.level}:{h.text}" for h in tgt_items]
    src_set = set(src_texts)
    tgt_set = set(tgt_texts)

    added   = [h for h in tgt_items if f"{h.level}:{h.text}" not in src_set]
    removed = [h for h in src_items if f"{h.level}:{h.text}" not in tgt_set]

    # Changed: same level, different text (pair by level+index)
    changed: List[HeadingChange] = []
    matcher = difflib.SequenceMatcher(None, src_texts, tgt_texts, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "replace":
            for s, t in zip(src_items[i1:i2], tgt_items[j1:j2]):
                if s.level == t.level and s.text != t.text:
                    changed.append(HeadingChange(level=s.level, source_text=s.text, target_text=t.text))

    return HeadingDiffResult(
        screenshot_name=screenshot_name,
        source_headings=src_items,
        target_headings=tgt_items,
        added=added,
        removed=removed,
        changed=changed,
    )
