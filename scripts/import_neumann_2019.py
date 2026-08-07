import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/neumann_2019.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "cryoprotectant" # Sperm was cryopreserved
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"neumann_2019_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Rhamdia quelen",
        "species_common": "Gray catfish",
        "treatment_category": cat,
        "treatment_name": "Cryopreserved Sperm",
        "motility_method": "CASA",
        "sperm_state": "cryopreserved",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1016/j.anireprosci.2019.01.001",
        "source_authors": "Neumann G. et al.",
        "source_year": 2019,
        "source_figure": "Fig 1B",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Neumann 2019")
