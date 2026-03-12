"""Generate the navigation_flow_template.xlsx example file.

Run from the project root:
    python scripts/create_excel_template.py
"""

from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


def create_template() -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Navigation Flow"

    # Header row styling
    header_font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill("solid", fgColor="1A365D")
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    thin_border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin"),
    )

    headers = [
        ("Step", 8),
        ("Action", 16),
        ("Selector_Or_URL", 40),
        ("Value", 24),
        ("Screenshot_Name", 22),
        ("Wait_Ms", 10),
        ("Description", 40),
    ]

    for col_idx, (header, width) in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = thin_border
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    ws.row_dimensions[1].height = 28

    # Example rows
    example_rows = [
        (1,  "navigate",        "https://source.example.com", "",            "",              1000, "Open homepage"),
        (2,  "screenshot",      "",                           "",            "homepage",      0,    "Capture initial homepage state"),
        (3,  "click",           "#login-link",                "",            "",              500,  "Click login navigation link"),
        (4,  "fill",            "input[name='username']",     "admin",       "",              0,    "Enter username"),
        (5,  "fill",            "input[name='password']",     "secret123",   "",              0,    "Enter password"),
        (6,  "click",           "button[type='submit']",      "",            "",              2000, "Submit login form"),
        (7,  "assert_visible",  ".dashboard-header",          "",            "",              0,    "Verify login succeeded"),
        (8,  "screenshot",      "",                           "",            "dashboard",     0,    "Capture dashboard after login"),
        (9,  "click",           "nav a[href='/reports']",     "",            "",              1000, "Navigate to reports section"),
        (10, "screenshot",      "",                           "",            "reports_page",  0,    "Capture reports listing"),
        (11, "click",           ".report-row:first-child",    "",            "",              1500, "Open first report"),
        (12, "screenshot",      "",                           "",            "report_detail", 0,    "Capture report detail view"),
        (13, "scroll",          "",                           "0,800",       "",              500,  "Scroll down to see more content"),
        (14, "screenshot",      "",                           "",            "report_scrolled", 0,  "Capture scrolled view"),
    ]

    row_fill_even = PatternFill("solid", fgColor="F7FAFC")
    row_fill_odd  = PatternFill("solid", fgColor="FFFFFF")
    data_align = Alignment(vertical="center", wrap_text=False)

    for row_idx, row_data in enumerate(example_rows, start=2):
        fill = row_fill_even if row_idx % 2 == 0 else row_fill_odd
        for col_idx, value in enumerate(row_data, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.fill = fill
            cell.alignment = data_align
            cell.border = thin_border
        ws.row_dimensions[row_idx].height = 18

    # Freeze header row
    ws.freeze_panes = "A2"

    # Add a Notes sheet
    notes_ws = wb.create_sheet("Notes")
    notes = [
        ("Column",          "Allowed Values / Format",                        "Notes"),
        ("Step",            "Integer (1, 2, 3 …)",                            "Must be unique. Rows are sorted by Step number."),
        ("Action",          "navigate | click | fill | select | wait | screenshot | hover | scroll | assert_text | assert_visible",
                            "Case-insensitive."),
        ("Selector_Or_URL", "CSS selector, xpath=... , or full URL",           "Required for most actions. Use xpath= prefix for XPath."),
        ("Value",           "Text string, option label, or 'x,y' for scroll", "Required for fill, select, scroll, assert_text."),
        ("Screenshot_Name", "Alphanumeric + underscore (e.g. dashboard)",      "Required when Action=screenshot. Must be unique."),
        ("Wait_Ms",         "Integer (milliseconds)",                          "Pause after action. Default 0."),
        ("Description",     "Any text",                                        "Human notes only. Not executed."),
    ]
    notes_ws.column_dimensions["A"].width = 20
    notes_ws.column_dimensions["B"].width = 70
    notes_ws.column_dimensions["C"].width = 55
    for r, row_data in enumerate(notes, start=1):
        for c, val in enumerate(row_data, start=1):
            cell = notes_ws.cell(row=r, column=c, value=val)
            if r == 1:
                cell.font = Font(bold=True)
                cell.fill = PatternFill("solid", fgColor="EBF8FF")

    output = Path("excel_templates/navigation_flow_template.xlsx")
    output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)
    print(f"Template saved to {output.resolve()}")


if __name__ == "__main__":
    create_template()
