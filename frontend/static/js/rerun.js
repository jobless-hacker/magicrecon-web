document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.dash-action-rerun').forEach(function(btn) {
        btn.addEventListener('click', function(e) {
            e.preventDefault();
            const row = btn.closest('tr');
            const scanId = row ? row.getAttribute('data-scan-id') : null;
            if (!scanId) {
                alert('Scan ID not found.');
                return;
            }
            fetch(`/api/rerun/${scanId}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                }
            })
            .then(res => res.json())
            .then(data => {
                if (data.success) {
                    window.location.href = '/live?scan_id=' + encodeURIComponent(scanId);
                } else {
                    alert('Failed to rerun scan: ' + (data.error || 'Unknown error'));
                }
            })
            .catch(() => alert('Error contacting server.'));
        });
    });
});
