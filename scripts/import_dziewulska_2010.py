import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/dziewulska_2010.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = [int(t) for t in group["Time_s"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"dziewulska_2010_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Salmo salar",
        "species_common": "Atlantic salmon",
        "treatment_category": "control" if "Undiluted" in method else "extender",
        "treatment_name": method,
        "motility_method": "casa",
        "sperm_state": "fresh",
        "experiment_type": "activation",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.1111/j.1439-0426.2010.01538.x",
        "source_authors": "Dziewulska K.",
        "source_year": 2010,
        "source_figure": "Fig 1h",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Dziewulska 2010")
