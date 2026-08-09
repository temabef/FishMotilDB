import pandas as pd
import json
from pathlib import Path

csv_path = "data/raw/alavi_2021.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

time_pts = df["Time_s"].tolist()
mot_pts = df["Motility_Percent"].tolist()

curve_id = "alavi_2021_seawater_activation"

data = {
    "curve_id": curve_id,
    "species_latin": "Gadus morhua",
    "species_common": "Atlantic cod",
    "treatment_category": "control",
    "treatment_name": "Seawater Activation",
    "motility_method": "microscopy",
    "sperm_state": "fresh",
    "experiment_type": "activation",
    "time_unit": "seconds",
    "time_points": time_pts,
    "motility_pct": mot_pts,
    "motility_type": "total",
    "source_doi": "10.1007/s10695-020-00915-4",
    "source_authors": "Alavi S.M.H.",
    "source_year": 2021,
    "source_figure": "Fig 1a",
    "extraction_method": "webplotdigitizer",
    "curator": "Saheed Kolawole",
    "quality_flag": "unverified"
}

out_file = out_dir / f"{curve_id}.json"
with open(out_file, "w") as f:
    json.dump(data, f, indent=2)

print(f"Imported 1 curve from Alavi 2021")
