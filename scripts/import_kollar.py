import json
import os
from pathlib import Path
import re

out_dir = Path("data/raw")
out_dir.mkdir(exist_ok=True, parents=True)

data = {
    "Hg2+": {
        "0 mg/L": [67, 66, 64, 62, 60, 56, 54, 48],
        "0.5 mg/L": [66, 65, 62, 59, 58, 48, 44, 42],
        "1 mg/L": [63, 62, 60, 56, 56, 45, 43, 41],
        "2.5 mg/L": [38, 17, 7, 3, 2, 0, 0, 0],
        "5 mg/L": [2, 0, 0, 0, 0, 0, 0, 0]
    },
    "Cu2+": {
        "0 mg/L": [72, 70, 69, 68, 64, 62, 58, 56],
        "1 mg/L": [63, 56, 55, 52, 50, 48, 44, 42],
        "5 mg/L": [62, 54, 50, 48, 46, 42, 38, 34],
        "25 mg/L": [62, 50, 44, 38, 24, 12, 6, 2],
        "50 mg/L": [60, 42, 30, 12, 4, 1, 0, 0]
    },
    "Cd2+": {
        "0 mg/L": [75, 75, 74, 71, 67, 64, 60, 58],
        "1 mg/L": [75, 74, 74, 70, 66, 63, 60, 57],
        "5 mg/L": [74, 72, 69, 66, 60, 56, 52, 44],
        "25 mg/L": [70, 64, 57, 43, 28, 18, 10, 6],
        "50 mg/L": [71, 57, 36, 18, 8, 3, 1, 0]
    },
    "As3+": {
        "0 mg/L": [76, 74, 71, 69, 65, 62, 59, 56],
        "50 mg/L": [72, 63, 47, 33, 19, 12, 8, 4],
        "100 mg/L": [65, 43, 26, 12, 6, 2, 1, 0],
        "150 mg/L": [58, 32, 16, 8, 2, 1, 0, 0],
        "200 mg/L": [50, 27, 10, 4, 1, 0, 0, 0]
    },
    "Cr3+": {
        "0 mg/L": [78, 78, 76, 75, 73, 71, 68, 64],
        "50 mg/L": [74, 73, 69, 70, 67, 65, 66, 63],
        "100 mg/L": [51, 44, 42, 41, 39, 36, 37, 38],
        "150 mg/L": [37, 26, 20, 21, 16, 20, 17, 15],
        "200 mg/L": [1, 0, 0, 0, 0, 0, 0, 0]
    },
    "Zn2+": {
        "0 mg/L": [76, 75, 75, 74, 72, 70, 68, 64],
        "50 mg/L": [78, 77, 76, 70, 64, 55, 46, 33],
        "100 mg/L": [75, 72, 70, 64, 55, 42, 28, 18],
        "150 mg/L": [73, 69, 66, 51, 38, 30, 19, 10],
        "200 mg/L": [72, 68, 65, 52, 36, 22, 12, 6]
    },
    "Ni2+": {
        "0 mg/L": [70, 70, 66, 66, 63, 60, 58, 55],
        "600 mg/L": [58, 54, 50, 44, 38, 36, 30, 26],
        "800 mg/L": [45, 40, 31, 28, 24, 20, 17, 16],
        "1000 mg/L": [28, 24, 17, 16, 14, 12, 10, 8],
        "1200 mg/L": [17, 16, 12, 11, 9, 8, 6, 5]
    }
}

time_points = [30.0, 60.0, 90.0, 120.0, 150.0, 180.0, 210.0, 240.0]

for metal, treatments in data.items():
    for treatment, motilities in treatments.items():
        clean_metal = re.sub(r'[^a-zA-Z0-9]', '', metal.lower())
        clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', treatment.lower()).strip('_')
        curve_id = f"kollar_2018_{clean_metal}_{clean_treatment}"
        
        # If treatment is 0 mg/L, it's a control
        cat = "control" if "0 mg" in treatment else "pollutant"
        
        json_data = {
            "curve_id": curve_id,
            "species_latin": "Danio rerio",
            "species_common": "Zebrafish",
            "treatment_category": cat,
            "treatment_name": f"{metal} {treatment}",
            "motility_method": "CASA",
            "sperm_state": "fresh",
            "time_unit": "minutes",
            "time_points": time_points,
            "motility_pct": motilities,
            "motility_type": "progressive",
            "source_doi": "10.1007/s11356-018-1755-6",
            "source_authors": "Kollár T. et al.",
            "source_year": 2018,
            "source_figure": f"{metal} Exposure",
            "extraction_method": "ai_visual_estimate",
            "curator": "Antigravity AI",
            "quality_flag": "unverified"
        }
        
        with open(out_dir / f"{curve_id}.json", "w") as f:
            json.dump(json_data, f, indent=2)
            
print(f"Generated 35 curve JSONs for Kollar 2018")
