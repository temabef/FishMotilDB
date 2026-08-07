import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/kollar_2018_precise.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    time_pts = group["Time_min"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    # Method string is like "Hg2+_0_mg/L" or "Cu2+_25_mg/L"
    parts = method.split('_')
    metal = parts[0]
    treatment = " ".join(parts[1:])
    
    clean_metal = re.sub(r'[^a-zA-Z0-9]', '', metal.lower())
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', treatment.lower()).strip('_')
    
    curve_id = f"kollar_2018_{clean_metal}_{clean_treatment}"
    
    cat = "control" if "0 mg" in treatment else "pollutant"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Danio rerio",
        "species_common": "Zebrafish",
        "treatment_category": cat,
        "treatment_name": f"{metal} {treatment}",
        "motility_method": "CASA",
        "sperm_state": "fresh",
        "time_unit": "minutes",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive",
        "source_doi": "10.1007/s11356-018-1755-6",
        "source_authors": "Kollár T. et al.",
        "source_year": 2018,
        "source_figure": f"{metal} Exposure",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)

print("Updated 35 JSONs with precise WebPlotDigitizer data!")
