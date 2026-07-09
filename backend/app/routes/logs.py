from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import asyncio
from app.services.log_store import get_logs
from app.storage.scan_store import load_scans

router = APIRouter(prefix="/ws", tags=["logs"])

@router.websocket("/logs/{scan_id}")
async def stream_logs(websocket: WebSocket, scan_id: str):
    await websocket.accept()
    sent = 0

    try:
        while True:
            logs = get_logs(scan_id)
            while sent < len(logs):
                await websocket.send_text(logs[sent])
                sent += 1
            
            # Check if scan is finished
            scans = load_scans()
            scan = next((s for s in scans if s["scan_id"] == scan_id), None)
            if scan and scan.get("status") in ("completed", "failed", "stopped"):
                # Send remaining logs then close
                logs = get_logs(scan_id)
                while sent < len(logs):
                    await websocket.send_text(logs[sent])
                    sent += 1
                await websocket.close()
                break
            
            await asyncio.sleep(0.5)
    except WebSocketDisconnect:
        pass
