import sys
from pathlib import Path
import matplotlib.pyplot as plt

# Add the project root to the path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from fishmotildb.io import load_curve

def main():
    json_path = project_root / "data" / "raw" / "PMC5603289_fig4b.json"
    print(f"Loading record from: {json_path}")
    
    # Use our formal pipeline to load and validate the data
    record = load_curve(json_path)
    
    print(f"\n--- Data Validation Passed ---")
    print(f"Curve ID: {record.curve_id}")
    print(f"Treatment: {record.treatment_name}")
    print(f"Points extracted: {len(record.time_points)}")
    
    # Set up a beautiful plot
    plt.style.use('ggplot')
    fig, ax = plt.subplots(figsize=(8, 5))
    
    # Plot the curve
    ax.plot(record.time_points, record.motility_pct, marker='o', linestyle='-', color='#1f77b4', linewidth=2, markersize=8)
    
    # Add labels and title
    ax.set_title(f"{record.species_common} Sperm Motility Decline\n({record.source_doi}: {record.treatment_name})", fontsize=14, fontweight='bold')
    ax.set_xlabel(f"Time post-activation ({record.time_unit})", fontsize=12)
    ax.set_ylabel(f"Motility % ({record.motility_type})", fontsize=12)
    
    # Set axis limits
    ax.set_ylim(0, 100)
    ax.set_xlim(0, max(record.time_points) + 10)
    
    # Add a text box with metadata
    info_text = (
        f"Species: {record.species_latin}\n"
        f"State: {record.sperm_state}\n"
        f"Medium: {record.activation_medium}"
    )
    ax.text(0.95, 0.95, info_text, transform=ax.transAxes, fontsize=10,
            verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
    
    # Save the plot
    output_dir = project_root / "output"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "pilot_plot.png"
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    
    print(f"\nSuccess! Plot saved to: {output_path}")

if __name__ == "__main__":
    main()
