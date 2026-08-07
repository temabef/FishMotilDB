import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/ravinder_1997.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

def get_fig_and_cat(method):
    if "(a) 5" in method:
        fig = "Fig 1a 5C Storage"
    elif "(b) 2" in method:
        fig = "Fig 1b 2C Storage"
    else:
        fig = "Fig 1c 22C Storage"
        
    if "Control" in method:
        cat = "control"
    else:
        cat = "extender"
    return fig, cat

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_h")
    
    time_pts = group["Time_h"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    fig, cat = get_fig_and_cat(method)
    
    clean_fig = re.sub(r'[^a-zA-Z0-9]', '_', fig.lower()).strip('_')
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"ravinder_1997_{clean_fig}_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Cyprinus carpio",
        "species_common": "Common Carp",
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "CASA",
        "sperm_state": "stored",
        "time_unit": "hours",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive",
        "source_doi": "unknown",
        "source_authors": "Ravinder K. et al.",
        "source_year": 1997,
        "source_figure": fig,
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Ravinder 1997")
