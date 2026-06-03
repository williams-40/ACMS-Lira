// Pure vanilla JS modal – no Bootstrap
document.addEventListener('DOMContentLoaded', function() {
    const openBtn = document.getElementById('openModalBtn');
    const modal = document.getElementById('addDeptModal');
    const closeBtn = modal?.querySelector('.modal-close');
    const cancelBtn = document.getElementById('cancelModalBtn');

    function showModal() {
        if (modal) modal.style.display = 'flex';
    }
    function hideModal() {
        if (modal) modal.style.display = 'none';
    }

    if (openBtn) openBtn.addEventListener('click', showModal);
    if (closeBtn) closeBtn.addEventListener('click', hideModal);
    if (cancelBtn) cancelBtn.addEventListener('click', hideModal);

    // Close modal when clicking outside the content
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) hideModal();
        });
    }

    // Optional: reset form when modal is closed
    const form = document.getElementById('addDeptForm');
    if (form) {
        function resetForm() {
            form.reset();
        }
        modal.addEventListener('hide', resetForm);
    }
});