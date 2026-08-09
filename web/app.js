// Global state
let database = [];
let chartInstance = null;

// Expanded color palette — 20 visually distinct colors for large datasets
const COLORS = [
    '#3b82f6', // blue
    '#ef4444', // red
    '#10b981', // emerald
    '#f59e0b', // amber
    '#8b5cf6', // violet
    '#ec4899', // pink
    '#06b6d4', // cyan
    '#f97316', // orange
    '#14b8a6', // teal
    '#a855f7', // purple
    '#84cc16', // lime
    '#e11d48', // rose
    '#0ea5e9', // sky
    '#eab308', // yellow
    '#6366f1', // indigo
    '#d946ef', // fuchsia
    '#22c55e', // green
    '#64748b', // slate
    '#fb923c', // light orange
    '#2dd4bf', // light teal
];

const MAX_VISIBLE_DEFAULT = 10;

// Initialize app
document.addEventListener('DOMContentLoaded', async () => {
    try {
        const response = await fetch('database.json');
        if (!response.ok) throw new Error('Failed to fetch database.json');
        
        database = await response.json();
        
        updateStats();
        populateFilters();
        setupEventListeners();
        renderDashboard();
    } catch (error) {
        console.error('Error loading database:', error);
        alert('Could not load database.json. Make sure you ran build_db.py and are using a local server (not file://)');
    }
});

function updateStats() {
    document.getElementById('total-curves').textContent = database.length;
}

function populateFilters() {
    const species = new Set();
    const categories = new Set();
    const treatments = new Set();
    const experimentTypes = new Set();

    database.forEach(curve => {
        species.add(curve.species_latin);
        categories.add(curve.treatment_category);
        treatments.add(curve.treatment_name);
        if(curve.experiment_type) experimentTypes.add(curve.experiment_type);
    });

    populateSelect('species-filter', species, true);
    populateSelect('category-filter', categories, true);
    populateSelect('treatment-filter', treatments, true);
    populateSelect('experiment-type-filter', experimentTypes, false);
}

function populateSelect(elementId, itemsSet, hasDefaultAll = true) {
    const select = document.getElementById(elementId);
    
    // Clear options. If hasDefaultAll is true, keep the first option (index 0).
    const keepCount = hasDefaultAll ? 1 : 0;
    while (select.options.length > keepCount) {
        select.remove(keepCount);
    }
    
    Array.from(itemsSet).sort().forEach(item => {
        const option = document.createElement('option');
        option.value = item;
        option.textContent = item;
        select.appendChild(option);
    });
}

function setupEventListeners() {
    ['species-filter', 'category-filter', 'treatment-filter', 'experiment-type-filter'].forEach(id => {
        document.getElementById(id).addEventListener('change', renderDashboard);
    });

    // SPA Navigation Logic
    const navBtns = document.querySelectorAll('.nav-btn[data-page], .nav-btn-shortcut[data-page]');
    const pages = document.querySelectorAll('.page-section');

    navBtns.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const targetPage = e.currentTarget.dataset.page;
            
            // Update active state on sidebar buttons only
            document.querySelectorAll('.sidebar-nav .nav-btn').forEach(b => b.classList.remove('active'));
            const correspondingSidebarBtn = document.querySelector(`.sidebar-nav .nav-btn[data-page="${targetPage}"]`);
            if (correspondingSidebarBtn) correspondingSidebarBtn.classList.add('active');

            // Show target page, hide others
            pages.forEach(page => {
                if (page.id === `page-${targetPage}`) {
                    page.style.display = 'block';
                } else {
                    page.style.display = 'none';
                }
            });
        });
    });

    // Modal Logic
    const modal = document.getElementById('about-modal');
    const btn = document.getElementById('about-btn');
    const span = document.getElementsByClassName('close-btn')[0];

    btn.onclick = () => { modal.style.display = 'flex'; };
    span.onclick = () => { modal.style.display = 'none'; };
    window.onclick = (e) => {
        if (e.target == modal) {
            modal.style.display = 'none';
        }
    };

    // Toggle-all button in legend
    document.getElementById('legend-toggle-all').addEventListener('click', toggleAllCurves);

    // Search Legend
    document.getElementById('legend-search').addEventListener('input', (e) => {
        const term = e.target.value.toLowerCase();
        const items = document.querySelectorAll('.legend-item');
        items.forEach(item => {
            const label = item.querySelector('.legend-label').textContent.toLowerCase();
            item.style.display = label.includes(term) ? 'flex' : 'none';
        });
    });

    // Search Table
    document.getElementById('table-search').addEventListener('input', (e) => {
        const term = e.target.value.toLowerCase();
        const rows = document.querySelectorAll('#metadata-body tr');
        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            row.style.display = text.includes(term) ? 'table-row' : 'none';
        });
    });
}

function getFilteredData() {
    const species = document.getElementById('species-filter').value;
    const category = document.getElementById('category-filter').value;
    const treatment = document.getElementById('treatment-filter').value;
    const experimentType = document.getElementById('experiment-type-filter').value;

    return database.filter(curve => {
        const matchSpecies = species === 'all' || curve.species_latin === species;
        const matchCategory = category === 'all' || curve.treatment_category === category;
        const matchTreatment = treatment === 'all' || curve.treatment_name === treatment;
        const matchExpType = experimentType === 'all' || curve.experiment_type === experimentType;
        return matchSpecies && matchCategory && matchTreatment && matchExpType;
    });
}

function renderDashboard() {
    // Clear search boxes when filter changes
    document.getElementById('legend-search').value = '';
    document.getElementById('table-search').value = '';

    const filtered = getFilteredData();
    renderChart(filtered);
    renderCustomLegend(filtered);
    renderTable(filtered);
    // Update stats to show filtered count
    document.getElementById('total-curves').textContent = filtered.length;
}

function getCurveLabel(curve) {
    const author = curve.source_authors ? curve.source_authors.split(' ')[0] : 'Unknown';
    return `${author} et al. - ${curve.treatment_name}`;
}

function renderChart(data) {
    const ctx = document.getElementById('motilityChart').getContext('2d');
    
    // Destroy existing chart to prevent memory leaks/overlap
    if (chartInstance) {
        chartInstance.destroy();
    }

    // Build datasets for Chart.js
    const datasets = data.map((curve, index) => {
        const points = curve.time_points.map((t, i) => ({
            x: t,
            y: curve.motility_pct[i]
        }));
        
        // Sort points by time just in case
        points.sort((a, b) => a.x - b.x);

        const color = COLORS[index % COLORS.length];

        return {
            label: getCurveLabel(curve),
            data: points,
            borderColor: color,
            backgroundColor: color,
            borderWidth: 2,
            tension: 0.3,
            pointRadius: 4,
            pointHoverRadius: 6,
            hidden: index >= MAX_VISIBLE_DEFAULT // Hide curves beyond the top 10
        };
    });

    chartInstance = new Chart(ctx, {
        type: 'line',
        data: { datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'nearest',
                intersect: false,
            },
            plugins: {
                legend: {
                    display: false // Disabled — we use our custom legend
                },
                tooltip: {
                    backgroundColor: 'rgba(15, 23, 42, 0.9)',
                    titleColor: '#f8fafc',
                    bodyColor: '#e2e8f0',
                    borderColor: 'rgba(255,255,255,0.1)',
                    borderWidth: 1,
                    callbacks: {
                        title: function(context) {
                            let value = context[0].parsed.x;
                            let formatted = value + 's';
                            if (value >= 86400) formatted += ` (${(value/86400).toFixed(2)} days)`;
                            else if (value >= 3600) formatted += ` (${(value/3600).toFixed(2)} hours)`;
                            else if (value >= 60) formatted += ` (${(value/60).toFixed(1)} min)`;
                            return `Time: ${formatted}`;
                        },
                        label: function(context) {
                            return `${context.dataset.label}: ${context.parsed.y}% Motility`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    type: 'linear',
                    title: {
                        display: true,
                        text: getXAxisLabel(),
                        color: '#94a3b8'
                    },
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { 
                        color: '#94a3b8',
                        callback: function(value) {
                            if (value === 0) return '0';
                            if (value >= 86400) return (value / 86400).toFixed(1) + 'd';
                            if (value >= 3600) return (value / 3600).toFixed(1) + 'h';
                            if (value >= 300) return (value / 60).toFixed(0) + 'm';
                            return value + 's';
                        }
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Motility (%)',
                        color: '#94a3b8'
                    },
                    min: 0,
                    max: 100,
                    grid: { color: 'rgba(255,255,255,0.05)' },
                    ticks: { color: '#94a3b8' }
                }
            }
        }
    });
}

function renderCustomLegend(data) {
    const legendList = document.getElementById('legend-list');
    legendList.innerHTML = '';

    data.forEach((curve, index) => {
        const li = document.createElement('li');
        li.className = 'legend-item';
        if (index >= MAX_VISIBLE_DEFAULT) {
            li.classList.add('hidden');
        }
        li.dataset.index = index;

        const swatch = document.createElement('span');
        swatch.className = 'legend-swatch';
        swatch.style.backgroundColor = COLORS[index % COLORS.length];

        const label = document.createElement('span');
        label.className = 'legend-label';
        label.textContent = getCurveLabel(curve);
        label.title = getCurveLabel(curve); // Full text on hover

        li.appendChild(swatch);
        li.appendChild(label);

        // Click to toggle visibility
        li.addEventListener('click', () => toggleCurve(index, li));

        legendList.appendChild(li);
    });
}

function toggleCurve(index, legendItem) {
    if (!chartInstance) return;

    const meta = chartInstance.data.datasets[index];
    meta.hidden = !meta.hidden;

    legendItem.classList.toggle('hidden', meta.hidden);

    chartInstance.update();
}

function toggleAllCurves() {
    if (!chartInstance) return;

    // If any are visible, hide all. If all hidden, show all.
    const anyVisible = chartInstance.data.datasets.some(ds => !ds.hidden);

    chartInstance.data.datasets.forEach((ds, i) => {
        ds.hidden = anyVisible;
    });

    // Update legend items
    const items = document.querySelectorAll('.legend-item');
    items.forEach(item => {
        item.classList.toggle('hidden', anyVisible);
    });

    chartInstance.update();
}

function getXAxisLabel() {
    const expType = document.getElementById('experiment-type-filter').value;
    if (expType === 'activation') return 'Time Post-Activation (Dynamic Scale)';
    if (expType === 'toxicity_equilibration') return 'Equilibration Time (Dynamic Scale)';
    if (expType === 'cold_storage') return 'Storage Time (Dynamic Scale)';
    return 'Time (Dynamic Scale)';
}

function renderTable(data) {
    const tbody = document.getElementById('metadata-body');
    tbody.innerHTML = ''; // clear

    function formatTime(s) {
        if (s === null || s === undefined) return 'N/A';
        if (s >= 86400) return (s / 86400).toFixed(1) + 'd';
        if (s >= 3600) return (s / 3600).toFixed(1) + 'h';
        if (s >= 60) return (s / 60).toFixed(1) + 'm';
        return s + 's';
    }

    data.forEach(curve => {
        const tr = document.createElement('tr');
        
        // Extract first author
        const author = curve.source_authors ? curve.source_authors.split(',')[0] : 'Unknown';
        
        const mMax = curve.m_max !== undefined ? curve.m_max + '%' : 'N/A';
        const tHalf = formatTime(curve.t_half);
        const tEnd = formatTime(curve.t_end);
        
        tr.innerHTML = `
            <td>${author} et al. (${curve.source_year})</td>
            <td>
                <i>${curve.species_latin}</i><br>
                <span style="font-size: 11px; color: #94a3b8;">${curve.family || 'Unknown'} | ${curve.habitat || 'Unknown'}</span>
            </td>
            <td>${curve.treatment_name} <br><span style="font-size: 11px; color: #94a3b8;">(${curve.treatment_category})</span></td>
            <td>${curve.motility_method}</td>
            <td>
                <span style="font-size: 11px;"><b>M<sub>max</sub>:</b> ${mMax}</span><br>
                <span style="font-size: 11px;"><b>T<sub>½</sub>:</b> ${tHalf}</span><br>
                <span style="font-size: 11px;"><b>T<sub>end</sub>:</b> ${tEnd}</span>
            </td>
            <td>
                <a href="https://doi.org/${curve.source_doi}" target="_blank" class="btn-link">Read Paper ↗</a>
            </td>
        `;
        tbody.appendChild(tr);
    });
}
