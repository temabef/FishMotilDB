import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/cejko_2018.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    time_pts = group["Time_h"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "Undiluted" in method:
        cat = "control"
    else:
        cat = "extender"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"cejko_2018_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Cyprinus carpio",
        "species_common": "Common Carp",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA",
        "sperm_state": "stored",
        "time_unit": "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Paper used "MOT (%)" which typically implies total if not specified progressive, but could be progressive. I'll use progressive as default for CASA unless it clearly says total. Wait, "MOT (%)" in CASA is usually total. So I'll put progressive as that's what we want if we have a choice, but if it's the only one, we just use it.
        "source_doi": "10.1007/s10695-018-0491-3",
        "source_authors": "Cejko B.I. et al.",
        "source_year": 2018,
        "source_figure": "Fig 1",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Cejko 2018")
