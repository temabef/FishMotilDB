import pandas as pd
import json
from pathlib import Path

csv_path = "data/raw/rideout_2004.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

time_pts = [int(t * 60) for t in df["Time_min"].tolist()]
mot_pts = df["Percent_Motile_Cells"].tolist()

curve_id = "rideout_2004_haddock_population"

data = {
    "curve_id": curve_id,
    "species_latin": "Melanogrammus aeglefinus",
    "species_common": "Haddock",
    "treatment_category": "control",
    "treatment_name": "Seawater Activation",
    "motility_method": "microscopy",
    "sperm_state": "fresh",
    "experiment_type": "activation",
    "time_unit": "seconds",
    "time_points": time_pts,
    "motility_pct": mot_pts,
    "motility_type": "total",
    "source_doi": "10.1111/j.1095-8649.2004.00451.x",
    "source_authors": "Rideout R.M.",
    "source_year": 2004,
    "source_figure": "Fig 5",
    "extraction_method": "webplotdigitizer",
    "curator": "Saheed Kolawole",
    "quality_flag": "unverified"
}

out_file = out_dir / f"{curve_id}.json"
with open(out_file, "w") as f:
    json.dump(data, f, indent=2)

print(f"Imported 1 curve from Rideout 2004")
