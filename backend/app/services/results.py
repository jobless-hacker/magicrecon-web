from pathlib import Path

# 🔥 CORRECT RESULTS ROOT (based on your real structure)
RESULTS_ROOT = Path(__file__).resolve().parents[2] / "targets"

def find_scan_root(domain: str) -> Path:
    if not RESULTS_ROOT.exists():
        raise FileNotFoundError("Targets folder not found")

    # 1️⃣ Exact match
    exact = RESULTS_ROOT / domain
    if exact.exists():
        return exact

    # 2️⃣ Fallback: domain prefix (google.com_*)
    for p in RESULTS_ROOT.iterdir():
        if p.is_dir() and p.name.startswith(domain):
            return p

    raise FileNotFoundError("Scan results not found")


def get_scan_root(domain: str) -> Path:
    return find_scan_root(domain)
