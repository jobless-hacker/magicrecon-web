import json
import threading
from pathlib import Path
from typing import List

STORE_PATH = Path(__file__).parent / "scans.json"
_lock = threading.Lock()


def load_scans() -> List[dict]:
    with _lock:
        if not STORE_PATH.exists():
            return []
        return json.loads(STORE_PATH.read_text())


def save_scans(scans: List[dict]):
    with _lock:
        STORE_PATH.write_text(json.dumps(scans, indent=2, default=str))


def add_scan(scan):
    with _lock:
        scans = []
        if STORE_PATH.exists():
            scans = json.loads(STORE_PATH.read_text())
        scans.append(scan.dict())
        STORE_PATH.write_text(json.dumps(scans, indent=2, default=str))


def get_all_scans():
    return load_scans()
