import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/warnecke_2003.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Series"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    # We use progressive motility because it's the biologically relevant metric for fertilization
    mot_pts = group["Progressive_Motility_Percent"].tolist()
    
    cat = "extender"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"warnecke_2003_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Cyprinus carpio",
        "species_common": "Common Carp",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA",
        "sperm_state": "stored",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive",
        "source_doi": "10.1016/S0044-8486(02)00371-X",
        "source_authors": "Warnecke D. & Pluta H.J.",
        "source_year": 2003,
        "source_figure": "Fig 1 (Motile Sperm)",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Warnecke 2003")
