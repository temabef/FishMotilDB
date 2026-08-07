import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/jenkins_1997.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_days")
    
    time_pts = group["Time_days"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "extender" if "Sterile" in method else "control"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"jenkins_1997_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Ictalurus punctatus",
        "species_common": "Channel catfish",
        "treatment_category": cat,
        "treatment_name": f"{method} (Cold Storage 4°C)",
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "stored",
        "time_unit": "days",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1111/j.1749-7345.1997.tb00644.x",
        "source_authors": "Jenkins J.A. and Tiersch T.R.",
        "source_year": 1997,
        "source_figure": "Fig 1",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Jenkins 1997")
