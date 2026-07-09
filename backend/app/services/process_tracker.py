import psutil
import time
from pathlib import Path
from typing import Optional, Dict, Any
from app.storage.scan_store import load_scans, save_scans

class ProcessTracker:
    """Track process metrics for running scans"""
    
    @staticmethod
    def get_process_metrics(scan_id: str) -> Optional[Dict[str, Any]]:
        """Get CPU, memory, and runtime metrics for a running scan"""
        try:
            scans = load_scans()
            scan = next((s for s in scans if s["scan_id"] == scan_id), None)
            
            if not scan or scan.get("status") != "running" or not scan.get("pid"):
                return None
            
            pid = scan.get("pid")
            try:
                process = psutil.Process(pid)
                
                # Get process metrics
                with process.oneshot():
                    cpu_percent = process.cpu_percent(interval=0.1)
                    memory_info = process.memory_info()
                    memory_mb = memory_info.rss / (1024 * 1024)
                    
                    # Calculate runtime
                    create_time = process.create_time()
                    runtime_seconds = time.time() - create_time
                    
                    return {
                        "scan_id": scan_id,
                        "pid": pid,
                        "status": scan.get("status"),
                        "cpu_percent": round(cpu_percent, 2),
                        "memory_mb": round(memory_mb, 2),
                        "runtime_seconds": int(runtime_seconds),
                        "is_running": process.is_running(),
                    }
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                # Process no longer exists or is inaccessible
                return {
                    "scan_id": scan_id,
                    "pid": pid,
                    "status": "completed",
                    "is_running": False,
                    "error": "Process not found"
                }
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def get_phase_progress(scan_id: str) -> Optional[Dict[str, Any]]:
        """Detect which phase is currently running based on live logs"""
        try:
            from app.services.log_store import get_logs
            
            logs = get_logs(scan_id)
            if not logs:
                return None
            
            log_text = "\n".join(logs)
            
            # Detect phases from log content
            phases = {
                "passive": "[*] STARTING PASSIVE SCAN" in log_text or "Phase: Crawling" in log_text,
                "active": "[*] STARTING ACTIVE SCAN" in log_text or "Nmap scan" in log_text,
                "vulnerabilities": "[*] STARTING VULNERABILITY SCAN" in log_text or "XSS" in log_text or "SQLi" in log_text,
            }
            
            # Count completed phases
            completed_phases = sum(1 for v in phases.values() if v)
            
            # Detect current phase
            current_phase = None
            if "[*] STARTING PASSIVE SCAN" in log_text or ("Phase: Crawling" in log_text and "STARTING ACTIVE SCAN" not in log_text):
                current_phase = "passive"
            elif "[*] STARTING ACTIVE SCAN" in log_text or ("Nmap scan" in log_text and "STARTING VULNERABILITY SCAN" not in log_text):
                current_phase = "active"
            elif "[*] STARTING VULNERABILITY SCAN" in log_text or "XSS" in log_text:
                current_phase = "vulnerabilities"
            
            return {
                "scan_id": scan_id,
                "current_phase": current_phase,
                "completed_phases": completed_phases,
                "total_phases": 3,
                "progress_percent": int((completed_phases / 3) * 100),
                "phases_detected": phases,
            }
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def get_full_tracking_info(scan_id: str) -> Optional[Dict[str, Any]]:
        """Get combined process metrics and phase progress"""
        metrics = ProcessTracker.get_process_metrics(scan_id)
        phase_progress = ProcessTracker.get_phase_progress(scan_id)
        
        if not metrics and not phase_progress:
            return None
        
        return {
            "scan_id": scan_id,
            "metrics": metrics or {},
            "phase_progress": phase_progress or {},
            "timestamp": time.time(),
        }
