// dashboard-interactive.js: Enhance dashboard table with sorting and filtering

document.addEventListener('DOMContentLoaded', function() {
    // Table sorting
    const table = document.querySelector('.dash-table');
    if (table) {
        table.querySelectorAll('th').forEach((header, idx) => {
            header.style.cursor = 'pointer';
            header.addEventListener('click', () => {
                sortTableByColumn(table, idx);
            });
        });
    }

    // Simple filter for domain
    const filterInput = document.createElement('input');
    filterInput.type = 'text';
    filterInput.placeholder = 'Filter by domain...';
    filterInput.style.margin = '0 0 12px 0';
    const tableWrap = document.querySelector('.dash-table-wrap');
    if (tableWrap) tableWrap.prepend(filterInput);
    filterInput.addEventListener('input', function() {
        const val = filterInput.value.toLowerCase();
        document.querySelectorAll('.dash-table tbody tr').forEach(row => {
            const domain = row.children[1]?.textContent.toLowerCase() || '';
            row.style.display = domain.includes(val) ? '' : 'none';
        });
    });
});

function sortTableByColumn(table, column) {
    const tbody = table.tBodies[0];
    const rows = Array.from(tbody.querySelectorAll('tr'));
    const asc = !table._sortDir || table._sortCol !== column ? true : !table._sortDir;
    rows.sort((a, b) => {
        const aText = a.children[column].textContent.trim();
        const bText = b.children[column].textContent.trim();
        return asc ? aText.localeCompare(bText) : bText.localeCompare(aText);
    });
    rows.forEach(row => tbody.appendChild(row));
    table._sortCol = column;
    table._sortDir = asc;
}
