import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/garncarek_2022.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    time_pts = group["Time_h"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "disease_model" # Toxicity
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"garncarek_2022_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Oncorhynchus mykiss",
        "species_common": "Rainbow Trout",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Assuming visual
        "sperm_state": "stored",
        "time_unit": "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.3390/ijerph19148486",
        "source_authors": "Garncarek M. et al.",
        "source_year": 2022,
        "source_figure": "Fig 1 A-C",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Garncarek 2022")
