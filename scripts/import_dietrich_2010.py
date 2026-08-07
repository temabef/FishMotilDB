import pandas as pd
import json
from pathlib import Path
import re

out_dir = Path("data/raw")

def process_file(csv_path, ion_type):
    df = pd.read_csv(csv_path)
    count = 0
    for method, group in df.groupby("Method"):
        group = group.sort_values("Time_h")
        
        time_pts = group["Time_h"].tolist()
        mot_pts = group["Percent_Motile_Cells"].tolist()
        
        if "Control" in method:
            cat = "control"
        else:
            cat = "toxin"
            
        clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
        curve_id = f"dietrich_2010_{ion_type}_{clean_treatment}"
        
        data = {
            "curve_id": curve_id,
            "species_latin": "Oncorhynchus mykiss",
            "species_common": "Rainbow Trout",
            "treatment_category": cat,
            "treatment_name": method,
            "motility_method": "CASA",
            "sperm_state": "stored",
            "time_unit": "hours",
            "time_points": time_pts,
            "motility_pct": mot_pts,
            "motility_type": "total", # Assumed total as it's labeled MOT (%)
            "source_doi": "10.1016/j.aquatox.2009.12.010",
            "source_authors": "Dietrich G.J. et al.",
            "source_year": 2010,
            "source_figure": "Fig 1" if ion_type == "hg" else "Fig 2",
            "extraction_method": "webplotdigitizer",
            "curator": "Saheed Kolawole",
            "quality_flag": "unverified"
        }
        
        out_file = out_dir / f"{curve_id}.json"
        with open(out_file, "w") as f:
            json.dump(data, f, indent=2)
        count += 1
    return count

total = process_file("data/raw/dietrich_2010_hg.csv", "hg")
total += process_file("data/raw/dietrich_2010_cd.csv", "cd")
print(f"Imported {total} curves from Dietrich 2010")
