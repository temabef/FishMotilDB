import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/leiarius_marmoratus_fresh.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    time_pts = group["Time_h"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "control"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"leiarius_marmoratus_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Leiarius marmoratus",
        "species_common": "Marbled pimelodus",
        "treatment_category": cat,
        "treatment_name": "Fresh Semen Storage",
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "fresh",
        "time_unit": "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive", # Stated in Panel A
        "source_doi": "unknown", # To be updated
        "source_authors": "Unknown et al.",
        "source_year": 2025, # placeholder
        "source_figure": "Fig 1A",
        "extraction_method": "direct_from_figure",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Leiarius marmoratus paper")
