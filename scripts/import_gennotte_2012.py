import pandas as pd
import json
from pathlib import Path
import re

csv_path = "data/raw/gennotte_2012.csv"
out_dir = Path("data/raw")

df = pd.read_csv(csv_path)

count = 0
for method, group in df.groupby("Method"):
    group = group.sort_values("Time_min")
    
    # Convert minutes to seconds
    time_pts = [t * 60 for t in group["Time_min"].tolist()]
    mot_pts = group["Percent_Motile_Cells"].tolist()
    
    # Parse method for motility type and genotype
    parts = method.split(" - ")
    mot_type_code = parts[0].strip()
    genotype = parts[1].strip()
    
    motility_type = "total" if mot_type_code == "TM" else "progressive"
    cat = "phenotype" # Sexual genotype variation
        
    clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
    curve_id = f"gennotte_2012_{clean_treatment}"
    
    data = {
        "curve_id": curve_id,
        "species_latin": "Oreochromis niloticus",
        "species_common": "Nile tilapia",
        "treatment_category": cat,
        "treatment_name": f"Genotype {genotype} ({motility_type} motility)",
        "motility_method": "CASA",
        "sperm_state": "fresh",
        "time_unit": "seconds",
        "time_points": time_pts,
        "motility_pct": mot_pts,
        "motility_type": motility_type,
        "source_doi": "10.1016/j.theriogenology.2012.02.002",
        "source_authors": "Gennotte V. et al.",
        "source_year": 2012,
        "source_figure": "Fig 1",
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified"
    }
    
    out_file = out_dir / f"{curve_id}.json"
    with open(out_file, "w") as f:
        json.dump(data, f, indent=2)
    count += 1

print(f"Imported {count} curves from Gennotte 2012")
