import pandas as pd
import json
from pathlib import Path
import re

out_dir = Path("data/raw")

def import_csv(csv_path, time_col, time_unit, cat, state, fig):
    df = pd.read_csv(csv_path)
    count = 0
    for method, group in df.groupby("Method"):
        group = group.sort_values(time_col)
        
        time_pts = group[time_col].tolist()
        mot_pts = group["Percent_Motile_Cells"].tolist()
            
        clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
        curve_id = f"merino_2024_{clean_treatment}_{time_unit}"
        
        data = {
            "curve_id": curve_id,
            "species_latin": "Salmo salar",
            "species_common": "Atlantic Salmon",
            "treatment_category": cat,
            "treatment_name": method,
            "motility_method": "CASA",
            "sperm_state": state,
            "time_unit": time_unit,
            "time_points": time_pts,
            "motility_pct": mot_pts,
            "motility_type": "progressive", 
            "source_doi": "10.1016/j.theriogenology.2024.02.008",
            "source_authors": "Merino O. et al.",
            "source_year": 2024,
            "source_figure": fig,
            "extraction_method": "webplotdigitizer",
            "curator": "Saheed Kolawole",
            "quality_flag": "unverified"
        }
        
        out_file = out_dir / f"{curve_id}.json"
        with open(out_file, "w") as f:
            json.dump(data, f, indent=2)
        count += 1
    return count

total = 0
total += import_csv("data/raw/merino_2024_fig1.csv", "Time_days", "days", "control", "stored", "Fig 1f")
total += import_csv("data/raw/merino_2024_fig2.csv", "Time_s", "seconds", "temperature", "fresh", "Fig 2a")

print(f"Imported {total} curves from Merino 2024")
