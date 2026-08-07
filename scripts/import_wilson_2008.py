import pandas as pd
import json
import os
from pathlib import Path
import re

csv_path = "data/raw/wilson_leedy_2008.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

# Map treatments to categories and figures based on our earlier visual inspection
def get_metadata(method):
    if "NaCl" in method and "Tap water" not in method and "0 mM (NaCl)" not in method:
        return "Fig 1A", "osmolality"
    elif "Sucrose" in method and "Tap water" not in method:
        return "Fig 1B", "osmolality"
    elif "Tap water (NaCl control)" in method:
        return "Fig 1A", "control"
    elif "Tap water (Sucrose control)" in method:
        return "Fig 1B", "control"
    elif "CaCl2" in method or "EGTA" in method:
        return "Fig 3A", "osmolality"
    elif "Na" in method or "K" in method or "0 mM (NaCl)" in method or "0 mM (KCl)" in method:
        return "Fig 4A", "osmolality"
    return "Unknown", "other"

for method, group in df.groupby("Method"):
    fig, cat = get_metadata(method)
    
    # Sort by time just in case
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    # Generate ID
    clean_method = re.sub(r'[^a-zA-Z0-9_]', '_', method.lower())
    clean_method = re.sub(r'_+', '_', clean_method).strip('_')
    clean_fig = fig.lower().replace(" ", "")
    curve_id = f"j_theriogenology_2008_11_006_{clean_fig}_{clean_method}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Danio rerio",
        "species_common": "Zebrafish",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA",
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive",
        "source_doi": "10.1016/j.theriogenology.2008.11.006",
        "source_authors": "Wilson-Leedy J. G. et al.",
        "source_year": 2008,
        "source_figure": fig,
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    print(f"Saved {curve_id}.json")
