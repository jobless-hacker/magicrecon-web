from fastapi import APIRouter, Form, HTTPException, Response, Query, Request
from threading import Thread
import os
import signal
import csv
import io
import time

from app.models.scan import Scan
from app.storage.scan_store import add_scan, get_all_scans, load_scans, save_scans
from app.services.runner import run_magicrecon

router = APIRouter(
    prefix="/scans",
    tags=["Scans"]
)

_last_scan_time = {}
_RATE_LIMIT_SECONDS = 10  # One scan per 10 seconds per IP

# -------------------------------
# CREATE NEW SCAN (FROM UI FORM)
# -------------------------------
@router.post("/create")
def create_scan(
    request: Request,
    target_type: str = Form(...),
    target_value: str = Form(...),
    mode: str = Form(...)
):
    client_ip = request.client.host
    now = time.time()
    if client_ip in _last_scan_time and (now - _last_scan_time[client_ip]) < _RATE_LIMIT_SECONDS:
        raise HTTPException(status_code=429, detail="Rate limit: wait before starting another scan")
    _last_scan_time[client_ip] = now

    # Create scan object
    scan = Scan.create(
        target_type=target_type,
        target_value=target_value,
        mode=mode
    )

    # Save scan to storage
    add_scan(scan)

    # Run MagicRecon in background thread
    t = Thread(
        target=run_magicrecon,
        args=(scan.scan_id, target_type, target_value, mode),
        daemon=True
    )
    t.start()

    return {
        "message": "Scan started",
        "scan_id": scan.scan_id
    }

# -------------------------------
# LIST ALL SCANS (SCAN HISTORY)
# -------------------------------

@router.get("/", summary="List all scans")
def list_scans():
    return get_all_scans()

# -------------------------------
# EXPORT SCAN HISTORY
# -------------------------------
@router.get("/export")
def export_scans(format: str = Query("csv", enum=["csv", "json"])):
    scans = get_all_scans()
    if format == "json":
        import json
        return Response(
            content=json.dumps(scans, indent=2, default=str),
            media_type="application/json",
            headers={
                "Content-Disposition": "attachment; filename=scan_history.json"
            }
        )
    # CSV export
    if not scans:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["scan_id", "target_type", "target_value", "mode", "status", "created_at", "started_at", "finished_at"])
        csv_data = output.getvalue()
        output.close()
        return Response(
            content=csv_data,
            media_type="text/csv",
            headers={
                "Content-Disposition": "attachment; filename=scan_history.csv"
            }
        )
    # Use keys from first scan for header
    output = io.StringIO()
    fieldnames = ["scan_id", "target_type", "target_value", "mode", "status", "created_at", "started_at", "finished_at"]
    writer = csv.DictWriter(output, fieldnames=fieldnames, extrasaction='ignore')
    writer.writeheader()
    for scan in scans:
        row = {k: scan.get(k, "") for k in fieldnames}
        for k in ["created_at", "started_at", "finished_at"]:
            v = row.get(k)
            if v and not isinstance(v, str):
                row[k] = str(v)
        writer.writerow(row)
    csv_data = output.getvalue()
    output.close()
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=scan_history.csv"
        }
    )

# -------------------------------
# STOP A RUNNING SCAN
# -------------------------------
@router.post("/stop/{scan_id}")
def stop_scan(scan_id: str):
    scans = load_scans()

    for scan in scans:
        if scan["scan_id"] == scan_id:
            pid = scan.get("pid")
            if not pid:
                raise HTTPException(status_code=400, detail="No running process")

            try:
                os.kill(pid, signal.SIGTERM)
                scan["status"] = "stopped"
                save_scans(scans)
                return {"message": "Scan stopped"}
            except ProcessLookupError:
                raise HTTPException(status_code=404, detail="Process not found")

    raise HTTPException(status_code=404, detail="Scan not found")
