// Auto-submit filters when select dropdowns change
(function() {
    const filterForm = document.getElementById('filterForm');
    if (!filterForm) return;

    const statusSelect = document.getElementById('statusSelect');
    const deptSelect = document.getElementById('deptSelect');
    const catSelect = document.getElementById('catSelect');
    const searchInput = document.getElementById('searchInput');

    // Submit on select change
    if (statusSelect) statusSelect.addEventListener('change', () => filterForm.submit());
    if (deptSelect) deptSelect.addEventListener('change', () => filterForm.submit());
    if (catSelect) catSelect.addEventListener('change', () => filterForm.submit());

    // Debounced search input (500ms)
    let debounceTimer;
    if (searchInput) {
        searchInput.addEventListener('input', function() {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => filterForm.submit(), 500);
        });
    }
})();