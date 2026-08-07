import json
from pathlib import Path
import re

out_dir = Path("data/raw")
out_dir.mkdir(exist_ok=True, parents=True)

# Define the extracted data
datasets = [
    {
        "figure": "Fig 1 Activation Medium",
        "category": "extender",
        "time_unit": "minutes",
        "time_points": [0.5, 1.0, 2.0, 5.0, 10.0, 15.0, 20.0],
        "curves": {
            "De-ionized water": [93.0, 85.0, 55.0, 45.0, 30.0, 20.0, 3.0],
            "0.3% NaCl": [98.0, 86.0, 70.0, 45.0, 7.0, 2.0, 0.0],
            "HBSS 170": [90.0, 88.0, 70.0, 50.0, 15.0, 5.0, 0.0]
        }
    },
    {
        "figure": "Fig 2 Collection Method",
        "category": "other",
        "time_unit": "hours",
        "time_points": [0.5, 2.0, 4.0, 10.0, 24.0, 48.0],
        "curves": {
            "Abdominal massage": [90.0, 85.0, 82.0, 76.0, 24.0, 0.0],
            "Dissecting with crushing": [64.0, 38.0, 6.0, 0.0, 0.0, 0.0],
            "Dissecting without crushing": [88.0, 81.0, 79.0, 60.0, 15.0, 0.0]
        }
    },
    {
        "figure": "Fig 3 Storage Medium",
        "category": "extender",
        "time_unit": "hours",
        "time_points": [0.5, 2.0, 4.0, 10.0, 24.0],
        "curves": {
            "HBSS": [92.0, 87.0, 82.0, 67.0, 3.0],
            "BSMIS": [77.0, 60.0, 27.0, 3.0, 0.0]
        }
    },
    {
        "figure": "Fig 4 Storage pH",
        "category": "other",
        "time_unit": "hours",
        "time_points": [2.0, 4.0, 10.0, 24.0],
        "curves": {
            "pH 6.5": [45.0, 33.0, 10.0, 0.0],
            "pH 7.0": [72.0, 46.0, 23.0, 0.0],
            "pH 7.5": [79.0, 77.0, 57.0, 0.0],
            "pH 8.0": [85.0, 82.0, 70.0, 0.0]
        }
    }
]

count = 0
for ds in datasets:
    for treatment, mot_pts in ds["curves"].items():
        clean_fig = re.sub(r'[^a-zA-Z0-9]', '_', ds['figure'].lower()).strip('_')
        clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', treatment.lower()).strip('_')
        
        curve_id = f"jing_2009_{clean_fig}_{clean_treatment}"
        
        json_data = {
            "curve_id": curve_id,
            "species_latin": "Danio rerio",
            "species_common": "Zebrafish",
            "treatment_category": ds["category"],
            "treatment_name": treatment,
            "motility_method": "CASA",
            "sperm_state": "stored" if ds["time_unit"] == "hours" else "fresh",
            "time_unit": ds["time_unit"],
            "time_points": ds["time_points"],
            "motility_pct": mot_pts,
            "motility_type": "progressive",
            "source_doi": "10.1016/j.aquaculture.2009.02.027",
            "source_authors": "Jing R. et al.",
            "source_year": 2009,
            "source_figure": ds["figure"],
            "extraction_method": "ai_visual_estimate",
            "curator": "Antigravity AI",
            "quality_flag": "unverified"
        }
        
        with open(out_dir / f"{curve_id}.json", "w") as f:
            json.dump(json_data, f, indent=2)
        count += 1

print(f"Generated {count} curve JSONs for Jing 2009")
