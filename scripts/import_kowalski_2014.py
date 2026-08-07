import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/kowalski_2014.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_days")
    
    time_pts = group["Time_days"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "Rainbow trout" in method:
        species_latin = "Oncorhynchus mykiss"
        species_common = "Rainbow trout"
        fig = "Fig 1A"
    elif "Sterlet" in method:
        species_latin = "Acipenser ruthenus"
        species_common = "Sterlet"
        fig = "Fig 1B"
    elif "Common carp" in method:
        species_latin = "Cyprinus carpio"
        species_common = "Common carp"
        fig = "Fig 1C"
    
    cat = "storage"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"kowalski_2014_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": species_latin,
        "species_common": species_common,
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "stored",
        "time_unit": "days",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.4194/1303-2712-v14_3_26",
        "source_authors": "Kowalski R.K. et al.",
        "source_year": 2014,
        "source_figure": fig,
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Kowalski 2014")
