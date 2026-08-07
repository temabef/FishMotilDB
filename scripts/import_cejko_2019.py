import json
from pathlib import Path

out_dir = Path("data/raw")
out_dir.mkdir(exist_ok=True, parents=True)

# Curve 1: High Quality
curve1 = {
    "curve_id": "cejko_2019_high_quality",
    "species_latin": "Cyprinus carpio",
    "species_common": "Common Carp",
    "treatment_category": "extender",
    "treatment_name": "ASP (High Quality Sperm)",
    "motility_method": "CASA",
    "sperm_state": "stored",
    "time_unit": "hours",
    "time_points": [0, 1, 24],
    "motility_pct": [60.0, 83.0, 90.0],
    "motility_type": "progressive",
    "source_doi": "10.1016/j.aquaculture.2019.03.049",
    "source_authors": "Cejko B.I. et al.",
    "source_year": 2019,
    "source_figure": "Fig 1A",
    "extraction_method": "visual_ai",
    "curator": "Saheed Kolawole",
    "quality_flag": "unverified"
}

# Curve 2: Low Quality
curve2 = {
    "curve_id": "cejko_2019_low_quality",
    "species_latin": "Cyprinus carpio",
    "species_common": "Common Carp",
    "treatment_category": "extender",
    "treatment_name": "ASP (Low Quality Sperm)",
    "motility_method": "CASA",
    "sperm_state": "stored",
    "time_unit": "hours",
    "time_points": [0, 1, 24],
    "motility_pct": [5.0, 63.0, 92.0],
    "motility_type": "progressive",
    "source_doi": "10.1016/j.aquaculture.2019.03.049",
    "source_authors": "Cejko B.I. et al.",
    "source_year": 2019,
    "source_figure": "Fig 1A",
    "extraction_method": "visual_ai",
    "curator": "Saheed Kolawole",
    "quality_flag": "unverified"
}

with open(out_dir / "cejko_2019_high_quality.json", "w") as f:
    json.dump(curve1, f, indent=2)

with open(out_dir / "cejko_2019_low_quality.json", "w") as f:
    json.dump(curve2, f, indent=2)

print("Imported 2 curves from Cejko 2019")
