// Chart.js Global Defaults for Dark Theme
Chart.defaults.color = '#94a3b8';
Chart.defaults.font.family = 'Inter';
Chart.defaults.scale.grid.color = 'rgba(255,255,255,0.05)';
Chart.defaults.plugins.tooltip.backgroundColor = 'rgba(14, 20, 31, 0.9)';
Chart.defaults.plugins.tooltip.titleColor = '#fff';

const neonColors = ['#00d4ff', '#b05cff', '#00fa9a', '#ff7b00', '#f43f5e'];

let chartsInstance = {};

// Dashboard Charts
async function loadSalesTrends() {
    try {
        // Fetch data
        const res = await fetch('/api/analytics/sales?days=14');
        const data = await res.json();
        
        const labels = data.trends.map(t => {
            const d = new Date(t._id);
            return `${d.getMonth()+1}/${d.getDate()}`;
        });
        const values = data.trends.map(t => t.daily_revenue);

        // Sales Line Chart
        const ctxSales = document.getElementById('salesTrendChart');
        if(ctxSales) {
            new Chart(ctxSales, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Daily Revenue ($)',
                        data: values,
                        borderColor: '#00d4ff',
                        backgroundColor: 'rgba(0, 212, 255, 0.1)',
                        borderWidth: 2,
                        fill: true,
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } }
                }
            });
        }

        // Category Doughnut Chart (Needs Product logic)
        const pres = await fetch('/api/analytics/products');
        const pdata = await pres.json();
        const ctxCat = document.getElementById('categoryChart');
        if(ctxCat) {
            new Chart(ctxCat, {
                type: 'doughnut',
                data: {
                    labels: pdata.categories.map(c => c._id),
                    datasets: [{
                        data: pdata.categories.map(c => c.revenue),
                        backgroundColor: neonColors,
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '70%',
                    plugins: { legend: { position: 'right' } }
                }
            });
        }

    } catch(e) { console.error('Chart load error', e); }
}

// Deep Analytics Page Charts
async function loadSalesAnalytics() {
    const res = await fetch('/api/analytics/sales?days=30');
    const data = await res.json();
    
    // Order Status Chart
    const ctxOS = document.getElementById('orderStatusChart');
    if(ctxOS && !chartsInstance.os) {
        chartsInstance.os = new Chart(ctxOS, {
            type: 'bar',
            data: {
                labels: data.status_distribution.map(s => s._id),
                datasets: [{
                    label: 'Orders',
                    data: data.status_distribution.map(s => s.count),
                    backgroundColor: '#b05cff',
                    borderRadius: 4
                }]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });
    }

    const pres = await fetch('/api/analytics/products');
    const pdata = await pres.json();
    const ctxCP = document.getElementById('categoryPerfChart');
    if(ctxCP && !chartsInstance.cp) {
        chartsInstance.cp = new Chart(ctxCP, {
            type: 'bar',
            data: {
                labels: pdata.categories.map(c => c._id),
                datasets: [{
                    label: 'Revenue ($)',
                    data: pdata.categories.map(c => c.revenue),
                    backgroundColor: '#00fa9a',
                    borderRadius: 4
                }]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });
    }
}

async function loadSentimentAnalytics() {
    const res = await fetch('/api/analytics/reviews');
    const data = await res.json();
    
    document.getElementById('sent-pos').textContent = data.sentiment.positive;
    document.getElementById('sent-neu').textContent = data.sentiment.neutral;
    document.getElementById('sent-neg').textContent = data.sentiment.negative;

    const tbody = document.getElementById('reviews-table-body');
    tbody.innerHTML = '';
    data.recent.forEach(r => {
        let stars = '⭐'.repeat(r.rating);
        tbody.innerHTML += `
            <tr>
                <td><strong>${r.user_name}</strong></td>
                <td>${r.product_name}</td>
                <td>${stars}</td>
                <td><small style="color:var(--text-main)">${r.review_text.substring(0,80)}...</small></td>
            </tr>
        `;
    });
}

async function loadGeoAnalytics() {
    const res = await fetch('/api/analytics/users');
    const data = await res.json();
    
    const ctxGeo = document.getElementById('geoChart');
    if(ctxGeo && !chartsInstance.geo) {
        chartsInstance.geo = new Chart(ctxGeo, {
            type: 'bar',
            data: {
                labels: data.geography.map(g => g._id),
                datasets: [{
                    label: 'Users',
                    data: data.geography.map(g => g.count),
                    backgroundColor: '#ff7b00',
                    borderRadius: 4
                }]
            },
            options: { responsive: true, maintainAspectRatio: false, indexAxis: 'y'}
        });
    }
}
