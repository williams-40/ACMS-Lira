// my_complaints.js - Filter and search functionality for My Complaints page

(function() {
  const searchInput = document.getElementById('searchInput');
  const filterButtons = document.querySelectorAll('#statusFilters button');
  const complaintCards = document.querySelectorAll('#complaintsList .card');

  function filterComplaints() {
    const activeFilter = document.querySelector('#statusFilters button.active');
    let selectedStatus = activeFilter ? activeFilter.getAttribute('data-status') : 'all';
    const searchTerm = searchInput.value.toLowerCase().trim();

    complaintCards.forEach(card => {
      let statusMatch = false;
      const cardStatus = card.getAttribute('data-status');

      if (selectedStatus === 'all') {
        statusMatch = true;
      } else if (selectedStatus === 'submitted') {
        // "Submitted" tab shows complaints with status = 'pending'
        statusMatch = (cardStatus === 'pending');
      } else {
        statusMatch = (cardStatus === selectedStatus);
      }

      // Search match: reference, title, location
      let searchMatch = true;
      if (searchTerm !== '') {
        const ref = card.getAttribute('data-ref') || '';
        const title = card.getAttribute('data-title') || '';
        const loc = card.getAttribute('data-location') || '';
        searchMatch = ref.includes(searchTerm) || title.includes(searchTerm) || loc.includes(searchTerm);
      }

      card.style.display = (statusMatch && searchMatch) ? '' : 'none';
    });
  }

  // Add event listeners to filter buttons
  filterButtons.forEach(btn => {
    btn.addEventListener('click', function() {
      filterButtons.forEach(b => b.classList.remove('active'));
      this.classList.add('active');
      filterComplaints();
    });
  });

  // Add event listener to search input
  if (searchInput) {
    searchInput.addEventListener('input', filterComplaints);
  }

  // Initial filter (ensures active tab "All" works)
  filterComplaints();
})();