// Shared formatting utils
const formatCurrency = (val) => new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(val);
const formatNumber = (val) => new Intl.NumberFormat('en-US').format(val);

// Animate counting numbers
function animateValue(obj, start, end, duration, isCurrency=false) {
    let startTimestamp = null;
    const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp;
        const progress = Math.min((timestamp - startTimestamp) / duration, 1);
        let current = Math.floor(progress * (end - start) + start);
        if (isCurrency) {
            obj.innerHTML = formatCurrency(current);
        } else {
            obj.innerHTML = formatNumber(current);
        }
        if (progress < 1) {
            window.requestAnimationFrame(step);
        } else {
             obj.innerHTML = isCurrency ? formatCurrency(end) : (Number.isInteger(end) ? formatNumber(end) : end.toFixed(1));
        }
    };
    window.requestAnimationFrame(step);
}

// Global API Fetchers for Dashboard (index.html)
async function loadDashboardSummary() {
    try {
        const res = await fetch('/api/dashboard/summary');
        const data = await res.json();
        
        const revEl = document.getElementById('kpi-revenue');
        const ordEl = document.getElementById('kpi-orders');
        const usrEl = document.getElementById('kpi-users');
        const ratEl = document.getElementById('kpi-rating');
        
        if(revEl) animateValue(revEl, 0, data.total_revenue, 1000, true);
        if(ordEl) animateValue(ordEl, 0, data.total_orders, 1000, false);
        if(usrEl) animateValue(usrEl, 0, data.total_users, 1000, false);
        if(ratEl) animateValue(ratEl, 0, data.avg_rating, 1000, false);
    } catch (e) {
        console.error("Failed to load summary", e);
    }
}

async function loadRecentActivity() {
    try {
        const res = await fetch('/api/analytics/users');
        const data = await res.json();
        const tbody = document.getElementById('activity-table-body');
        if(!tbody) return;
        
        tbody.innerHTML = '';
        data.activity.forEach(act => {
            const time = new Date(act.timestamp).toLocaleTimeString();
            const actionFormat = `<span class="badge" style="background: rgba(0,212,255,0.2); color: var(--accent-blue)">${act.action}</span>`;
            tbody.innerHTML += `
                <tr>
                    <td><strong>${act.user_name || 'Guest'}</strong></td>
                    <td>${actionFormat}</td>
                    <td>${act.device}</td>
                    <td style="color: var(--text-muted)">${time}</td>
                </tr>
            `;
        });
    } catch (e) {
        console.error("Failed to load activity", e);
    }
}
