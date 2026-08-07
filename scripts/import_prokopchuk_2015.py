import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/prokopchuk_2015.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Treatment"):
    # Since the input is scatter data, we aggregate it by time
    mean_group = group.groupby("Time after mixing (s)")["Motile sperm (%)"].mean().reset_index()
    mean_group = mean_group.sort_values("Time after mixing (s)")
    
    time_pts = mean_group["Time after mixing (s)"].tolist()
    mot_pts = mean_group["Motile sperm (%)"].tolist()
    
    cat = "cryoprotectant" if "DMSO" in method else "activation_media"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"prokopchuk_2015_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Acipenser ruthenus",
        "species_common": "Sterlet",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Stated high-speed video
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.1016/j.theriogenology.2015.02.011",
        "source_authors": "Prokopchuk G. et al.",
        "source_year": 2015,
        "source_figure": "Fig 2",
        "extraction_method": "raw_data", # Using raw data provided
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Prokopchuk 2015")
