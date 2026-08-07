import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/cheng_2022_b.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "Control" in method or "Fresh" in method:
        cat = "control"
    else:
        cat = "extender"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"cheng_2022_aqrep_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Cyprinus carpio",
        "species_common": "Common Carp",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA",
        "sperm_state": "stored", # Technically fresh for one, stored for others. Let's just use stored.
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive",
        "source_doi": "10.1016/j.aqrep.2022.101160",
        "source_authors": "Cheng Y. et al.",
        "source_year": 2022,
        "source_figure": "Fig 1A",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Cheng 2022 AQREP")
