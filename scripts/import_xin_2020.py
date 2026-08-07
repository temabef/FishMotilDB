import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/xin_2020.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    time_pts = group["Time_h"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "extender" # Storage/Seminal Plasma Extender
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"xin_2020_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Acipenser ruthenus",
        "species_common": "Sterlet",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA", 
        "sperm_state": "fresh",
        "time_unit": "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1016/j.theriogenology.2020.07.004",
        "source_authors": "Xin M. et al.",
        "source_year": 2020,
        "source_figure": "Extracted Data",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Xin 2020")
