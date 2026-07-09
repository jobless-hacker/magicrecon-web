// results-explorer.js: phase-based results explorer
(function() {
    const explorerBody = document.getElementById('resultsExplorer');
    const viewer = document.getElementById('viewer');
    const viewerMeta = document.getElementById('viewerMeta');
    const domainInput = document.getElementById('domainInput');
    const domainDropdown = document.getElementById('domainDropdown');
    const loadBtn = document.getElementById('loadBtn');
    const exportBtn = document.getElementById('exportBtn');
    const treeSpinner = document.getElementById('treeSpinner');
    const treeMsg = document.getElementById('treeMsg');

    if (!explorerBody || !viewer || !domainInput || !domainDropdown || !loadBtn || !exportBtn) return;

    let selectedDomain = '';
    let selectedFile = '';

    const phaseOrder = [
        'Passive Recon',
        'Active Recon',
        'Vulnerabilities',
        'Live Scan'
    ];

    const phaseIcons = {
        'Passive Recon': 'P',
        'Active Recon': 'A',
        'Vulnerabilities': 'V',
        'Live Scan': 'L'
    };

    const groupIcons = {
        'Subdomains': 'SD',
        'Emails': 'EM',
        'Cloud Assets': 'CL',
        'Screenshots': 'SS',
        'Open Ports': 'PR',
        'Findings': 'FN',
        'Live Log': 'LG',
        'Other Results': 'OT'
    };

    const fileIcon = (path) => {
        const lower = path.toLowerCase();
        if (lower.endsWith('.png') || lower.endsWith('.jpg') || lower.endsWith('.jpeg')) return 'IMG';
        if (lower.endsWith('.log')) return 'LOG';
        if (lower.endsWith('.json')) return 'JSON';
        if (lower.endsWith('.txt')) return 'TXT';
        return 'FILE';
    };

    const getBaseName = (path) => {
        const parts = path.split(/[\\/]/);
        return parts[parts.length - 1];
    };

    const classifyPhase = (path) => {
        const lower = path.toLowerCase();
        if (lower.includes('live') || lower.includes('log')) return 'Live Scan';
        if (lower.includes('vuln') || lower.includes('vulnerab')) return 'Vulnerabilities';
        if (lower.includes('active') || lower.includes('port') || lower.includes('service')) return 'Active Recon';
        return 'Passive Recon';
    };

    const classifyGroup = (path) => {
        const lower = path.toLowerCase();
        if (lower.includes('subdomain')) return 'Subdomains';
        if (lower.includes('email')) return 'Emails';
        if (lower.includes('cloud')) return 'Cloud Assets';
        if (lower.includes('screen') || lower.endsWith('.png') || lower.endsWith('.jpg') || lower.endsWith('.jpeg')) return 'Screenshots';
        if (lower.includes('port')) return 'Open Ports';
        if (lower.includes('vuln') || lower.includes('finding')) return 'Findings';
        if (lower.includes('live') || lower.includes('log')) return 'Live Log';
        return 'Other Results';
    };

    const showTreeSpinner = (show) => {
        treeSpinner.style.display = show ? 'flex' : 'none';
        treeMsg.style.display = show ? 'none' : '';
    };

    const clearExplorer = () => {
        explorerBody.innerHTML = '';
    };

    const renderExplorer = (items) => {
        clearExplorer();

        const files = items.filter(item => item.type === 'file');
        if (!files.length) {
            explorerBody.innerHTML = '<p class="explorer-empty">No results found for this domain.</p>';
            return;
        }

        const structure = {};
        phaseOrder.forEach(phase => structure[phase] = {});

        files.forEach(item => {
            const phase = classifyPhase(item.path);
            const group = classifyGroup(item.path);
            if (!structure[phase][group]) structure[phase][group] = [];
            structure[phase][group].push(item.path);
        });

        phaseOrder.forEach((phase, idx) => {
            const phaseGroups = structure[phase];
            if (!Object.keys(phaseGroups).length) return;

            const phaseSection = document.createElement('div');
            phaseSection.className = 'phase-section';

            const phaseHeader = document.createElement('button');
            phaseHeader.type = 'button';
            phaseHeader.className = 'phase-header';
            phaseHeader.setAttribute('aria-expanded', idx === 0 ? 'true' : 'false');
            phaseHeader.innerHTML = `
                <span class="phase-icon">${phaseIcons[phase] || 'PH'}</span>
                <span class="phase-title">${phase}</span>
                <span class="phase-count">${Object.values(phaseGroups).reduce((acc, arr) => acc + arr.length, 0)} files</span>
                <span class="phase-toggle">v</span>
            `;

            const phaseBody = document.createElement('div');
            phaseBody.className = 'phase-body';
            if (idx !== 0) phaseBody.style.display = 'none';

            Object.keys(phaseGroups).forEach(group => {
                const groupWrap = document.createElement('div');
                groupWrap.className = 'group-section';

                const groupHeader = document.createElement('button');
                groupHeader.type = 'button';
                groupHeader.className = 'group-header';
                groupHeader.setAttribute('aria-expanded', 'true');
                groupHeader.innerHTML = `
                    <span class="group-icon">${groupIcons[group] || 'GR'}</span>
                    <span class="group-title">${group}</span>
                    <span class="group-count">${phaseGroups[group].length}</span>
                `;

                const groupBody = document.createElement('div');
                groupBody.className = 'group-body';

                phaseGroups[group].forEach(path => {
                    const fileRow = document.createElement('button');
                    fileRow.type = 'button';
                    fileRow.className = 'file-row';
                    fileRow.dataset.path = path;
                    fileRow.innerHTML = `
                        <span class="file-icon">${fileIcon(path)}</span>
                        <span class="file-name">${getBaseName(path)}</span>
                        <span class="file-meta" data-meta>Not loaded</span>
                    `;
                    fileRow.addEventListener('click', () => selectFile(path, fileRow));
                    groupBody.appendChild(fileRow);
                });

                groupHeader.addEventListener('click', () => {
                    const expanded = groupHeader.getAttribute('aria-expanded') === 'true';
                    groupHeader.setAttribute('aria-expanded', String(!expanded));
                    groupBody.style.display = expanded ? 'none' : 'flex';
                });

                groupWrap.appendChild(groupHeader);
                groupWrap.appendChild(groupBody);
                phaseBody.appendChild(groupWrap);
            });

            phaseHeader.addEventListener('click', () => {
                const expanded = phaseHeader.getAttribute('aria-expanded') === 'true';
                phaseHeader.setAttribute('aria-expanded', String(!expanded));
                phaseBody.style.display = expanded ? 'none' : 'block';
            });

            phaseSection.appendChild(phaseHeader);
            phaseSection.appendChild(phaseBody);
            explorerBody.appendChild(phaseSection);
        });
    };

    const setActiveFile = (fileRow) => {
        explorerBody.querySelectorAll('.file-row').forEach(row => row.classList.remove('active'));
        fileRow.classList.add('active');
    };

    const updateFileMeta = (fileRow, content, extension) => {
        const meta = fileRow.querySelector('[data-meta]');
        if (!meta) return;
        if (extension === 'image') {
            meta.textContent = 'Image asset';
            return;
        }
        const lines = content.split(/\r?\n/).filter(line => line.trim() !== '').length;
        meta.textContent = lines ? `${lines} records` : 'Empty file';
    };

    const loadFile = (domain, path, fileRow) => {
        const lower = path.toLowerCase();
        const isImage = lower.endsWith('.png') || lower.endsWith('.jpg') || lower.endsWith('.jpeg');
        viewer.textContent = 'Loading...';
        viewerMeta.textContent = getBaseName(path);

        if (isImage) {
            viewer.textContent = 'Preview not available for images.';
            updateFileMeta(fileRow, '', 'image');
            return;
        }

        fetch(`/results/file/${domain}?path=${encodeURIComponent(path)}`)
            .then(res => res.json())
            .then(data => {
                viewer.textContent = data.content || 'No content';
                updateFileMeta(fileRow, data.content || '', 'text');
            })
            .catch(err => {
                viewer.textContent = `Error loading file: ${err.message}`;
            });
    };

    const selectFile = (path, fileRow) => {
        selectedFile = path;
        setActiveFile(fileRow);
        loadFile(selectedDomain, path, fileRow);
    };

    const loadResults = (domain) => {
        selectedDomain = domain;
        selectedFile = '';
        showTreeSpinner(true);
        clearExplorer();

        fetch(`/results/tree/${domain}`)
            .then(res => {
                if (!res.ok) throw new Error('Domain not found');
                return res.json();
            })
            .then(items => {
                showTreeSpinner(false);
                renderExplorer(items);
            })
            .catch(err => {
                showTreeSpinner(false);
                explorerBody.innerHTML = `<p class="explorer-empty error">${err.message}</p>`;
            });
    };

    const populateDomains = async () => {
        try {
            const res = await fetch('/scans');
            const scans = await res.json();
            const domains = [...new Set(scans.map(s => s.target_value))];
            domainDropdown.innerHTML = '<option value="">Select domain...</option>' + domains.map(d => `<option value="${d}">${d}</option>`).join('');

            const params = new URLSearchParams(window.location.search);
            const urlDomain = params.get('domain');
            const scanId = params.get('scan_id');

            if (scanId) {
                const scan = scans.find(s => s.scan_id === scanId);
                if (scan) {
                    domainDropdown.value = scan.target_value;
                    domainInput.value = scan.target_value;
                    loadResults(scan.target_value);
                }
            } else if (urlDomain) {
                domainDropdown.value = urlDomain;
                domainInput.value = urlDomain;
                loadResults(urlDomain);
            }
        } catch (e) {
            domainDropdown.innerHTML = '<option value="">Failed to load domains</option>';
        }
    };

    domainDropdown.addEventListener('change', (e) => {
        if (e.target.value) {
            domainInput.value = e.target.value;
            loadResults(e.target.value);
        }
    });

    loadBtn.addEventListener('click', () => {
        if (domainInput.value.trim()) {
            loadResults(domainInput.value.trim());
        }
    });

    exportBtn.addEventListener('click', () => {
        if (!selectedDomain) {
            alert('Please select a domain first');
            return;
        }
        const url = `/results/export/${encodeURIComponent(selectedDomain)}`;
        const link = document.createElement('a');
        link.href = url;
        link.download = `${selectedDomain}_results.zip`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    });

    populateDomains();
})();
