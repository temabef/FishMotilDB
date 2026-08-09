import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/kommisrud_2020.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for (method, mot_type), group in df.groupby(["Method", "Motility_Type"]):
    group = group.sort_values("Time_days")
    
    time_pts = [int(t * 86400) for t in group["Time_days"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    exp_type = group["Experiment_Type"].iloc[0]
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"kommisrud_2020_{clean_treatment}_{mot_type}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Salmo salar",
        "species_common": "Atlantic salmon",
        "treatment_category": "control",
        "treatment_name": method,
        "motility_method": "casa",
        "sperm_state": "fresh" if "Cold" in method else "thawed",
        "experiment_type": exp_type,
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": mot_type,
        "source_doi": "10.1016/j.theriogenology.2020.04.008",
        "source_authors": "Kommisrud E.",
        "source_year": 2020,
        "source_figure": "Table 1",
        "extraction_method": "manual_transcription",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Kommisrud 2020")
