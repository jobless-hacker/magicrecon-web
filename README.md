# MagicRecon Web — Automated Reconnaissance Platform

A full-stack web application that provides a browser-based dashboard for managing and running [MagicRecon](https://github.com/robotshell/magicRecon) security reconnaissance scans.

## Features

- **Multi-Mode Scanning** — Passive recon, active scanning, vulnerability assessment, full reconnaissance, and massive scan modes
- **Real-Time Dashboard** — Live log streaming, scan status tracking, and scan history
- **Process Management** — Start, stop, and rerun scans with PID tracking and orphan cleanup
- **Results Viewer** — Organized results by scan phase (subdomains, ports, headers, screenshots, tech fingerprinting)
- **Export** — CSV and JSON export of scan history
- **Tested on** — OWASP Juice Shop, Google Gruyere (authorized targets only)

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python, FastAPI |
| Frontend | Jinja2, HTML/CSS/JavaScript |
| Recon Engine | MagicRecon (Bash) |
| Storage | JSON file-based persistence |

## Architecture

```
magicrecon-web/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, routes, dashboard
│   │   ├── models/scan.py       # Pydantic scan model
│   │   ├── routes/              # API endpoints (scans, logs, results, rerun)
│   │   ├── services/            # Runner, log store, results parser
│   │   └── storage/             # JSON-based scan persistence
│   ├── magicRecon/              # MagicRecon bash tool (submodule)
│   └── requirements.txt
└── frontend/
    ├── templates/               # Jinja2 HTML templates
    └── static/                  # CSS, JS assets
```

## Installation

### Prerequisites
- Linux (Ubuntu 20.04+ recommended)
- Python 3.10+
- MagicRecon dependencies (nmap, subfinder, httpx, nuclei, whatweb, etc.)

### Setup

```bash
# Clone the repo
git clone https://github.com/jobless-hacker/magicrecon-web.git
cd magicrecon-web/backend

# Install MagicRecon dependencies
chmod +x magicRecon/install.sh
./magicRecon/install.sh

# Set up Python environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Access the dashboard at `http://localhost:8000`

## Usage

1. Open the dashboard at `http://localhost:8000`
2. Click "New Scan"
3. Enter a target domain (use authorized targets only!)
4. Select scan mode (passive, active, recon, vulnerabilities, all, massive)
5. Monitor live logs and view results when complete

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/scans/create` | Start a new scan |
| GET | `/scans/` | List all scans |
| POST | `/scans/stop/{scan_id}` | Stop a running scan |
| GET | `/scans/export?format=csv` | Export scan history |
| GET | `/logs/{scan_id}` | Get live scan logs |
| GET | `/results/{domain}` | Get scan results |

## Screenshots

*Dashboard showing active scans, history, and statistics*

## Disclaimer

This tool is for **authorized security testing only**. Always obtain written permission before scanning any target. Unauthorized scanning is illegal. Use responsibly on targets you own or have explicit authorization to test.

## License

GPL-3.0 (MagicRecon) | MIT (Web Interface)
