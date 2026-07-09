
from fastapi import APIRouter, HTTPException
from threading import Thread
from app.storage.scan_store import load_scans, save_scans
from app.services.runner import run_magicrecon

router = APIRouter()

@router.post("/api/rerun/{scan_id}")
def rerun_scan(scan_id: str):
    scans = load_scans()
    scan = next((s for s in scans if s["scan_id"] == scan_id), None)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")

    # Reset scan status and timestamps
    scan["status"] = "created"
    scan["started_at"] = None
    scan["finished_at"] = None
    scan["pid"] = None
    save_scans(scans)

    # Start scan in background
    t = Thread(
        target=run_magicrecon,
        args=(scan["scan_id"], scan["target_type"], scan["target_value"], scan["mode"]),
        daemon=True
    )
    t.start()

    return {"success": True, "scan_id": scan_id}
