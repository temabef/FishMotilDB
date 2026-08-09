import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/ohta_1996.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_days")
    
    time_pts = [int(t * 86400) for t in group["Time_days"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"ohta_1996_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Anguilla japonica",
        "species_common": "Japanese eel",
        "treatment_category": "extender",
        "treatment_name": method,
        "motility_method": "microscopy",
        "sperm_state": "fresh",
        "experiment_type": "cold_storage",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.1016/0044-8486(95)01246-X",
        "source_authors": "Ohta H.",
        "source_year": 1996,
        "source_figure": "Fig 2",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Ohta 1996")
