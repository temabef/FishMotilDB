import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/montague_2023.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    state = "cryopreserved" if "Cryopreserved" in method else "fresh"
    cat = "cryoprotectant" if state == "cryopreserved" else "control"
    mot_type = "progressive" if "Progressive" in method else "total"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"montague_2023_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Ictalurus furcatus",
        "species_common": "Blue catfish",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA",
        "sperm_state": state,
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": mot_type,
        "source_doi": "10.1016/j.aquaculture.2023.739611",
        "source_authors": "Montague H.R. et al.",
        "source_year": 2023,
        "source_figure": "Fig 2",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Montague 2023")
