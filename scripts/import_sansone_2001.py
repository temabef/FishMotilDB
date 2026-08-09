import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/sansone_2001.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for (fig, treatment), group in df.groupby(["figure", "treatment"]):
    group = group.sort_values("time_value")
    
    time_pts = []
    for val, unit in zip(group["time_value"], group["time_unit"]):
        if unit == "hours":
            time_pts.append(int(val * 3600))
        elif unit == "min":
            time_pts.append(int(val * 60))
        else:
            time_pts.append(int(val))
            
    mot_pts = group["motility"].tolist()
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', treatment.lower()).strip('_')
    clean_fig = re.sub(r'[^a-zA-Z0-9]', '_', fig.lower()).strip('_')
    curve_id = f"sansone_2001_{clean_fig}_{clean_treatment}"
    
    exp_type = "activation" if fig == "Fig 1" else "cold_storage"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Dicentrarchus labrax",
        "species_common": "European seabass",
        "treatment_category": "control" if "Undiluted" in treatment or treatment == "Storage" or treatment == "Activation" else "extender",
        "treatment_name": treatment,
        "motility_method": "microscopy",
        "sperm_state": "fresh",
        "experiment_type": exp_type,
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive",
        "source_doi": "10.1016/S0044-8486(01)00776-1",
        "source_authors": "Sansone G.",
        "source_year": 2001,
        "source_figure": fig,
        "extraction_method": "manual",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Sansone 2001")
