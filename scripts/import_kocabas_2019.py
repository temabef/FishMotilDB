import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/kocabas_2019.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for (species, method), group in df.groupby(["Species", "Method"]):
    group = group.sort_values("Time_days")
    
    time_pts = group["Time_days"].tolist()
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    if "Control" in method or "Fresh" in method:
        cat = "control"
    else:
        cat = "extender"
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    
    if species == "O. mykiss":
        sp_latin = "Oncorhynchus mykiss"
        sp_com = "Rainbow Trout"
        prefix = "o_mykiss"
    else:
        sp_latin = "Salvelinus fontinalis"
        sp_com = "Brook Trout"
        prefix = "s_fontinalis"
        
    curve_id = f"kocabas_2019_{prefix}_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": sp_latin,
        "species_common": sp_com,
        "treatment_category": cat,
        "treatment_name": method,
        "motility_method": "Microscopy/Visual", # Assuming visual unless stated
        "sperm_state": "stored",
        "time_unit": "days",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": "progressive", # The table says "percentages of progressive motility"
        "source_doi": "10.1080/19396368.2019.1566414",
        "source_authors": "Kocabas M. et al.",
        "source_year": 2019,
        "source_figure": "Table 2 and 4",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Kocabas 2019")
