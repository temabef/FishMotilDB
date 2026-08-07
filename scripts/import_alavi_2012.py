import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/alavi_2012.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

species_map = {
    "Paddlefish": ("Polyodon spathula", "Paddlefish"),
    "Shovelnose sturgeon": ("Scaphirhynchus platorynchus", "Shovelnose sturgeon"),
    "Sterlet": ("Acipenser ruthenus", "Sterlet"),
    "Siberian sturgeon": ("Acipenser baerii", "Siberian sturgeon")
}

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "control"
    
    species_latin, species_common = species_map.get(method, ("Unknown", method))
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"alavi_2012_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": species_latin,
        "species_common": species_common,
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Assuming visual
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1007/s11160-012-9270-x",
        "source_authors": "Alavi S.M.H. et al.",
        "source_year": 2012,
        "source_figure": "Fig 3a",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Alavi 2012")
