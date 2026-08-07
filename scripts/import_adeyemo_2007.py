import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/adeyemo_2007.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    time_pts = group["Time_h"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "extender" if "Control" not in method else "control"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"adeyemo_2007_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Clarias gariepinus",
        "species_common": "African catfish",
        "treatment_category": cat,
        "treatment_name": f"{method} (Cold Storage 5°C)",
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "stored",
        "time_unit": "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.4314/jasem.v11i1.46827",
        "source_authors": "Adeyemo O.K. et al.",
        "source_year": 2007,
        "source_figure": "Table 3",
        "extraction_method": "direct_from_table",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Adeyemo 2007")
