"""Parse a navigation flow Excel file into a list of FlowStep objects.

Expected columns (case-insensitive, whitespace-trimmed):
  A: Step              - integer, unique
  B: Action            - one of FlowAction values
  C: Selector_Or_URL   - CSS selector, xpath=... expression, or full URL
  D: Value             - text for fill/select, "x,y" for scroll, expected text for assert
  E: Screenshot_Name   - unique name (alphanumeric + underscore), required for screenshot action
  F: Wait_Ms           - integer milliseconds to pause after action (default 0)
  G: Description       - human notes, ignored during execution

Rows with an empty Step column (e.g. header row, blank rows) are skipped automatically.
"""

from pathlib import Path
from typing import List

import openpyxl

from backend.models.flow import FlowAction, FlowStep


# Canonical column names after normalisation
_COL_STEP = "step"
_COL_ACTION = "action"
_COL_SELECTOR = "selector_or_url"
_COL_VALUE = "value"
_COL_SCREENSHOT = "screenshot_name"
_COL_WAIT = "wait_ms"
_COL_DESC = "description"

_REQUIRED_COLS = {_COL_STEP, _COL_ACTION}


def _normalise(value: object) -> str:
    """Return a clean lowercase string from a cell value, or empty string."""
    if value is None:
        return ""
    return str(value).strip().lower().replace(" ", "_")


def parse_flow(path: Path) -> List[FlowStep]:
    """Read *path* (.xlsx) and return an ordered list of FlowStep objects."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb.active

    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        raise ValueError("Excel file is empty")

    # Build column index map from the first row (headers)
    header_row = [_normalise(cell) for cell in rows[0]]
    col_idx: dict[str, int] = {}
    for i, name in enumerate(header_row):
        if name:
            col_idx[name] = i

    missing = _REQUIRED_COLS - col_idx.keys()
    if missing:
        raise ValueError(f"Excel is missing required columns: {missing}")

    def get(row: tuple, col: str, default=None):
        idx = col_idx.get(col)
        if idx is None or idx >= len(row):
            return default
        val = row[idx]
        return val if val is not None else default

    steps: List[FlowStep] = []
    for row_num, row in enumerate(rows[1:], start=2):
        raw_step = get(row, _COL_STEP)
        if raw_step is None or str(raw_step).strip() == "":
            continue  # skip blank rows

        try:
            step_num = int(raw_step)
        except (ValueError, TypeError):
            raise ValueError(f"Row {row_num}: Step must be an integer, got {raw_step!r}")

        raw_action = _normalise(get(row, _COL_ACTION, ""))
        try:
            action = FlowAction(raw_action)
        except ValueError:
            valid = [a.value for a in FlowAction]
            raise ValueError(
                f"Row {row_num}: Unknown action {raw_action!r}. Valid actions: {valid}"
            )

        screenshot_name = get(row, _COL_SCREENSHOT)
        if screenshot_name:
            screenshot_name = str(screenshot_name).strip()

        if action == FlowAction.SCREENSHOT and not screenshot_name:
            raise ValueError(
                f"Row {row_num}: action=screenshot requires a Screenshot_Name value"
            )

        wait_raw = get(row, _COL_WAIT, 0)
        try:
            wait_ms = int(wait_raw) if wait_raw else 0
        except (ValueError, TypeError):
            wait_ms = 0

        selector_raw = get(row, _COL_SELECTOR)
        value_raw = get(row, _COL_VALUE)
        desc_raw = get(row, _COL_DESC)

        steps.append(
            FlowStep(
                step=step_num,
                action=action,
                selector_or_url=str(selector_raw).strip() if selector_raw else None,
                value=str(value_raw).strip() if value_raw else None,
                screenshot_name=screenshot_name,
                wait_ms=wait_ms,
                description=str(desc_raw).strip() if desc_raw else None,
            )
        )

    wb.close()

    if not steps:
        raise ValueError("No valid steps found in the Excel flow file")

    # Sort by step number to handle out-of-order rows
    steps.sort(key=lambda s: s.step)
    return steps
