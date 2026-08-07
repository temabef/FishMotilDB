import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/mansour_2005.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "disease_model" if "Type II" in method else "control" # Usually type II refers to some variant/pathology or simply different batch, but we can just use control or phenotype.
    cat = "phenotype"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"mansour_2005_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Clarias gariepinus",
        "species_common": "African catfish",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1111/j.1365-2109.2005.01363.x",
        "source_authors": "Mansour N. et al.",
        "source_year": 2005,
        "source_figure": "Fig 1",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Mansour 2005")
