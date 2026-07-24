import csv
import sys

csv_path = r"tmp\metadata\epmc_search_results.csv"
rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))

for label in ["INCLUDE", "MAYBE"]:
    subset = [r for r in rows if r["classification"] == label]
    print(f"\n{'='*70}")
    print(f" {label} papers: {len(subset)}")
    print(f"{'='*70}")
    for i, r in enumerate(subset, 1):
        title = r["title"][:100]
        print(f"\n  {i}. [{r['year']}] {title}")
        print(f"     DOI: {r['doi']}")
        print(f"     PMCID: {r['pmcid']}  |  OA: {r['is_oa']}")
        print(f"     Cryo: {r['cryoprotectants']}  |  Method: {r['motility_method']}")
