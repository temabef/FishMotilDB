import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/legendre_2016.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    
    # Convert minutes to seconds
    time_pts = [t * 60 for t in group["Time_min"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "control" if method == "FW Fish" else "salinity_acclimation"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"legendre_2016_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Sarotherodon melanotheron heudelotii",
        "species_common": "Blackchin tilapia",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "microscopy", # Inferred from text, generic activation
        "sperm_state": "fresh",
        "experiment_type": "activation", # EXPLICITLY overriding the length heuristic
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.1016/j.theriogenology.2016.04.066",
        "source_authors": "Legendre M.",
        "source_year": 2016,
        "source_figure": "Fig 12",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Legendre 2016")
