import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/sayyari_2024.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    
    # Mathematical shift: Time 0 min is actually 10 seconds post-activation
    time_pts = []
    for t in group["Time_min"].tolist():
        if t == 0:
            time_pts.append(10)
        else:
            time_pts.append(int((t * 60) + 10))
            
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    # Extract motility type from method string e.g. "Fish 1 (Total)" -> "total"
    if "(Total)" in method:
        mot_type = "total"
        clean_name = method.replace(" (Total)", "")
    elif "(Progressive)" in method:
        mot_type = "progressive"
        clean_name = method.replace(" (Progressive)", "")
    else:
        mot_type = "total"
        clean_name = method
        
    cat = "control"
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', clean_name.lower()).strip('_')
    curve_id = f"sayyari_2024_{clean_treatment}_{mot_type}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Oryzias latipes",
        "species_common": "Japanese medaka",
        "treatment_category": cat,
        "treatment_name": clean_name,
        "motility_method": "microscopy",
        "sperm_state": "fresh",
        "experiment_type": "activation", # explicitly activation despite long length
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": mot_type,
        "source_doi": "10.1038/s41598-024-65376-8",
        "source_authors": "Sayyari A.",
        "source_year": 2024,
        "source_figure": "Fig 4",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Sayyari 2024")
