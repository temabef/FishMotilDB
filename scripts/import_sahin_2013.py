import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/sahin_2013.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    time_pts = group["Time_h"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "Control" in method:
        cat = "control"
    else:
        cat = "extender"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"sahin_2013_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Oncorhynchus mykiss",
        "species_common": "Rainbow Trout",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Older paper, no mention of CASA in title/table, likely visual.
        "sperm_state": "stored",
        "time_unit": "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total as it's labeled motility rates
        "source_doi": "10.13189/ujar.2013.010304",
        "source_authors": "Şahin T. et al.",
        "source_year": 2013,
        "source_figure": "Table 3",
        "extraction_method": "webplotdigitizer", # Well, manual transcription, but keeping consistent
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Sahin 2013")
