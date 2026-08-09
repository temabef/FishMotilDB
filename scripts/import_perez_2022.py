import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/perez_2022.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_days")
    
    # Convert days to seconds
    time_pts = [int(t * 86400) for t in group["Time_days"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "extender" if "Treatment" in method or "Mg" in method else "control"
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"perez_2022_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Takifugu alboplumbeus",
        "species_common": "Pufferfish",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "microscopy",
        "sperm_state": "fresh",
        "experiment_type": "cold_storage",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.1016/j.aquaculture.2022.738146",
        "source_authors": "Perez L.",
        "source_year": 2022,
        "source_figure": method.split(" - ")[0],
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Perez 2022")
