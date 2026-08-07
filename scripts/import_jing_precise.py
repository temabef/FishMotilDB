import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/jing_2009_precise.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

def get_fig_and_cat(method):
    if method in ["De-ionized water", "0.3% NaCl", "HBSS 170"]:
        return "Fig 1 Activation Medium", "extender"
    elif method in ["Abdominal massage", "Dissecting with crushing", "Dissecting without crushing"]:
        return "Fig 2 Collection Method", "other"
    elif method in ["HBSS", "BSMIS"]:
        return "Fig 3 Storage Medium", "extender"
    elif "pH" in method:
        return "Fig 4 Storage pH", "other"
    return "Unknown", "other"

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time")
    time_pts = group["Time"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    time_unit = group["Time_unit"].iloc[0]
    
    fig, cat = get_fig_and_cat(method)
    
    clean_fig = re.sub(r'[^a-zA-Z0-9]', '_', fig.lower()).strip('_')
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"jing_2009_{clean_fig}_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Danio rerio",
        "species_common": "Zebrafish",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA",
        "sperm_state": "stored" if time_unit == "h" else "fresh",
        "time_unit": "minutes" if time_unit == "min" else "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive",
        "source_doi": "10.1016/j.aquaculture.2009.02.027",
        "source_authors": "Jing R. et al.",
        "source_year": 2009,
        "source_figure": fig,
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Updated {count} JSONs with precise WebPlotDigitizer data for Jing 2009!")
