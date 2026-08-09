import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/malahoua_2026.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    # Convert hours to seconds
    time_pts = [t * 3600 for t in group["Time_h"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "cryoprotectant"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"malahoua_2026_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Oreochromis niloticus",
        "species_common": "Nile tilapia",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "microscopy",
        "sperm_state": "fresh",
        "experiment_type": "toxicity_equilibration",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.36347/sajb.2026.v14i01.007",
        "source_authors": "Malahoua K.V.P.",
        "source_year": 2026,
        "source_figure": "Table 2",
        "extraction_method": "manual_transcription",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Malahoua 2026")
