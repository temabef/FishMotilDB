import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/borges_2026.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    time_pts = [int(t * 3600) for t in group["Time_h"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    mot_type = "progressive" if "Progressive Motility" in method else "total"
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"borges_2026_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Dicentrarchus labrax",
        "species_common": "European seabass",
        "treatment_category": "control" if "Seminal plasma" in method else "extender",
        "treatment_name": "Seminal plasma" if "Seminal plasma" in method else "NAM",
        "motility_method": "casa",
        "sperm_state": "fresh",
        "experiment_type": "cold_storage",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": mot_type,
        "source_doi": "10.1016/j.aqrep.2026.103605",
        "source_authors": "Borges L.P.",
        "source_year": 2026,
        "source_figure": "Fig 1",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Borges 2026")
