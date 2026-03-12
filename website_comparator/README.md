# Website Comparator

A web application for **infrastructure migration testing** that compares a source website against a target website across multiple pages/screens and generates a detailed comparison report.

## What It Compares

For each screen defined in the navigation flow:
- **Visual diff** — pixel-level screenshot comparison with highlighted changed regions
- **Content diff** — visible text, headings, and paragraph differences
- **Layout diff** — element position and size changes (bounding boxes)
- **Style diff** — computed CSS property differences (colours, fonts, spacing)
- **Link diff** — missing or new hyperlinks

## Project Structure

```
website_comparator/
├── backend/          # Python FastAPI backend
│   ├── main.py       # App entry point
│   ├── config.py     # Settings
│   ├── api/          # REST + WebSocket routes
│   ├── comparator/   # Browser runner + all comparison modules
│   ├── models/       # Pydantic data models
│   ├── reporter/     # JSON and HTML report generators
│   └── storage/      # In-memory job store
├── frontend/         # React + Vite + Tailwind UI
├── excel_templates/  # Example navigation flow Excel file
└── scripts/          # Helper scripts
```

## Setup

### Prerequisites
- Python 3.11+
- Node.js 20+

### 1. Backend

```bash
cd website_comparator

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browser (Chromium)
playwright install chromium

# Generate the Excel template
python scripts/create_excel_template.py
```

### 2. Frontend

```bash
cd frontend
npm install
```

## Running

Open **two terminals**:

**Terminal 1 — Backend:**
```bash
cd website_comparator
source .venv/bin/activate
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd website_comparator/frontend
npm run dev
```

Open your browser at **http://localhost:5173**

## Usage

1. **Enter URLs** — Paste the source and target website URLs.
2. **Choose viewport** — Desktop (1920×1080) or Mobile (375×812).
3. **Upload navigation flow** — Upload your Excel `.xlsx` file (see template below).
4. **Click Start** — Watch real-time progress as both sites are automated.
5. **View report** — Side-by-side screenshots, diff overlay, and detailed diff tables.
6. **Download** — Click "Download HTML Report" for a self-contained offline report.

## Navigation Flow Excel Format

Download the template from `excel_templates/navigation_flow_template.xlsx`.

| Column | Header | Required | Description |
|--------|--------|----------|-------------|
| A | Step | Yes | Unique integer, processed in order |
| B | Action | Yes | One of: `navigate`, `click`, `fill`, `select`, `wait`, `screenshot`, `hover`, `scroll`, `assert_text`, `assert_visible` |
| C | Selector_Or_URL | Conditional | CSS selector (or `xpath=...`), or full URL for `navigate` |
| D | Value | Conditional | Text for `fill`; option for `select`; `"x,y"` pixels for `scroll`; expected substring for `assert_text` |
| E | Screenshot_Name | Conditional | **Required for `screenshot`**. Unique name (alphanumeric + underscore) — used as filename and tab label in report |
| F | Wait_Ms | Optional | Milliseconds to pause after the action (default: 0) |
| G | Description | Optional | Human-readable notes, not executed |

### Example flow

```
Step | Action         | Selector_Or_URL             | Value   | Screenshot_Name | Wait_Ms
-----|----------------|-----------------------------|---------|-----------------|--------
1    | navigate       | https://source.example.com  |         |                 | 1000
2    | screenshot     |                             |         | homepage        | 0
3    | click          | #login-link                 |         |                 | 500
4    | fill           | input[name="username"]      | admin   |                 | 0
5    | fill           | input[name="password"]      | pass123 |                 | 0
6    | click          | button[type="submit"]       |         |                 | 2000
7    | assert_visible | .dashboard-header           |         |                 | 0
8    | screenshot     |                             |         | dashboard       | 0
```

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/compare` | Start a comparison (multipart: `source_url`, `target_url`, `flow_file`, `viewport`) |
| GET | `/api/jobs/{job_id}` | Get job status and progress |
| GET | `/api/reports/{job_id}?format=json` | Get full comparison result as JSON |
| GET | `/api/reports/{job_id}?format=html` | Download self-contained HTML report |
| WS | `/ws/jobs/{job_id}` | Stream real-time progress events |
| GET | `/health` | Health check |

## Configuration

Environment variables (prefix `WC_`):

| Variable | Default | Description |
|----------|---------|-------------|
| `WC_JOBS_DIR` | `jobs` | Directory to store job artifacts |
| `WC_HEADLESS` | `true` | Run browser headlessly |
| `WC_BROWSER_TIMEOUT_MS` | `30000` | Default action timeout |
| `WC_NAVIGATION_TIMEOUT_MS` | `60000` | Page navigation timeout |
| `WC_PIXEL_DIFF_THRESHOLD` | `45` | Per-pixel RGB delta sum to count as "different" |
