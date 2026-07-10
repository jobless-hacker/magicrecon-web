# MagicRecon Web — Automated Reconnaissance Platform

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=flat&logo=fastapi&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat)
![Platform](https://img.shields.io/badge/Platform-Linux-FCC624?style=flat&logo=linux&logoColor=black)
![GitHub last commit](https://img.shields.io/github/last-commit/jobless-hacker/magicrecon-web?style=flat)
![GitHub repo size](https://img.shields.io/github/repo-size/jobless-hacker/magicrecon-web?style=flat)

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

### System Architecture Diagram

<p align="center">
  <img src="https://mermaid.ink/img/pako:eNqNVE1v2zAM_SuETi6QOv1IYh-GFk2xHoYOyLpLfWBk2hYqi4Ykp80W_PdRsuPEabEcbPK9R_KRUvaMSJUhC5kq9TfNUSuYLKQxYNn5PY8-3HKjgbF7ZuDS-AJ77z-Bwr_cMA3SYJ0iiMjNmCZ0y_RLqSbwaNJfRqNfcDnqQZhqBX_CJBgXe-D6sCYj7jQ8YHnHFfzzHMswpBpWDANzKPRpUmAhj_cCHhGFk5UTtPBclb5OJOPc9IKXaJmeIMOHRxgMY2SqJBxPDIr0GlZaKh4jYWqM8U1aJTHj1iZNIwmFvVLFoWvWAnBLxQ9Bh8Wug5YwI-YI8PjUlH_-GWyeF4jxpKp2Mfh0KfS7rCrFJZHl0y6h7diyhW2SVcAXPWLHIeI0kTOHQKcIyPMX9xKVi3hSvJCm4c8ryXG_BSKXKO4dOhIFcpkGGLv1pjI8VaI-sUC-MNdcYemv4DnIJZMsWPPtXjLKSH0kZ-t9IVe8xDqDiTXZVPUc3QgXW_VhWzBH3M3TXkOD7Dd7yH6KCUuPJzGx8f7uo5_QR-g7-eKrGHR-jRFe-t81yvO51MdUJ5ygIa4q5jcCHpEFuswH_Ea44x5tMH-bvCbB3Z6bHBhauv-m4E_5QxbGXQfauJuW70ztJ_yrV3EW0YzxuCZBbHhFT5QQXP0kQWdjVrIlFfNSUhGaocNKfLguISVOkGWTCiilgKPBBRXSTi-1VmmjL_DxOLieXWXB5fiKz2aziXcV-NNgFkyD-MK7YuE4mEfhPIymkT_3JsFkMo_iy8nlNLi6CIMgCuIJe2fhOAqn4SyKZpN4No3CYD6L_cksDIPZhL0DrctqUQ" alt="Architecture Diagram" width="800"/>
</p>

> 💡 *The diagram below is also rendered natively by GitHub using Mermaid:*

```mermaid
graph TB
    subgraph Client["🖥️ Browser"]
        UI[Web Dashboard]
        WS[WebSocket Client]
    end

    subgraph Frontend["Frontend Layer"]
        Templates[Jinja2 Templates]
        Static[Static Assets<br/>CSS / JS]
    end

    subgraph Backend["Backend Layer (FastAPI)"]
        Auth[Auth Middleware<br/>HTTP Basic Auth]
        Router[API Router]
        
        subgraph Routes["Routes"]
            ScansAPI["/scans/*"]
            LogsAPI["/ws/logs/*"]
            ResultsAPI["/results/*"]
            ProcessAPI["/process/*"]
            RerunAPI["/api/rerun/*"]
        end

        subgraph Services["Services"]
            Runner[Scan Runner<br/>subprocess.Popen]
            LogStore[Log Store<br/>Memory + Disk]
            ProcessTracker[Process Tracker<br/>psutil metrics]
            ResultsParser[Results Parser]
        end

        subgraph Storage["Storage"]
            ScanStore[(scans.json<br/>File Lock)]
            LogFiles[(logs/*.log)]
        end
    end

    subgraph ReconEngine["Recon Engine"]
        MagicRecon[magicrecon.sh<br/>Bash Script]
        
        subgraph Tools["Security Tools"]
            Subfinder[Subfinder]
            Nmap[Nmap]
            Httpx[Httpx]
            Nuclei[Nuclei]
            WhatWeb[WhatWeb]
            Wafw00f[Wafw00f]
        end
    end

    subgraph Targets["Target Results"]
        ScanResults[(Scan Output<br/>per domain/phase)]
    end

    %% Client connections
    UI -->|HTTP| Auth
    WS -->|WebSocket| LogsAPI
    
    %% Frontend serving
    Auth --> Router
    Router --> Templates
    Router --> Static
    
    %% API routing
    Router --> ScansAPI
    Router --> ResultsAPI
    Router --> ProcessAPI
    Router --> RerunAPI

    %% Service connections
    ScansAPI -->|Start/Stop| Runner
    ScansAPI -->|CRUD| ScanStore
    LogsAPI -->|Stream| LogStore
    ResultsAPI -->|Read| ResultsParser
    ProcessAPI -->|Metrics| ProcessTracker
    RerunAPI -->|Restart| Runner

    %% Runner execution
    Runner -->|spawn| MagicRecon
    Runner -->|write| LogStore
    Runner -->|update| ScanStore
    LogStore -->|persist| LogFiles

    %% MagicRecon tools
    MagicRecon --> Subfinder
    MagicRecon --> Nmap
    MagicRecon --> Httpx
    MagicRecon --> Nuclei
    MagicRecon --> WhatWeb
    MagicRecon --> Wafw00f

    %% Output
    MagicRecon -->|save| ScanResults
    ResultsParser -->|read| ScanResults
    ProcessTracker -->|monitor PID| Runner

    %% Styling
    classDef client fill:#e1f5fe,stroke:#0288d1
    classDef frontend fill:#f3e5f5,stroke:#7b1fa2
    classDef backend fill:#e8f5e9,stroke:#388e3c
    classDef recon fill:#fff3e0,stroke:#f57c00
    classDef storage fill:#fce4ec,stroke:#c62828

    class UI,WS client
    class Templates,Static frontend
    class Auth,Router,ScansAPI,LogsAPI,ResultsAPI,ProcessAPI,RerunAPI,Runner,LogStore,ProcessTracker,ResultsParser backend
    class MagicRecon,Subfinder,Nmap,Httpx,Nuclei,WhatWeb,Wafw00f recon
    class ScanStore,LogFiles,ScanResults storage
```

### Data Flow

```mermaid
sequenceDiagram
    participant User as 🖥️ User
    participant API as FastAPI
    participant Runner as Scan Runner
    participant MR as MagicRecon.sh
    participant FS as File System

    User->>API: POST /scans/create (domain, mode)
    API->>API: Validate input (regex)
    API->>FS: Save scan to scans.json
    API->>Runner: Start background thread
    API-->>User: 200 {scan_id}

    Runner->>MR: subprocess.Popen(bash magicrecon.sh -d domain)
    Runner->>FS: Save PID to scans.json

    loop Live Scanning
        MR->>MR: Run recon tools (nmap, subfinder...)
        MR-->>Runner: stdout line
        Runner->>FS: Append to logs/{scan_id}.log
        User->>API: WebSocket /ws/logs/{scan_id}
        API-->>User: Stream log lines
    end

    MR-->>Runner: Process exits (code 0/1)
    Runner->>FS: Update status → completed/failed
    Runner->>FS: Save live_log.txt to results dir

    User->>API: GET /results/tree/{domain}
    API->>FS: Read scan results directory
    API-->>User: File tree JSON

    User->>API: GET /results/file/{domain}?path=...
    API->>API: Path traversal check
    API->>FS: Read file content
    API-->>User: File content
```

### Directory Structure

```
magicrecon-web/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app, lifespan, dashboard routes
│   │   ├── auth.py              # HTTP Basic authentication
│   │   ├── logger.py            # Logging framework
│   │   ├── models/scan.py       # Pydantic scan model
│   │   ├── routes/              # API endpoints (scans, logs, results, rerun, process)
│   │   ├── services/            # Runner, log store, process tracker, results parser
│   │   └── storage/             # JSON-based scan persistence with file locking
│   ├── tests/                   # Unit tests
│   ├── logs/                    # Persisted scan logs
│   ├── magicRecon/              # MagicRecon bash recon tool
│   ├── requirements.txt
│   ├── .env.example             # Environment config template
│   └── DEPLOYMENT.md            # Production deployment guide
└── frontend/
    ├── templates/               # Jinja2 HTML templates (dashboard, scan, results)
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
