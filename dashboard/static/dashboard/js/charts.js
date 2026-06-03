document.addEventListener('DOMContentLoaded', function() {
  // Retrieve chart data from JSON script tag
  const scriptTag = document.getElementById('chart-data');
  let chartData = {};

  if (scriptTag) {
    try {
      chartData = JSON.parse(scriptTag.textContent);
    } catch (e) {
      console.error('Failed to parse chart data', e);
    }
  } else {
    console.warn('Chart data not found');
  }

  // Fallback data if everything is empty
  if (!chartData.months || chartData.months.length === 0) {
    chartData.months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'];
    chartData.submitted_counts = [5, 8, 12, 15, 20, 25];
    chartData.resolved_counts = [3, 5, 8, 10, 15, 18];
  }
  if (!chartData.dept_labels || chartData.dept_labels.length === 0) {
    chartData.dept_labels = ['Public Works', 'Sanitation', 'Health', 'Electrical'];
    chartData.dept_values = [6, 5, 4, 3];
  }

  // Bar Chart
  const barCtx = document.getElementById('barChart');
  if (barCtx) {
    new Chart(barCtx, {
      type: 'bar',
      data: {
        labels: chartData.months,
        datasets: [
          { label: 'Submitted', data: chartData.submitted_counts, backgroundColor: '#2f5aa8' },
          { label: 'Resolved', data: chartData.resolved_counts, backgroundColor: '#28a745' }
        ]
      },
      options: { responsive: true, maintainAspectRatio: true, plugins: { legend: { position: 'top' } } }
    });
  } else {
    console.error('Canvas with id "barChart" not found');
  }

  // Pie Chart (doughnut)
  const pieCtx = document.getElementById('pieChart');
  if (pieCtx) {
    new Chart(pieCtx, {
      type: 'doughnut',
      data: {
        labels: chartData.dept_labels,
        datasets: [{
          data: chartData.dept_values,
          backgroundColor: ['#2f5aa8', '#ffc107', '#28a745', '#17a2b8', '#dc3545']
        }]
      },
      options: { responsive: true, maintainAspectRatio: true, plugins: { legend: { position: 'bottom' } } }
    });
  } else {
    console.error('Canvas with id "pieChart" not found');
  }
});