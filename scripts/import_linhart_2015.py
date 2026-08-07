import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/linhart_2015.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "control"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"linhart_2015_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Cyprinus carpio",
        "species_common": "Common Carp",
        "treatment_category": cat,
        "treatment_name": f"{method} (distilled water)",
        "motility_method": "CASA",
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive", # Usually CASA progressive in newer papers unless specified total. We'll use progressive.
        "source_doi": "10.1111/jai.12736",
        "source_authors": "Linhart O. et al.",
        "source_year": 2015,
        "source_figure": "Fig 1",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Linhart 2015")
