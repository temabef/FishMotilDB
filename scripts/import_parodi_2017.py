import pandas as pd
import json
from pathlib import Path

csv_path = "data/raw/parodi_2017.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

time_pts = [int(t * 86400) for t in df["Time_days"].tolist()]
mot_pts = df["Percent_Motile_Cells"].tolist()

curve_id = "parodi_2017_salmon_sperm"

data = {
    "curve_id": curve_id,
    "species_latin": "Salmo salar",
    "species_common": "Atlantic salmon",
    "treatment_category": "control",
    "treatment_name": "Storage (Normalized)",
    "motility_method": "microscopy",
    "sperm_state": "fresh",
    "experiment_type": "cold_storage",
    "time_unit": "seconds",
    "time_points": time_pts,
    "motility_pct": mot_pts,
    "motility_type": "total",
    "source_doi": "10.1111/jfb.13245",
    "source_authors": "Parodi J.",
    "source_year": 2017,
    "source_figure": "Fig 1c",
    "extraction_method": "webplotdigitizer",
    "curator": "Saheed Kolawole",
    "quality_flag": "unverified"
}

out_file = out_dir / f"{curve_id}.json"
with open(out_file, "w") as f:
    json.dump(data, f, indent=2)

print(f"Imported 1 curve from Parodi 2017")
