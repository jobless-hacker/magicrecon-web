from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

from app.auth import get_current_user
from app.logger import logger
from app.routes import scans, logs, results, process
from app.storage.scan_store import get_all_scans

BASE_DIR = Path(__file__).resolve().parent.parent.parent
TEMPLATES_DIR = BASE_DIR / "frontend" / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

import os

# --- Startup scan status cleanup ---
def cleanup_orphaned_scans():
    from app.storage.scan_store import load_scans, save_scans
    from datetime import datetime
    scans = load_scans()
    changed = False
    for scan in scans:
        if scan.get("status") == "running":
            pid = scan.get("pid")
            if not pid:
                scan["status"] = "failed"
                scan["finished_at"] = datetime.utcnow().isoformat()
                changed = True
            else:
                try:
                    os.kill(pid, 0)
                except OSError:
                    scan["status"] = "failed"
                    scan["finished_at"] = datetime.utcnow().isoformat()
                    scan["pid"] = None
                    changed = True
    if changed:
        save_scans(scans)
    logger.info("Startup cleanup complete")


@asynccontextmanager
async def lifespan(app):
    # Startup
    cleanup_orphaned_scans()
    yield
    # Shutdown (nothing needed)


app = FastAPI(dependencies=[Depends(get_current_user)], lifespan=lifespan)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "frontend" / "static")), name="static")

app.include_router(scans.router)
app.include_router(logs.router)
app.include_router(results.router)
app.include_router(process.router)
from app.routes import rerun
app.include_router(rerun.router)

# Dashboard route at root
@app.get("/", response_class=HTMLResponse)
async def dashboard_page(request: Request):
    scans = get_all_scans() or []
    total = len(scans)
    running = sum(1 for s in scans if s.get('status') == 'running')
    completed = sum(1 for s in scans if s.get('status') == 'completed')
    failed = sum(1 for s in scans if s.get('status') == 'failed')
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "scans": scans[-10:][::-1],
            "total": total,
            "running": running,
            "completed": completed,
            "failed": failed
        }
    )

@app.get("/new", response_class=HTMLResponse)
async def new_scan_page(request: Request):
    return templates.TemplateResponse("new_scan.html", {"request": request})

@app.get("/history", response_class=HTMLResponse)
async def history_page(request: Request):
    return templates.TemplateResponse("history.html", {"request": request})

@app.get("/live", response_class=HTMLResponse)
async def live_page(request: Request):
    return templates.TemplateResponse("scan_live.html", {"request": request})

@app.get("/results-view", response_class=HTMLResponse)
async def results_view(request: Request):
    return templates.TemplateResponse("results.html", {"request": request})
