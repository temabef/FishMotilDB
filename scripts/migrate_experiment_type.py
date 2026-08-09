import json
import glob
from pathlib import Path

# Iterate through all JSON files in data/raw
json_files = glob.glob("data/raw/*.json")
count = 0

for file_path in json_files:
    with open(file_path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            continue
            
    if "time_points" in data and len(data["time_points"]) > 0:
        max_time = max(data["time_points"])
        
        if max_time <= 1200:
            exp_type = "activation"
        elif max_time <= 14400:
            exp_type = "toxicity_equilibration"
        else:
            exp_type = "cold_storage"
            
        data["experiment_type"] = exp_type
        
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        count += 1

print(f"Successfully added experiment_type to {count} curves.")
