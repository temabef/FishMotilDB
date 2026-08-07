import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/cejko_2021.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_days")
    
    time_pts = group["Time_days"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "control" if "Control" in method else "extender"
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"cejko_2021_fig_a_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Cyprinus carpio",
        "species_common": "Common Carp",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA",
        "sperm_state": "stored",
        "time_unit": "days",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive",
        "source_doi": "10.1016/j.aquaculture.2021.737385",
        "source_authors": "Cejko B. I. et al.",
        "source_year": 2021,
        "source_figure": "Graph A",
        "extraction_method": "raw_data",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Cejko 2021")
