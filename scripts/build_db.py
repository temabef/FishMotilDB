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
                    time_pts = data.get("time_points", [])
                    mot_pts = data.get("motility_pct", [])
                    
                    if len(time_pts) == len(mot_pts) and len(time_pts) > 0:
                        m_max = max(mot_pts)
                        data["m_max"] = m_max
                        
                        # Calculate t_half (first time motility drops below m_max/2)
                        t_half = None
                        target_mot = m_max / 2.0
                        for i in range(len(mot_pts) - 1):
                            if mot_pts[i] >= target_mot and mot_pts[i+1] <= target_mot:
                                # Linear interpolation
                                if mot_pts[i] == mot_pts[i+1]:
                                    t_half = time_pts[i]
                                else:
                                    slope = (time_pts[i+1] - time_pts[i]) / (mot_pts[i+1] - mot_pts[i])
                                    t_half = time_pts[i] + slope * (target_mot - mot_pts[i])
                                break
                        
                        # Fallback if it never drops below half
                        if t_half is None and mot_pts[-1] <= target_mot:
                            t_half = time_pts[-1]
                        
                        data["t_half"] = round(t_half, 2) if t_half is not None else None
                        
                        # Calculate t_end (first time motility hits 0, or last point)
                        t_end = time_pts[-1]
                        for i in range(len(mot_pts)):
                            if mot_pts[i] <= 0:
                                t_end = time_pts[i]
                                break
                        data["t_end"] = t_end
                        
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
