"""Parse a 'URL pairs' Excel file: each row = one source+target comparison."""

from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import openpyxl
from pydantic import BaseModel


class UrlPair(BaseModel):
    label: Optional[str] = None
    source_url: str
    target_url: str


def parse_url_pairs(path: Path) -> List[UrlPair]:
    """Parse an Excel file with columns: label (optional), source_url, target_url.

    Accepted column name aliases (case-insensitive):
      source_url  → source, src_url, src, from_url
      target_url  → target, tgt_url, tgt, to_url
      label       → label, name, description, page, title
    """
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.active

    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        return []

    header = [str(c).strip().lower() if c is not None else "" for c in rows[0]]

    def _find(aliases: list[str]) -> Optional[int]:
        for name in aliases:
            if name in header:
                return header.index(name)
        return None

    src_idx = _find(["source_url", "source", "src_url", "src", "from_url"])
    tgt_idx = _find(["target_url", "target", "tgt_url", "tgt", "to_url"])
    lbl_idx = _find(["label", "name", "description", "page", "title"])

    if src_idx is None or tgt_idx is None:
        raise ValueError(
            "URL pairs Excel must have 'source_url' and 'target_url' columns. "
            f"Found columns: {header}"
        )

    pairs: List[UrlPair] = []
    for row in rows[1:]:
        src = row[src_idx] if src_idx < len(row) else None
        tgt = row[tgt_idx] if tgt_idx < len(row) else None
        lbl = row[lbl_idx] if lbl_idx is not None and lbl_idx < len(row) else None

        if not src or not tgt:
            continue

        src = str(src).strip()
        tgt = str(tgt).strip()

        if not src.startswith("http") or not tgt.startswith("http"):
            continue

        pairs.append(UrlPair(
            label=str(lbl).strip() if lbl else None,
            source_url=src,
            target_url=tgt,
        ))

    return pairs
