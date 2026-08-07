import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/shaliutina_2013.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "gueldenstaedtii" in method:
        species_latin = "Acipenser gueldenstaedtii"
        species_common = "Russian sturgeon"
        fig = "Fig 1A"
    else:
        species_latin = "Acipenser baerii"
        species_common = "Siberian sturgeon"
        fig = "Fig 1B"
        
    cat = "storage" if "day" in method else "control"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"shaliutina_2013_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": species_latin,
        "species_common": species_common,
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "stored" if "day" in method else "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1016/j.anireprosci.2013.03.006",
        "source_authors": "Shaliutina A. et al.",
        "source_year": 2013,
        "source_figure": fig,
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Shaliutina 2013")
