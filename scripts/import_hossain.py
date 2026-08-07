import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/hossain_2026.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

def parse_time(val):
    if val == "Immediate":
        return 1.0
    # e.g., "1 Hour", "12 Hours"
    return float(val.split(" ")[0])

def get_fig_for_method(method):
    if method.startswith("G"):
        return "Fig 1 Extender Screening"
    elif method.startswith("E") or "Con" in method:
        # Check if it's the A/B/C/D ones... wait, E21 etc. are Fig 2, A/B/C/D are Fig 3
        if method in ["A", "B", "C", "D"]:
            return "Fig 3 Delayed Addition"
        return "Fig 2 Extender Optimization"
    return "Unknown"

count = 0
for method, group in df.groupby("Method"):
    # Apply parse_time to create a numeric column
    group["Time_numeric"] = group["Time_Storage_Period"].apply(parse_time)
    group = group.sort_values("Time_numeric")
    
    time_pts = group["Time_numeric"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    fig = get_fig_for_method(method)
    
    cat = "control" if "Con" in method else "extender"
    
    clean_fig = re.sub(r'[^a-zA-Z0-9]', '_', fig.lower()).strip('_')
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"hossain_2026_{clean_fig}_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Danio rerio",
        "species_common": "Zebrafish",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA",
        "sperm_state": "stored",
        "time_unit": "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive",
        "source_doi": "10.1016/j.anireprosci.2026.108254",
        "source_authors": "Hossain M. S. et al.",
        "source_year": 2026,
        "source_figure": fig,
        "extraction_method": "raw_data",
        "curator": "Saheed Kolawole",
        "quality_flag": "verified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Hossain 2026")
