// Global state
let database = [];
let chartInstance = null;

// Color palette for charts
const COLORS = [
    '#3b82f6', // blue
    '#ef4444', // red
    '#10b981', // green
    '#f59e0b', // yellow
    '#8b5cf6', // purple
    '#ec4899', // pink
    '#06b6d4', // cyan
];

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
    const timeUnits = new Set();

    database.forEach(curve => {
        species.add(curve.species_latin);
        categories.add(curve.treatment_category);
        treatments.add(curve.treatment_name);
        if(curve.time_unit) timeUnits.add(curve.time_unit);
    });

    populateSelect('species-filter', species, true);
    populateSelect('category-filter', categories, true);
    populateSelect('treatment-filter', treatments, true);
    populateSelect('time-unit-filter', timeUnits, false);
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
    ['species-filter', 'category-filter', 'treatment-filter', 'time-unit-filter'].forEach(id => {
        document.getElementById(id).addEventListener('change', renderDashboard);
    });
}

function getFilteredData() {
    const species = document.getElementById('species-filter').value;
    const category = document.getElementById('category-filter').value;
    const treatment = document.getElementById('treatment-filter').value;
    const timeUnit = document.getElementById('time-unit-filter').value;

    return database.filter(curve => {
        const matchSpecies = species === 'all' || curve.species_latin === species;
        const matchCategory = category === 'all' || curve.treatment_category === category;
        const matchTreatment = treatment === 'all' || curve.treatment_name === treatment;
        const matchTimeUnit = timeUnit === 'all' || curve.time_unit === timeUnit;
        return matchSpecies && matchCategory && matchTreatment && matchTimeUnit;
    });
}

function renderDashboard() {
    const filtered = getFilteredData();
    renderChart(filtered);
    renderTable(filtered);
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
            label: `${curve.source_authors.split(',')[0]} et al. - ${curve.treatment_name}`,
            data: points,
            borderColor: color,
            backgroundColor: color,
            borderWidth: 2,
            tension: 0.3, // smooth curves
            pointRadius: 4,
            pointHoverRadius: 6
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
                    position: 'right',
                    labels: { color: '#f8fafc' }
                },
                tooltip: {
                    backgroundColor: 'rgba(15, 23, 42, 0.9)',
                    titleColor: '#f8fafc',
                    bodyColor: '#e2e8f0',
                    borderColor: 'rgba(255,255,255,0.1)',
                    borderWidth: 1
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
                    ticks: { color: '#94a3b8' }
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

function getXAxisLabel() {
    const timeUnit = document.getElementById('time-unit-filter').value;
    if (timeUnit === 'seconds') return 'Time Post-Activation (Seconds)';
    if (timeUnit === 'minutes') return 'Equilibration Time (Minutes)';
    if (timeUnit === 'hours') return 'Storage Time (Hours)';
    if (timeUnit === 'days') return 'Storage Time (Days)';
    return 'Time (Mixed Units - Please Filter)';
}

function renderTable(data) {
    const tbody = document.getElementById('metadata-body');
    tbody.innerHTML = ''; // clear

    data.forEach(curve => {
        const tr = document.createElement('tr');
        
        // Extract first author
        const author = curve.source_authors ? curve.source_authors.split(',')[0] : 'Unknown';
        
        tr.innerHTML = `
            <td>${author} et al. (${curve.source_year})</td>
            <td><i>${curve.species_latin}</i></td>
            <td>${curve.treatment_name} <span style="font-size: 11px; color: #94a3b8;">(${curve.treatment_category})</span></td>
            <td>${curve.motility_method}</td>
            <td>
                <a href="https://doi.org/${curve.source_doi}" target="_blank" class="btn-link">Read Paper ↗</a>
            </td>
        `;
        tbody.appendChild(tr);
    });
}
