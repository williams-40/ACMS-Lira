document.addEventListener('DOMContentLoaded', function() {
    const scriptTag = document.getElementById('chart-data');
    if (!scriptTag) return;
    const chartData = JSON.parse(scriptTag.textContent);

    // Complaints by department (horizontal bar)
    const deptCtx = document.getElementById('deptChart').getContext('2d');
    new Chart(deptCtx, {
        type: 'bar',
        data: {
            labels: chartData.deptLabels,
            datasets: [{
                label: 'Number of complaints',
                data: chartData.deptData,
                backgroundColor: '#0d6efd',
                borderRadius: 6
            }]
        },
        options: { indexAxis: 'y', responsive: true, maintainAspectRatio: true }
    });

    // Status overview (pie)
    const statusCtx = document.getElementById('statusChart').getContext('2d');
    new Chart(statusCtx, {
        type: 'pie',
        data: {
            labels: chartData.statusLabels,
            datasets: [{
                data: chartData.statusData,
                backgroundColor: ['#0d6efd', '#f59e0b', '#8b5cf6', '#10b981', '#ef4444']
            }]
        },
        options: { responsive: true, maintainAspectRatio: true }
    });

    // Monthly trends (line)
    const trendCtx = document.getElementById('trendChart').getContext('2d');
    new Chart(trendCtx, {
        type: 'line',
        data: {
            labels: chartData.months,
            datasets: [
                { label: 'Submitted', data: chartData.submittedCounts, borderColor: '#0d6efd', tension: 0.2, fill: false },
                { label: 'Resolved', data: chartData.resolvedCounts, borderColor: '#10b981', tension: 0.2, fill: false }
            ]
        },
        options: { responsive: true }
    });

    // MTTR by department (bar)
    const mttrCtx = document.getElementById('mttrChart').getContext('2d');
    new Chart(mttrCtx, {
        type: 'bar',
        data: {
            labels: chartData.mttrData.map(d => d.name),
            datasets: [{
                label: 'MTTR (days)',
                data: chartData.mttrData.map(d => d.mttr),
                backgroundColor: '#f59e0b',
                borderRadius: 6
            }]
        },
        options: { responsive: true }
    });
});