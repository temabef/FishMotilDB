import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/chao_1987.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    
    # Convert minutes to seconds
    time_pts = [t * 60 for t in group["Time_min"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "activation_media" # Combined pH and salinity
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"chao_1987_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Oreochromis sp.",
        "species_common": "Red tilapia",
        "treatment_category": cat,
        "treatment_name": f"Activation at {method}",
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1111/j.1095-8649.1987.tb05737.x",
        "source_authors": "Chao N.-H. et al.",
        "source_year": 1987,
        "source_figure": "Fig 2",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Chao 1987")
