import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/billard_1995.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    
    time_pts = group["Time_min"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "control"
    sperm_state = "fresh"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"billard_1995_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Cyprinus carpio",
        "species_common": "Common Carp",
        "treatment_category": cat,
        "treatment_name": f"{method} (50 mM NaCl)",
        "motility_method": "Microscopy/Visual", # Based on 1995 it might be microscopy, but we'll use visual if unclear, or just say CASA if they used early CASA. The paper is old, probably microscopy.
        "sperm_state": sperm_state,
        "time_unit": "minutes",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total since it just says % motility and it's an old paper
        "source_doi": "10.1016/0044-8486(94)00231-C",
        "source_authors": "Billard R. et al.",
        "source_year": 1995,
        "source_figure": "Fig 4",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Billard 1995")
