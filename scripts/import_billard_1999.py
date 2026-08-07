import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/billard_1999.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "activation_media" # standard Tris HCl pH 8.0 activation
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"billard_1999_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Acipenser baerii",
        "species_common": "Siberian sturgeon",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", 
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1111/j.1439-0426.1999.tb00234.x",
        "source_authors": "Billard R. et al.",
        "source_year": 1999,
        "source_figure": "Fig 1",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Billard 1999")
