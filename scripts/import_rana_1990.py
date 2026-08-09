import pandas as pd
import json
from pathlib import Path

csv_path = "data/raw/rana_1990.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    
    # Convert minutes to seconds
    time_pts = [int(t * 60) for t in group["Time_min"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    curve_id = f"rana_1990_diluent_{method.lower()}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Oreochromis niloticus",
        "species_common": "Nile tilapia",
        "treatment_category": "extender", # diluents are extenders
        "treatment_name": f"Diluent {method}",
        "motility_method": "microscopy",
        "sperm_state": "fresh",
        "experiment_type": "toxicity_equilibration",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.1111/j.1365-2109.1990.tb00379.x",
        "source_authors": "Rana K.J.",
        "source_year": 1990,
        "source_figure": "Table 2",
        "extraction_method": "manual_transcription",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Rana 1990")
