import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/galo_2013.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    time_pts = group["Time_h"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "control"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"galo_2013_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Leiarius marmoratus",
        "species_common": "Amazon catfish",
        "treatment_category": cat,
        "treatment_name": f"{method} (Cold Storage)",
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "stored",
        "time_unit": "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive", # Stated in figure
        "source_doi": "10.1590/1519-6984.00313",
        "source_authors": "Galo J.M. et al.",
        "source_year": 2013,
        "source_figure": "Fig 2",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Galo 2013")
