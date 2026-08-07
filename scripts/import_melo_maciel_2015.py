import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/melo_maciel_2015.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_s")
    
    time_pts = group["Time_s"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    cat = "control" # Basic fresh semen motility
    
    if "macropomum" in method:
        latin = "Colossoma macropomum"
        common = "Tambaqui"
    elif "brachypomus" in method:
        latin = "Piaractus brachypomus"
        common = "Pirapitinga"
    else:
        latin = "Prochilodus brevis"
        common = "Brazilian bocachico"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"melo_maciel_2015_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": latin,
        "species_common": common,
        "treatment_category": cat,
        "treatment_name": "Fresh Semen",
        "motility_method": "Microscopy/Visual", # Default
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "total", # Assumed total
        "source_doi": "10.5433/1679-0359.2015v36n6p4023",
        "source_authors": "Melo-Maciel M.A.P. et al.",
        "source_year": 2015,
        "source_figure": "Table 1",
        "extraction_method": "direct_from_table",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Melo-Maciel 2015")
