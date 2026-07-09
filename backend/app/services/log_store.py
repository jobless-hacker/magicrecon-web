from collections import defaultdict
from typing import List
from pathlib import Path

LOGS = defaultdict(list)
LOG_DIR = Path(__file__).resolve().parents[2] / "logs"
LOG_DIR.mkdir(exist_ok=True)


def add_log(scan_id: str, line: str):
    LOGS[scan_id].append(line)
    # Also persist to disk
    log_file = LOG_DIR / f"{scan_id}.log"
    with open(log_file, "a") as f:
        f.write(line + "\n")


def get_logs(scan_id: str) -> List[str]:
    # Try memory first, fall back to disk
    if scan_id in LOGS and LOGS[scan_id]:
        return LOGS[scan_id]
    log_file = LOG_DIR / f"{scan_id}.log"
    if log_file.exists():
        return log_file.read_text().splitlines()
    return []


def save_live_log_to_file(scan_id: str, scan_root: str):
    """Save the in-memory logs to live_log.txt in the scan root directory."""
    logs = get_logs(scan_id)
    if logs:
        log_file = Path(scan_root) / "live_log.txt"
        log_file.parent.mkdir(parents=True, exist_ok=True)
        with open(log_file, "w") as f:
            f.write("\n".join(logs))
