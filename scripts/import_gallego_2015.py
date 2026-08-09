import pandas as pd
import json
from pathlib import Path

csv_path = "data/raw/gallego_2015.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

time_pts = [int(t) for t in df["Time_s"].tolist()]
mot_pts = df["Percent_Motile_Cells"].tolist()

curve_id = "gallego_2015_eel"

data = {
    "curve_id": curve_id,
    "species_latin": "Anguillidae",
    "species_common": "Eel",
    "treatment_category": "control",
    "treatment_name": "Activation",
    "motility_method": "casa",
    "sperm_state": "fresh",
    "experiment_type": "activation",
    "time_unit": "seconds",
    "time_points": time_pts,
    "motility_pct": mot_pts,
    "motility_type": "total",
    "source_doi": "10.1071/RD13198",
    "source_authors": "Gallego V.",
    "source_year": 2015,
    "source_figure": "Fig 1a",
    "extraction_method": "webplotdigitizer",
    "curator": "Saheed Kolawole",
    "quality_flag": "unverified"
}

out_file = out_dir / f"{curve_id}.json"
with open(out_file, "w") as f:
    json.dump(data, f, indent=2)

print(f"Imported 1 curve from Gallego 2015")
