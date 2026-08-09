import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/dreanno_1999.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = [int(t) for t in group["Time_s"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"dreanno_1999_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Dicentrarchus labrax",
        "species_common": "European seabass",
        "treatment_category": "control" if "AM1100" in method else "extender",
        "treatment_name": method,
        "motility_method": "microscopy",
        "sperm_state": "fresh",
        "experiment_type": "activation",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.1530/jrf.0.1160113",
        "source_authors": "Dreanno C.",
        "source_year": 1999,
        "source_figure": "Fig 1a",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Dreanno 1999")
