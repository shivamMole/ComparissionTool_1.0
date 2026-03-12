from .comparison import ComparisonResult

# ReportModel is an alias for ComparisonResult — the full result IS the report data.
# json_reporter serialises it to JSON; html_reporter renders it to HTML via Jinja2.
ReportModel = ComparisonResult
