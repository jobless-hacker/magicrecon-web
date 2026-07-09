// live-scan.js: UI and connection handling for Live Scan Monitor
(function() {
    const terminal = document.getElementById("terminal");
    const terminalEmpty = document.getElementById("terminalEmpty");
    const scanIdInput = document.getElementById("scanIdInput");
    const scanDropdown = document.getElementById("scanDropdown");
    const connectBtn = document.getElementById("connectBtn");
    const stopBtn = document.getElementById("stopBtn");
    const clearBtn = document.getElementById("clearBtn");
    const statusEl = document.getElementById("scanStatus");
    const statusDot = statusEl ? statusEl.querySelector('.status-dot') : null;
    const statusText = statusEl ? statusEl.querySelector('.status-text') : null;
    const scanMeta = document.getElementById("scanMeta");
    const spinner = document.getElementById("spinner");
    const autoScrollToggle = document.getElementById("autoScrollToggle");

    if (!terminal || !scanIdInput || !scanDropdown || !connectBtn) return;

    let ws = null;
    let scanMetaMap = {};
    let autoScroll = true;

    const setStatus = (state, text) => {
        if (statusDot) statusDot.dataset.state = state;
        if (statusText) statusText.textContent = text;
    };

    const setTerminalVisible = (show) => {
        terminal.style.display = show ? 'block' : 'none';
        terminalEmpty.style.display = show ? 'none' : 'flex';
    };

    const showSpinner = (show) => {
        spinner.style.display = show ? 'flex' : 'none';
    };

    const populateRunningScans = async () => {
        try {
            const res = await fetch('/scans');
            const scans = await res.json();
            const running = scans.filter(s => s.status === 'running');
            scanDropdown.innerHTML = '<option value="">Select running scan...</option>' + running.map(s => `<option value="${s.scan_id}">${s.scan_id} (${s.target_value}, ${s.mode})</option>`).join('');
            scanMetaMap = {};
            running.forEach(s => scanMetaMap[s.scan_id] = s);
        } catch (e) {
            scanDropdown.innerHTML = '<option value="">Failed to load scans</option>';
        }
    };

    const showScanMeta = (scanId) => {
        const meta = scanMetaMap[scanId];
        if (meta) {
            scanMeta.style.display = '';
            scanMeta.innerHTML = `<b>Target:</b> ${meta.target_value} &nbsp; <b>Mode:</b> ${meta.mode} &nbsp; <b>Status:</b> ${meta.status}`;
        } else {
            scanMeta.style.display = 'none';
            scanMeta.innerHTML = '';
        }
    };

    const connectToScan = (scanId) => {
        if (ws) {
            ws.close();
        }

        terminal.textContent = `Connecting to scan ${scanId}...\n`;
        setTerminalVisible(true);
        setStatus('connecting', 'Connecting...');
        connectBtn.disabled = true;
        stopBtn.style.display = "inline-flex";
        showSpinner(true);
        showScanMeta(scanId);

        ws = new WebSocket(`ws://${location.host}/ws/logs/${scanId}`);

        ws.onopen = () => {
            setStatus('connected', `Connected to ${scanId}`);
            terminal.textContent = "Connected. Waiting for output...\n";
            showSpinner(false);
            connectBtn.textContent = 'Disconnect';
            connectBtn.disabled = false;
        };

        ws.onmessage = (event) => {
            terminal.textContent += event.data + "\n";
            if (autoScroll) {
                terminal.scrollTop = terminal.scrollHeight;
            }
        };

        ws.onerror = () => {
            setStatus('error', 'Connection error');
            terminal.textContent += "\n[ERROR] Failed to connect to scan\n";
            showSpinner(false);
            connectBtn.disabled = false;
            connectBtn.textContent = 'Connect';
        };

        ws.onclose = () => {
            setStatus('disconnected', 'Disconnected');
            connectBtn.textContent = 'Connect';
            connectBtn.disabled = false;
            stopBtn.style.display = "none";
            showSpinner(false);
        };
    };

    const disconnect = () => {
        if (ws) {
            ws.close();
            ws = null;
        }
        setStatus('disconnected', 'Not connected');
        setTerminalVisible(false);
        connectBtn.textContent = 'Connect';
    };

    scanDropdown.addEventListener('change', e => {
        if (e.target.value) {
            scanIdInput.value = e.target.value;
            showScanMeta(e.target.value);
        }
    });

    scanIdInput.addEventListener('input', e => {
        showScanMeta(e.target.value);
    });

    connectBtn.addEventListener("click", () => {
        if (connectBtn.textContent === 'Disconnect') {
            disconnect();
            return;
        }
        const scanId = scanIdInput.value.trim();
        if (scanId) {
            connectToScan(scanId);
        } else {
            alert("Please enter a Scan ID");
        }
    });

    stopBtn.addEventListener("click", async () => {
        const scanId = scanIdInput.value;
        const res = await fetch(`/scans/stop/${scanId}`, { method: "POST" });
        if (res.ok) {
            terminal.textContent += "\n[INFO] Scan stopped by user\n";
            if (ws) ws.close();
        } else {
            alert("Failed to stop scan");
        }
    });

    clearBtn.addEventListener('click', () => {
        terminal.textContent = '';
        setTerminalVisible(false);
    });

    autoScrollToggle.addEventListener('change', () => {
        autoScroll = autoScrollToggle.checked;
    });

    const scanIdFromUrl = new URLSearchParams(window.location.search).get("scan_id");
    if (scanIdFromUrl) {
        scanIdInput.value = scanIdFromUrl;
        connectToScan(scanIdFromUrl);
    }

    populateRunningScans();
    setTerminalVisible(false);
    setStatus('disconnected', 'Not connected');
})();
