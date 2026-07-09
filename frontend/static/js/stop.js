document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.dash-action-stop').forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const row = btn.closest('tr');
            const scanId = row ? row.getAttribute('data-scan-id') : null;
            if (!scanId) {
                alert('Scan ID not found.');
                return;
            }
            if (!confirm('Are you sure you want to stop this scan?')) return;
            fetch(`/scans/stop/${scanId}`, {
                method: 'POST',
            })
            .then(res => res.json())
            .then(data => {
                if (data.message) {
                    alert('Scan stopped!');
                    window.location.reload();
                } else {
                    alert('Failed to stop scan: ' + (data.detail || 'Unknown error'));
                }
            })
            .catch(() => alert('Error contacting server.'));
        });
    });
});
