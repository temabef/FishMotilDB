import pandas as pd
import json
from pathlib import Path

csv_path = "data/raw/lahnsteiner_2012.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

time_pts = [int(t * 60) for t in df["Time_min"].tolist()]
mot_pts = df["Percent_Motile_Cells"].tolist()

curve_id = "lahnsteiner_2012_control"

data = {
    "curve_id": curve_id,
    "species_latin": "Sparus aurata",
    "species_common": "Gilthead seabream",
    "treatment_category": "control",
    "treatment_name": "Seawater Activation",
    "motility_method": "casa",
    "sperm_state": "fresh",
    "experiment_type": "activation",
    "time_unit": "seconds",
    "time_points": time_pts,
    "motility_pct": mot_pts,
    "motility_type": "total",
    "source_doi": "10.1016/j.aquaculture.2012.09.034",
    "source_authors": "Lahnsteiner F.",
    "source_year": 2012,
    "source_figure": "Fig 1b",
    "extraction_method": "webplotdigitizer",
    "curator": "Saheed Kolawole",
    "quality_flag": "unverified"
}

out_file = out_dir / f"{curve_id}.json"
with open(out_file, "w") as f:
    json.dump(data, f, indent=2)

print(f"Imported 1 curve from Lahnsteiner 2012")
