import json
from pathlib import Path
import os

raw_dir = Path("data/raw")

count = 0
for filepath in raw_dir.glob("unknown_cryo_carp_*.json"):
    with open(filepath, "r") as f:
        data = json.load(f)
        
    old_id = data["curve_id"]
    new_id = old_id.replace("unknown_cryo", "bernath_2016")
    
    data["curve_id"] = new_id
    data["source_doi"] = "10.1016/j.ygcen.2016.08.013"
    data["source_authors"] = "Bernáth G. et al."
    data["source_year"] = 2016
    
    new_filepath = raw_dir / f"{new_id}.json"
    
    with open(new_filepath, "w") as f:
        json.dump(data, f, indent=2)
        
    os.remove(filepath)
    count += 1

print(f"Updated {count} curves with Bernath 2016 metadata")
