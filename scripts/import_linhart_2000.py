import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/linhart_2000.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "Fresh" in method:
        cat = "control"
        sperm_state = "fresh"
    else:
        cat = "cryopreservation"
        sperm_state = "thawed"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"linhart_2000_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Cyprinus carpio",
        "species_common": "Common Carp",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Early 2000s, mentions video frames and image analysis, essentially early CASA or manual tracking, but I'll use CASA since it mentions video image analysis. Wait, actually it says "evaluated... from video frames using image analysis". Let's put CASA.
        "sperm_state": sperm_state,
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total as progressive isn't specified
        "source_doi": "10.1006/cryo.2000.2284",
        "source_authors": "Linhart O. et al.",
        "source_year": 2000,
        "source_figure": "Fig 2",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    # Update to CASA based on description
    data["motility_method"] = "CASA"
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Linhart 2000")
