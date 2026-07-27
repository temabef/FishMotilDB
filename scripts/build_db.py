import os
import json
import glob
from pathlib import Path

def main():
    # Setup paths
    base_dir = Path(__file__).parent.parent
    raw_dir = base_dir / "data" / "raw"
    web_dir = base_dir / "web"
    
    # Ensure web directory exists
    web_dir.mkdir(parents=True, exist_ok=True)
    
    # Load all JSONs
    all_curves = []
    json_files = glob.glob(str(raw_dir / "*.json"))
    
    for file_path in json_files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Quick validation to ensure it's a valid curve
                if "curve_id" in data and "motility_pct" in data:
                    all_curves.append(data)
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            
    # Write aggregated database
    out_file = web_dir / "database.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(all_curves, f, indent=2)
        
    print(f"Successfully compiled {len(all_curves)} curves into web/database.json")

if __name__ == "__main__":
    main()
