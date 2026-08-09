import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/herranz_jusdado_2019.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for (figure, curve), group in df.groupby(["Figure", "Curve"]):
    group = group.sort_values("Time_h")
    
    time_pts = [int(t * 3600) for t in group["Time_h"].tolist()]
    mot_pts = group["Motility_percent"].tolist()
    
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', curve.lower()).strip('_')
    clean_figure = re.sub(r'[^a-zA-Z0-9]', '_', figure.lower()).strip('_')
    curve_id = f"herranz_jusdado_2019_{clean_figure}_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Anguilla anguilla",
        "species_common": "European eel",
        "treatment_category": "control" if "stirring" not in curve else "extender",
        "treatment_name": f"{figure} - {curve}",
        "motility_method": "casa",
        "sperm_state": "fresh",
        "experiment_type": "cold_storage",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total",
        "source_doi": "10.1016/j.aquaculture.2019.03.019",
        "source_authors": "Herranz-Jusdado J.G.",
        "source_year": 2019,
        "source_figure": figure,
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Herranz-Jusdado 2019")
