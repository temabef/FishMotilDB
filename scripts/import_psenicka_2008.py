import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/psenicka_2008.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "baerii" in method.lower():
        species_latin = "Acipenser baerii"
        species_common = "Siberian sturgeon"
    else:
        species_latin = "Acipenser ruthenus"
        species_common = "Sterlet"
        
    cat = "control" # Basic comparison between two species
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"psenicka_2008_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": species_latin,
        "species_common": species_common,
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1111/j.1439-0426.2008.01139.x",
        "source_authors": "Psenicka M. et al.",
        "source_year": 2008,
        "source_figure": "Fig 5a",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Psenicka 2008")
