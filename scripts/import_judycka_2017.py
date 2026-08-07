import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/judycka_2017.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    
    time_pts = group["Time_min"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "activation_media" # testing post-thaw maturation media
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"judycka_2017_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Oncorhynchus mykiss",
        "species_common": "Rainbow Trout",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Assuming visual CASA
        "sperm_state": "thawed",
        "time_unit": "minutes",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1016/j.ygcen.2016.06.016",
        "source_authors": "Judycka S. et al.",
        "source_year": 2017,
        "source_figure": "Fig 1A",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Judycka 2017")
