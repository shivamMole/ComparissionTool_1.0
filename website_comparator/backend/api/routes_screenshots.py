"""GET /api/screenshots?path=<absolute_path> — serve screenshot images.

Only files inside the configured JOBS_DIR are served to prevent path traversal.
"""

from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from backend.config import config

router = APIRouter()


@router.get("/screenshots")
async def get_screenshot(path: str = Query(...)):
    file_path = Path(path).resolve()
    jobs_dir = config.JOBS_DIR.resolve()

    # Security: ensure requested path is inside JOBS_DIR
    try:
        file_path.relative_to(jobs_dir)
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied")

    if not file_path.exists() or not file_path.is_file():
        raise HTTPException(status_code=404, detail="Screenshot not found")

    suffix = file_path.suffix.lower()
    media_type = "image/png" if suffix == ".png" else "image/jpeg"
    return FileResponse(path=str(file_path), media_type=media_type)
