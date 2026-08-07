import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/linhart_2020.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "storage" if "Days Storage" in method and not "0 Days" in method else "control"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"linhart_2020_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Silurus glanis",
        "species_common": "European catfish",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Default if not specified
        "sperm_state": "stored" if cat == "storage" else "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1016/j.aquaculture.2020.735620",
        "source_authors": "Linhart O. et al.",
        "source_year": 2020,
        "source_figure": "Fig 1",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Linhart 2020")
