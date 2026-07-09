import re
from pathlib import Path
import subprocess
import os
from datetime import datetime
from app.storage.scan_store import load_scans, save_scans
from app.services.log_store import add_log
from app.logger import logger

MAGICRECON_PATH = Path(__file__).resolve().parents[2] / "magicRecon" / "magicrecon.sh"


def validate_target(target_type, target_value):
    if target_type in ('domain', 'wildcard'):
        # Only allow valid domain characters
        if not re.match(r'^[a-zA-Z0-9][a-zA-Z0-9._-]*\.[a-zA-Z]{2,}$', target_value):
            raise ValueError(f'Invalid target: {target_value}')
    elif target_type == 'list':
        # Only allow safe file paths
        if not re.match(r'^[a-zA-Z0-9/_.-]+$', target_value):
            raise ValueError(f'Invalid list path: {target_value}')


def run_magicrecon(scan_id, target_type, target_value, mode):
    scans = load_scans()

    try:
        validate_target(target_type, target_value)
    except ValueError as e:
        logger.error(f"Target validation failed for scan {scan_id}: {e}")
        add_log(scan_id, f"[ERROR] {str(e)}")
        for scan in scans:
            if scan["scan_id"] == scan_id:
                scan["status"] = "failed"
                scan["finished_at"] = datetime.utcnow().isoformat()
                break
        save_scans(scans)
        return

    for scan in scans:
        if scan["scan_id"] == scan_id:
            scan["status"] = "running"
            scan["started_at"] = datetime.utcnow().isoformat()
            break
    save_scans(scans)

    cmd = ["bash", str(MAGICRECON_PATH)]

    # Always use domain_scanid as the working directory
    results_dir = f"{target_value}_{scan_id}"
    if target_type == "domain":
        cmd += ["-d", target_value]
    elif target_type == "wildcard":
        cmd += ["-w", target_value]
    elif target_type == "list":
        cmd += ["-l", target_value]
    # Pass results_dir as an environment variable
    env = dict(**os.environ, RESULTS_DIR=results_dir)

    if mode == "all":
        cmd.append("-a")
    elif mode == "passive":
        cmd.append("-p")
    elif mode == "active":
        cmd.append("-x")
    elif mode == "recon":
        cmd.append("-r")
    elif mode == "vulnerabilities":
        cmd.append("-v")
    elif mode == "massive":
        cmd.append("-m")

    logger.info(f"Starting scan {scan_id}: {target_type} {target_value} mode={mode}")

    process = None
    try:
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            env=env
        )

        # Save PID
        scans = load_scans()
        for scan in scans:
            if scan["scan_id"] == scan_id:
                scan["pid"] = process.pid
                save_scans(scans)
                break

        for line in process.stdout:
            add_log(scan_id, line.rstrip())

        process.wait()

        final_status = "completed" if process.returncode == 0 else "failed"
    except Exception as e:
        add_log(scan_id, f"[ERROR] {str(e)}")
        logger.error(f"Scan {scan_id} error: {e}")
        final_status = "failed"
    finally:
        # Save the in-memory live log to live_log.txt in the scan results directory
        try:
            from app.services.log_store import save_live_log_to_file
            from app.services.results import get_scan_root
            scan_root = None
            if target_type in ("domain", "wildcard"):
                scan_root = get_scan_root(target_value)
            if scan_root:
                save_live_log_to_file(scan_id, str(scan_root))
        except Exception as e:
            add_log(scan_id, f"[ERROR] Failed to save live log: {e}")
        scans = load_scans()
        for scan in scans:
            if scan["scan_id"] == scan_id:
                # if user stopped it, don't overwrite
                if scan.get("status") != "stopped":
                    scan["status"] = final_status
                scan["finished_at"] = datetime.utcnow().isoformat()
                scan["pid"] = None
                break
        save_scans(scans)
        logger.info(f"Scan {scan_id} finished with status: {final_status}")
