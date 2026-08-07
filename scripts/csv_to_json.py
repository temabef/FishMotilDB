#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
"""
csv_to_json.py — Convert WebPlotDigitizer CSV exports to FishMotilDB JSON records.

Usage:
    python scripts/csv_to_json.py Fig4b_Manual.csv --paper "Scherr 2015"
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from fishmotildb.io import validate_curve

# ── Valid enum values (from schema) ──────────────────────────────────

VALID_CATEGORIES = ["control", "antioxidant", "cryoprotectant", "pollutant", "osmolality", "extender", "disease_model", "other"]
VALID_STATES = ["fresh", "cryopreserved", "post-thaw"]
VALID_MOTILITY = ["total", "progressive", "rapid"]
VALID_METHODS = ["CASA", "visual"]
VALID_EXTRACTION = ["webplotdigitizer", "tabular", "author_provided"]
VALID_QUALITY = ["verified", "unverified", "low_confidence"]


def read_wpd_csv(csv_path: str) -> tuple[list[float], list[float]]:
    times = []
    motilities = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            if len(row) >= 2:
                try:
                    t = float(row[0].strip())
                    m = float(row[1].strip())
                    times.append(round(max(0.0, t), 2))
                    motilities.append(round(m, 2))
                except ValueError:
                    continue
    return times, motilities


def make_curve_id(doi: str, figure: str, treatment: str) -> str:
    doi_part = doi.split("/")[-1].replace(".", "_").replace("-", "_").lower()
    fig_part = re.sub(r"[^a-z0-9]", "", figure.lower())
    treat_part = re.sub(r"[^a-z0-9]", "_", treatment.lower())[:20]
    curve_id = f"{doi_part}_{fig_part}_{treat_part}"
    curve_id = re.sub(r"[^a-z0-9_]", "", curve_id)
    return curve_id


def lookup_paper_metadata(hint: str) -> dict:
    """Look up paper by DOI or text hint in the metadata."""
    results_path = PROJECT_ROOT / "tmp" / "metadata" / "epmc_refined_results.csv"
    if not results_path.exists():
        return {}
    
    hint_keywords = hint.lower().split()
    with open(results_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            doi = row.get("doi", "").lower()
            authors = row.get("authors", "").lower()
            year = row.get("year", "")
            title = row.get("title", "").lower()
            
            search_text = f"{doi} {authors} {year} {title}"
            
            # Match if ALL keywords from the hint are found anywhere in the text
            if all(kw in search_text for kw in hint_keywords):
                return {
                    "doi": row.get("doi", ""),
                    "title": row.get("title", ""),
                    "authors": row.get("authors", ""),
                    "year": row.get("year", "")
                }
    return {}


def parse_filename(filepath: Path) -> tuple[str, str]:
    """Parse Fig4b_ManualActivation.csv into ('Fig4b', 'ManualActivation')"""
    stem = filepath.stem
    # Split by underscore or hyphen
    parts = re.split(r'[_-]', stem)
    if len(parts) >= 2:
        return parts[0], " ".join(parts[1:])
    return "", stem


def interactive_prompt(field: str, options: list[str] | None = None, default: str = "") -> str:
    if options:
        print(f"\n  Options: {', '.join(options)}")
    
    prompt_text = f"  {field}"
    if default:
        prompt_text += f" [{default}]"
    prompt_text += ": "
    
    value = input(prompt_text).strip()
    if not value and default:
        value = default
    
    if options and value not in options:
        print(f"  ⚠️  Invalid value. Must be one of: {', '.join(options)}")
        return interactive_prompt(field, options, default)
    
    return value


def main():
    parser = argparse.ArgumentParser(description="Convert WebPlotDigitizer CSV to FishMotilDB JSON")
    parser.add_argument("csv_file", help="Path to the WebPlotDigitizer CSV export")
    parser.add_argument("--paper", help="Search hint for paper (e.g., 'Scherr 2015' or DOI)")
    parser.add_argument("--doi", help="Source DOI")
    parser.add_argument("--figure", help="Figure reference")
    parser.add_argument("--treatment", help="Treatment name")
    parser.add_argument("--category", choices=VALID_CATEGORIES, default="control")
    parser.add_argument("--time-unit", choices=["seconds", "minutes", "hours", "days"], default="seconds",
                        help="Unit of time for the x-axis (default: seconds)")
    parser.add_argument("--interactive", "-i", action="store_true", help="Prompt for fields")
    args = parser.parse_args()
    
    csv_path = Path(args.csv_file)
    if not csv_path.exists():
        print(f"❌ File not found: {csv_path}")
        sys.exit(1)
        
    times, motilities = read_wpd_csv(csv_path)
    print(f"\n📊 Read {len(times)} data points from {csv_path.name}")
    
    # ── Auto-Fill Logic ──────────────────────────────────────────────
    auto_doi = args.doi or ""
    auto_figure = args.figure or ""
    auto_treatment = args.treatment or ""
    auto_authors = ""
    auto_year = None
    
    # Try looking up the paper if a hint is provided
    if args.paper:
        meta = lookup_paper_metadata(args.paper)
        if meta:
            print(f"🔍 Found Paper: {meta['title'][:60]}... (DOI: {meta['doi']})")
            auto_doi = meta["doi"]
            auto_authors = meta["authors"]
            try:
                auto_year = int(meta["year"])
            except ValueError:
                pass
        else:
            print(f"⚠️ Could not find paper matching '{args.paper}' in database.")
    
    # Try parsing filename if missing figure/treatment
    if not auto_figure or not auto_treatment:
        parsed_fig, parsed_treat = parse_filename(csv_path)
        if not auto_figure and parsed_fig:
            auto_figure = parsed_fig
        if not auto_treatment and parsed_treat:
            auto_treatment = parsed_treat

    # ── Collect Metadata ─────────────────────────────────────────────
    if args.interactive:
        print("\n" + "="*50)
        print("Enter metadata for this curve:")
        print("="*50)
        
        doi = interactive_prompt("DOI", default=auto_doi)
        figure = interactive_prompt("Figure reference", default=auto_figure)
        treatment = interactive_prompt("Treatment name", default=auto_treatment)
        category = interactive_prompt("Treatment category", VALID_CATEGORIES, args.category)
        species = interactive_prompt("Species (Latin)", default="Danio rerio")
        common_name = interactive_prompt("Species (common)", default="Zebrafish")
        state = interactive_prompt("Sperm state", VALID_STATES, "fresh")
        motility_type = interactive_prompt("Motility type", VALID_MOTILITY, "progressive")
        method = interactive_prompt("Measurement method", VALID_METHODS, "CASA")
        
        activation = interactive_prompt("Activation medium (optional)", default="")
    else:
        doi = auto_doi
        figure = auto_figure
        treatment = auto_treatment
        category = args.category
        species = "Danio rerio"
        common_name = "Zebrafish"
        state = "fresh"
        motility_type = "progressive"
        method = "CASA"
        activation = ""
    
    if not doi:
        print("❌ DOI is required. Use --doi, --paper, or --interactive")
        sys.exit(1)
        
    # ── Build JSON Record ────────────────────────────────────────────
    curve_id = make_curve_id(doi, figure, treatment)
    
    record = {
        "curve_id": curve_id,
        "species_latin": species,
        "species_common": common_name,
        "treatment_category": category,
        "treatment_name": treatment,
        "motility_method": method,
        "sperm_state": state,
        "time_unit": args.time_unit,
        "time_points": times,
        "motility_pct": motilities,
        "motility_type": motility_type,
        "source_doi": doi,
        "source_authors": auto_authors or None,
        "source_year": auto_year,
        "source_figure": figure,
        "extraction_method": "webplotdigitizer",
        "curator": "Saheed Kolawole",
        "quality_flag": "unverified",
    }
    if activation:
        record["activation_medium"] = activation
        
    errors = validate_curve(record)
    if errors:
        print(f"\n❌ Validation errors:")
        for e in errors:
            print(f"   - {e}")
        sys.exit(1)
        
    output_path = PROJECT_ROOT / "data" / "raw" / f"{curve_id}.json"
    
    if output_path.exists():
        print(f"\n⚠️ WARNING: A curve from this paper ({figure} - {treatment}) already exists in the database!")
        if args.interactive:
            ans = input("   Do you want to overwrite it with this new data? (y/N): ").strip().lower()
            if ans != 'y':
                print("   Aborted. Existing curve was kept.")
                sys.exit(0)
        else:
            print("   Overwriting existing file (silent mode).")
            
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, ensure_ascii=False)
    
    print(f"\n✅ Saved to: {output_path}")
    print(f"   Curve ID:  {curve_id}")
    print(f"   Treatment: {treatment}")
    print(f"   DOI:       {doi}")

if __name__ == "__main__":
    main()
