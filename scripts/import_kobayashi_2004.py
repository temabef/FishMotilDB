import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/kobayashi_2004.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    
    time_pts = group["Time_min"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "activation_media" # It's about incubation in ASP to acquire motility
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"kobayashi_2004_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Oncorhynchus mykiss",
        "species_common": "Rainbow Trout",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Assuming visual
        "sperm_state": "stored", # Testicular sperm incubated
        "time_unit": "minutes",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1023/B:EBFI.0000022904.35065.e8",
        "source_authors": "Kobayashi T. et al.",
        "source_year": 2004,
        "source_figure": "Fig 2 D-F",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Kobayashi 2004")
