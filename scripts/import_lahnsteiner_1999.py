import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/lahnsteiner_1999.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "control" 
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"lahnsteiner_1999_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Chalcalburnus chalcoides",
        "species_common": "Danube Bleak",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", 
        "sperm_state": "fresh", 
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1002/(SICI)1097-010X(19990901)284:4<454::AID-JEZ12>3.0.CO;2-O",
        "source_authors": "Lahnsteiner F. et al.",
        "source_year": 1999,
        "source_figure": "Table 1",
        "extraction_method": "manual",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Lahnsteiner 1999")
