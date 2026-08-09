import json
import glob
from pathlib import Path

# Iterate through all JSON files in data/raw
json_files = glob.glob("data/raw/*.json")
count = 0

for file_path in json_files:
    with open(file_path, "r") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            continue
            
    if "time_unit" in data and "time_points" in data:
        unit = data["time_unit"].lower()
        if unit == "seconds":
            continue
            
        multiplier = 1
        if unit == "minutes":
            multiplier = 60
        elif unit == "hours":
            multiplier = 3600
        elif unit == "days":
            multiplier = 86400
            
        if multiplier != 1:
            # Convert time points
            new_time_points = [t * multiplier for t in data["time_points"]]
            data["time_points"] = new_time_points
            data["time_unit"] = "seconds"
            
            with open(file_path, "w") as f:
                json.dump(data, f, indent=2)
            count += 1

print(f"Normalized {count} files to use seconds.")
