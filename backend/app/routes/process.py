from fastapi import APIRouter, HTTPException
from app.services.process_tracker import ProcessTracker

router = APIRouter(prefix="/process", tags=["process"])

@router.get("/metrics/{scan_id}")
def get_process_metrics(scan_id: str):
    """Get CPU, memory, and runtime metrics for a running scan"""
    metrics = ProcessTracker.get_process_metrics(scan_id)
    if not metrics:
        raise HTTPException(status_code=404, detail="Scan not found or not running")
    return metrics

@router.get("/phase/{scan_id}")
def get_phase_progress(scan_id: str):
    """Get current phase and progress information"""
    progress = ProcessTracker.get_phase_progress(scan_id)
    if not progress:
        raise HTTPException(status_code=404, detail="Scan not found")
    return progress

@router.get("/tracking/{scan_id}")
def get_full_tracking(scan_id: str):
    """Get combined process metrics and phase progress"""
    tracking = ProcessTracker.get_full_tracking_info(scan_id)
    if not tracking:
        raise HTTPException(status_code=404, detail="Scan not found")
    return tracking
