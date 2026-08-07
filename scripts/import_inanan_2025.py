import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/inanan_2025.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "activation_media" # pH level of the activation medium
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"inanan_2025_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Oreochromis niloticus",
        "species_common": "Nile tilapia",
        "treatment_category": cat,
        "treatment_name": f"Activation at {method}",
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.24925/turjaf.v13i8.2103-2110.7693",
        "source_authors": "Inanan B.E.",
        "source_year": 2025,
        "source_figure": "Fig 4",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Inanan 2025")
