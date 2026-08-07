import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/marinovic_2021.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    time_pts = group["Time_h"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "F/" in method:
        cat = "control"
        sperm_state = "fresh"
    elif "C/" in method:
        cat = "cryopreservation"
        sperm_state = "thawed"
    else: # "W/"
        cat = "cryopreservation"
        sperm_state = "washed"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"marinovic_2021_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Cyprinus carpio",
        "species_common": "Common Carp",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA",
        "sperm_state": sperm_state,
        "time_unit": "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive",
        "source_doi": "10.1016/j.cryobiol.2021.01.007",
        "source_authors": "Marinovic Z. et al.",
        "source_year": 2021,
        "source_figure": "Fig 1B",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Marinovic 2021")
