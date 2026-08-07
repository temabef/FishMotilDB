import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/cosson_2000.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "Paddlefish" in method:
        species_latin = "Polyodon spathula"
        species_common = "Paddlefish"
        fig = "Fig 3a"
    elif "Shovelnose Sturgeon" in method:
        species_latin = "Scaphirhynchus platorynchus"
        species_common = "Shovelnose Sturgeon"
        fig = "Fig 3b"
    else:
        species_latin = "Unknown"
        species_common = "Unknown"
        fig = "Unknown"
        
    cat = "activation_media" 
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"cosson_2000_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": species_latin,
        "species_common": species_common,
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Stated analysis of parameters, assume visual estimation for motility%
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1111/j.1095-8649.2000.tb02148.x",
        "source_authors": "Cosson J. et al.",
        "source_year": 2000,
        "source_figure": fig,
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Cosson 2000")
