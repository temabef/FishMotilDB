# FishMotilDB 🐟

**A curated, open-access database of fish sperm motility time-course curves with interactive analysis tools.**

[![License: MIT](https://img.shields.io/badge/Code-MIT-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/Data-CC%20BY%204.0-lightgrey.svg)](LICENSE-DATA)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-green.svg)](https://python.org)
[![Tests](https://github.com/temabef/FishMotilDB/actions/workflows/ci.yml/badge.svg)](https://github.com/temabef/FishMotilDB/actions)

---

## The Problem

Every fish sperm lab measures motility over time after activation — and often tests how treatments (antioxidants, cryoprotectants, pollutants) shift that decline curve. Yet every lab reinvents the wheel: curves are plotted in Excel, fit with ad-hoc models, and raw time-series data is rarely shared. No two papers report the same summary statistics. Meta-analysis is a nightmare.

## The Solution

**FishMotilDB** provides:

1. **A gold-standard dataset** of fish sperm motility time-course curves, manually curated from the literature and contributed lab data, with standardised metadata (species, temperature, osmolality, treatment, measurement method).

2. **A Python package** (`fishmotildb`) for loading, validating, fitting, and visualising motility curves — including dose–response meta-analysis tools.

3. **An interactive dashboard** for exploring curves, fitting models, and performing meta-analyses without writing code.

## Quick Start

### Install

```bash
pip install fishmotildb
```

### Load and explore the database

```python
from fishmotildb import load_database, plot_motility_decline

# Load all curves
db = load_database()

# Filter by species
zebrafish = db[db['species_latin'] == 'Danio rerio']

# Plot motility decline curves
plot_motility_decline(zebrafish, group_by='treatment_name')
```

### Fit a model to a curve

```python
from fishmotildb import fit_exponential_decay, plot_model_fit

time = [0, 10, 20, 30, 60, 90, 120]
motility = [95, 82, 61, 45, 18, 5, 1]

result = fit_exponential_decay(time, motility)
print(result)  # Parameters, R², AIC, confidence intervals

plot_model_fit(time, motility, result)
```

## Data Schema

Each curve in the database includes:

| Field | Description |
|-------|-------------|
| `species_latin` | Scientific name |
| `treatment_category` | control, antioxidant, cryoprotectant, pollutant, etc. |
| `treatment_name` | Specific compound name |
| `temperature_c` | Temperature (°C) |
| `motility_method` | CASA, visual estimate, or other |
| `time_points` | Array of time values |
| `motility_pct` | Array of motility percentages |
| `source_doi` | DOI of source paper |

See the full schema in [`schema/curve_schema.json`](schema/curve_schema.json).

## Project Structure

```
FishMotilDB/
├── data/raw/           # Individual curve CSVs
├── data/compiled/      # Master dataset (auto-generated)
├── fishmotildb/        # Python package
│   ├── io.py           # Data loading & validation
│   ├── models.py       # Curve fitting
│   ├── plotting.py     # Visualisation
│   └── meta.py         # Meta-analysis
├── dashboard/          # Streamlit web app
├── tests/              # Test suite
└── docs/               # Documentation
```

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on:
- Submitting new motility curves
- Reporting issues
- Proposing features

## Citing FishMotilDB

If you use FishMotilDB in your research, please cite:

```bibtex
@software{fishmotildb,
  title = {FishMotilDB: A Curated Database of Fish Sperm Motility Curves},
  author = {Kolawole, Saheed Oluwasola},
  year = {2026},
  url = {https://github.com/temabef/FishMotilDB}
}
```

## License

- **Code**: [MIT License](LICENSE)
- **Data**: [Creative Commons Attribution 4.0 International](LICENSE-DATA)

## Status

🟢 **Active Development** — Phase 0 (Project Setup)
