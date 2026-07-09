// results-tree-enhanced.js: Enhance file tree with collapsible folders and search

document.addEventListener('DOMContentLoaded', function() {
    // Add search input above tree
    const treeDiv = document.getElementById('tree');
    if (!treeDiv) return;
    const searchInput = document.createElement('input');
    searchInput.type = 'text';
    searchInput.placeholder = 'Filter files...';
    searchInput.style = 'width:100%;margin-bottom:10px;padding:6px 10px;border-radius:4px;border:1px solid #ddd;font-size:14px;';
    treeDiv.prepend(searchInput);

    searchInput.addEventListener('input', function() {
        const val = searchInput.value.toLowerCase();
        treeDiv.querySelectorAll('.tree-item').forEach(item => {
            const text = item.textContent.toLowerCase();
            item.style.display = text.includes(val) ? '' : 'none';
        });
    });
});

// Collapsible folders logic (to be used in results.html tree rendering)
function renderTree(items, parentDiv, domain, onFileClick) {
    items.forEach(item => {
        const el = document.createElement('div');
        el.innerHTML = fileIcon(item.path, item.type) + item.path;
        el.className = 'tree-item ' + (item.type || 'file');
        el.title = item.path;
        if (item.type === 'dir') {
            el.style.fontWeight = 'bold';
            el.style.cursor = 'pointer';
            el.addEventListener('click', function(e) {
                e.stopPropagation();
                el.classList.toggle('collapsed');
                const children = el.nextSibling;
                if (children && children.classList.contains('tree-children')) {
                    children.style.display = children.style.display === 'none' ? '' : 'none';
                }
            });
            parentDiv.appendChild(el);
            const childrenDiv = document.createElement('div');
            childrenDiv.className = 'tree-children';
            childrenDiv.style.marginLeft = '18px';
            if (item.children && item.children.length) {
                renderTree(item.children, childrenDiv, domain, onFileClick);
            }
            parentDiv.appendChild(childrenDiv);
        } else {
            el.onclick = () => onFileClick(item.path, el);
            parentDiv.appendChild(el);
        }
    });
}
