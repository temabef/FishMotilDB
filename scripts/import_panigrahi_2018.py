import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/panigrahi_2018.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "activation_media" # Microfluidic activation modes
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"panigrahi_2018_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Danio rerio",
        "species_common": "Zebrafish",
        "treatment_category": cat,
        "treatment_name": f"{method} (Microfluidic Activation)",
        "motility_method": "CASA",
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1038/s41598-018-22563-8",
        "source_authors": "Panigrahi B. et al.",
        "source_year": 2018,
        "source_figure": "Fig 3",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Panigrahi 2018")
