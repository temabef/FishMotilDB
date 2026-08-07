import json
from pathlib import Path
import re

out_dir = Path("data/raw")
out_dir.mkdir(exist_ok=True, parents=True)

# Define the extracted data
datasets = [
    {
        "figure": "Fig 1 AS vs DI",
        "category": "osmolality",
        "time_unit": "seconds",
        "time_points": [15.0, 60.0, 120.0, 180.0, 240.0, 300.0],
        "curves": {
            "AS": [74.0, 73.0, 55.0, 44.0, 39.0, 34.0],
            "DI": [76.0, 33.0, 3.0, 2.0, 1.0, 2.0]
        }
    },
    {
        "figure": "Fig 3A Metabolic Inhibitors",
        "category": "other",
        "time_unit": "seconds",
        "time_points": [15.0, 30.0, 60.0, 90.0, 120.0],
        "curves": {
            "AS": [90.0, 89.0, 75.0, 74.0, 59.0],
            "DNP": [94.0, 95.0, 69.0, 26.0, 6.0],
            "KCN": [91.0, 87.0, 67.0, 19.0] # KCN stops at 90s
        }
    }
]

count = 0
for ds in datasets:
    for treatment, mot_pts in ds["curves"].items():
        clean_fig = re.sub(r'[^a-zA-Z0-9]', '_', ds['figure'].lower()).strip('_')
        clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', treatment.lower()).strip('_')
        
        curve_id = f"ingermann_2011_{clean_fig}_{clean_treatment}"
        
        # Match time points to the length of the data (for KCN)
        t_pts = ds["time_points"][:len(mot_pts)]
        
        cat = ds["category"]
        if treatment == "AS":
            cat = "control"
            
        json_data = {
            "curve_id": curve_id,
            "species_latin": "Danio rerio",
            "species_common": "Zebrafish",
            "treatment_category": cat,
            "treatment_name": treatment,
            "motility_method": "CASA",
            "sperm_state": "fresh",
            "time_unit": ds["time_unit"],
            "time_points": t_pts,
            "motility_pct": mot_pts,
            "motility_type": "progressive",
            "source_doi": "10.1016/j.cbpa.2010.12.008",
            "source_authors": "Ingermann R. L. et al.",
            "source_year": 2011,
            "source_figure": ds["figure"],
            "extraction_method": "ai_visual_estimate",
            "curator": "Antigravity AI",
            "quality_flag": "unverified"
        }
        
        with open(out_dir / f"{curve_id}.json", "w") as f:
            json.dump(json_data, f, indent=2)
        count += 1

print(f"Generated {count} curve JSONs for Ingermann 2011")
