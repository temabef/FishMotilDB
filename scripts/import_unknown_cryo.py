import json
from pathlib import Path
import re

out_dir = Path("data/raw")

# 1. Toxicity / Equilibration Curve (Fig 1A)
csv1 = """Time_min,Method,Percent_Motile_Cells
0,Equilibration (10% Methanol + Grayling),85.7
30,Equilibration (10% Methanol + Grayling),83.9
60,Equilibration (10% Methanol + Grayling),79.2"""

# 2. Post-Activation Decay Curves (Fig 5A Line Graph)
csv2 = """Time_s,Method,Percent_Motile_Cells
10,Cyprinid Activating Solution,50.0
20,Cyprinid Activating Solution,50.7
30,Cyprinid Activating Solution,47.3
60,Cyprinid Activating Solution,28.1
90,Cyprinid Activating Solution,24.7
120,Cyprinid Activating Solution,19.9
10,Distilled Water,54.8
20,Distilled Water,50.0
30,Distilled Water,34.9
60,Distilled Water,4.8
90,Distilled Water,0.0
120,Distilled Water,0.0"""

# 3. Short-Term Post-Thaw Longevity Curve (Fig 6A)
csv3 = """Time_min,Method,Percent_Motile_Cells
0,Short-Term Post-Thaw,56.3
15,Short-Term Post-Thaw,51.5
30,Short-Term Post-Thaw,50.3
45,Short-Term Post-Thaw,47.9
60,Short-Term Post-Thaw,45.5"""

# 4. Long-Term Post-Thaw Longevity Curve (Fig 6B)
csv4 = """Time_h,Method,Percent_Motile_Cells
0,Long-Term Post-Thaw,55.7
2,Long-Term Post-Thaw,55.7
4,Long-Term Post-Thaw,49.1
6,Long-Term Post-Thaw,47.9"""

datasets = [
    (csv1, "minutes", "Fig 1A"),
    (csv2, "seconds", "Fig 5A"),
    (csv3, "minutes", "Fig 6A"),
    (csv4, "hours", "Fig 6B")
]

count = 0
for csv_data, time_unit, fig in datasets:
    lines = csv_data.strip().split('\n')
    header = lines[0]
    data_lines = lines[1:]
    
    # Group by method
    methods = {}
    for line in data_lines:
        time_val, method, mot = line.split(',')
        if method not in methods:
            methods[method] = {'times': [], 'mots': []}
        methods[method]['times'].append(float(time_val))
        methods[method]['mots'].append(float(mot))
        
    for method, points in methods.items():
        cat = "cryopreservation"
            
        clean_treatment = re.sub(r'[^a-zA-Z0-9]', '_', method.lower()).strip('_')
        curve_id = f"unknown_cryo_carp_{time_unit}_{clean_treatment}"
        
        data = {
            "curve_id": curve_id,
            "species_latin": "Cyprinus carpio",
            "species_common": "Common Carp",
            "treatment_category": cat,
            "treatment_name": method,
            "motility_method": "CASA",
            "sperm_state": "thawed" if "Thaw" in method else ("equilibrated" if "Equil" in method else "activated"),
            "time_unit": time_unit,
            "time_points": points['times'],
            "motility_pct": points['mots'],
            "motility_type": "progressive",
            "source_doi": "UNKNOWN (Needs Citation)",
            "source_authors": "Unknown",
            "source_year": 2026,
            "source_figure": fig,
            "extraction_method": "webplotdigitizer",
            "curator": "Saheed Kolawole",
            "quality_flag": "unverified"
        }
        
        out_file = out_dir / f"{curve_id}.json"
        with open(out_file, "w") as f:
            json.dump(data, f, indent=2)
        count += 1

print(f"Imported {count} curves from unknown cryo paper")
