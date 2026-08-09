import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/groison_2010.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for (fig, treatment), group in df.groupby(["figure_id", "treatment"]):
    group = group.sort_values("time_value")
    
    time_pts = []
    for val, unit in zip(group["time_value"], group["time_unit"]):
        if unit == "hours":
            time_pts.append(int(val * 3600))
        else:
            time_pts.append(int(val))
            
    mot_pts = group["percent_sperm_motile"].tolist()
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', treatment.lower()).strip('_')
    curve_id = f"groison_2010_{fig}_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Merluccius merluccius",
        "species_common": "European hake",
        "treatment_category": "control" if "100 SW" in treatment or "Cold Storage" in treatment else "extender",
        "treatment_name": treatment,
        "motility_method": "microscopy",
        "sperm_state": "fresh",
        "experiment_type": fig,
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.1016/j.aquaculture.2010.01.026",
        "source_authors": "Groison A.L.",
        "source_year": 2010,
        "source_figure": "Fig 1" if fig == "activation" else "Fig 2",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Groison 2010")
