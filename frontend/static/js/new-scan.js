// new-scan.js: conditional UI for New Scan
(function() {
    const targetTypeInputs = document.querySelectorAll('input[name="target_type"]');
    const targetInputGroup = document.querySelector('[data-target-input]');
    const listUploadGroup = document.querySelector('[data-list-upload]');
    const wildcardHelp = document.querySelector('[data-wildcard-help]');
    const targetInput = document.getElementById('target');
    const fileInput = document.getElementById('domain_file');
    const fileLabel = document.getElementById('fileLabel');
    const startBtn = document.getElementById('startScanBtn');
    const advancedToggle = document.getElementById('advancedToggle');
    const advancedPanel = document.getElementById('advancedPanel');
    const modeCards = document.querySelectorAll('.mode-card');
    const segments = document.querySelectorAll('.segment');

    if (!targetInputGroup || !listUploadGroup || !targetInput || !fileInput || !startBtn) return;

    const setActiveStyles = (collection, inputName) => {
        collection.forEach(item => {
            const radio = item.querySelector(`input[name="${inputName}"]`);
            if (!radio) return;
            item.classList.toggle('active', radio.checked);
        });
    };

    const updateTargetFields = () => {
        const selected = document.querySelector('input[name="target_type"]:checked');
        const value = selected ? selected.value : 'domain';

        if (value === 'list') {
            targetInputGroup.style.display = 'none';
            listUploadGroup.style.display = 'flex';
            wildcardHelp.style.display = 'none';
            targetInput.required = false;
            fileInput.required = true;
        } else {
            targetInputGroup.style.display = 'flex';
            listUploadGroup.style.display = 'none';
            targetInput.required = true;
            fileInput.required = false;
            wildcardHelp.style.display = value === 'wildcard' ? 'block' : 'none';
            targetInput.placeholder = value === 'wildcard' ? '*.example.com' : 'example.com';
        }

        setActiveStyles(segments, 'target_type');
        validateForm();
    };

    const validateForm = () => {
        let valid = true;
        const selectedTarget = document.querySelector('input[name="target_type"]:checked');
        if (selectedTarget && selectedTarget.value === 'list') {
            valid = fileInput.files.length > 0;
        } else {
            valid = targetInput.value.trim().length > 0;
        }
        startBtn.disabled = !valid;
    };

    const updateFileLabel = () => {
        fileLabel.textContent = fileInput.files.length ? fileInput.files[0].name : 'No file selected.';
        validateForm();
    };

    const toggleAdvanced = () => {
        const expanded = advancedToggle.getAttribute('aria-expanded') === 'true';
        advancedToggle.setAttribute('aria-expanded', String(!expanded));
        if (!expanded) {
            advancedPanel.hidden = false;
        } else {
            advancedPanel.hidden = true;
        }
    };

    targetTypeInputs.forEach(input => input.addEventListener('change', updateTargetFields));
    targetInput.addEventListener('input', validateForm);
    fileInput.addEventListener('change', updateFileLabel);
    modeCards.forEach(card => {
        const radio = card.querySelector('input[type="radio"]');
        if (!radio) return;
        card.addEventListener('click', () => {
            radio.checked = true;
            setActiveStyles(modeCards, 'mode');
        });
    });

    if (advancedToggle && advancedPanel) {
        advancedToggle.addEventListener('click', toggleAdvanced);
    }

    updateTargetFields();
    setActiveStyles(modeCards, 'mode');
})();
