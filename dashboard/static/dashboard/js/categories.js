// Categories modal handling – pure JS, no Bootstrap
document.addEventListener('DOMContentLoaded', function() {
    const openBtn = document.getElementById('openCategoryModalBtn');
    const modal = document.getElementById('addCategoryModal');
    const closeBtn = modal?.querySelector('.modal-close');
    const cancelBtn = document.getElementById('cancelModalBtn');

    function showModal() {
        if (modal) modal.style.display = 'flex';
    }
    function hideModal() {
        if (modal) modal.style.display = 'none';
        const form = document.getElementById('addCategoryForm');
        if (form) form.reset();
    }

    if (openBtn) openBtn.addEventListener('click', showModal);
    if (closeBtn) closeBtn.addEventListener('click', hideModal);
    if (cancelBtn) cancelBtn.addEventListener('click', hideModal);

    // Close when clicking outside the modal content
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) hideModal();
        });
    }
});