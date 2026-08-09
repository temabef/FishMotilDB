import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/ohta_2001.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    
    time_pts = [int(t * 60) for t in group["Time_min"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"ohta_2001_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Anguilla japonica",
        "species_common": "Japanese eel",
        "treatment_category": "extender",
        "treatment_name": method,
        "motility_method": "microscopy",
        "sperm_state": "fresh",
        "experiment_type": "equilibration",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.1016/S0044-8486(00)00597-4",
        "source_authors": "Ohta H.",
        "source_year": 2001,
        "source_figure": "Fig 2",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Ohta 2001")
