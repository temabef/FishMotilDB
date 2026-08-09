import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/baiandina_2021.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    
    time_pts = [int(t * 60) for t in group["Time_min"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"baiandina_2021_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Scophthalmus maximus",
        "species_common": "Black Sea turbot",
        "treatment_category": "control" if "1:10 Dilution" in method else "extender",
        "treatment_name": method,
        "motility_method": "casa",
        "sperm_state": "fresh",
        "experiment_type": "activation",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.1088/1755-1315/937/2/022076",
        "source_authors": "Baiandina Iu.",
        "source_year": 2021,
        "source_figure": "Fig 1b",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Baiandina 2021")
