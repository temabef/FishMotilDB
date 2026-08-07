import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/alavi_2004.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "pH" in method:
        cat = "ph"
        fig = "Fig 1a"
    elif "FW" in method or "Tris" in method:
        cat = "activation_media"
        fig = "Fig 2a"
    elif "NaCl" in method:
        cat = "ions"
        fig = "Fig 3a"
    elif "KCl" in method:
        cat = "ions"
        fig = "Fig 4a"
    elif "CaCl2" in method:
        cat = "ions"
        fig = "Fig 5a"
    elif "MgCl2" in method:
        cat = "ions"
        fig = "Fig 6a"
    elif "Osmol" in method:
        cat = "osmolarity"
        fig = "Fig 7a"
    else:
        cat = "control"
        fig = "Unknown"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"alavi_2004_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Acipenser persicus",
        "species_common": "Persian Sturgeon",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", 
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1530/rep.1.00244",
        "source_authors": "Alavi S.M.H. et al.",
        "source_year": 2004,
        "source_figure": fig,
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Alavi 2004")
