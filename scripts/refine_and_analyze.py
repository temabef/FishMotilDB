#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
"""
Analyze papers by publisher and refine classifications.
"""
import csv
import re
import json
from pathlib import Path
from collections import defaultdict

CSV_PATH = Path("tmp/metadata/epmc_search_results.csv")
OUTPUT_DIR = Path("tmp/metadata")

# DOI prefix -> publisher mapping
PUBLISHER_MAP = {
    "10.1016": ("Elsevier (ScienceDirect)", "https://www.sciencedirect.com", "User has access"),
    "10.1089": ("Mary Ann Liebert (Zebrafish journal)", "https://www.liebertpub.com", "Check institutional access"),
    "10.3390": ("MDPI", "https://www.mdpi.com", "OPEN ACCESS - should be free"),
    "10.3389": ("Frontiers", "https://www.frontiersin.org", "OPEN ACCESS - should be free"),
    "10.1371": ("PLoS", "https://journals.plos.org", "OPEN ACCESS - should be free"),
    "10.1038": ("Springer Nature", "https://www.nature.com", "Check institutional access"),
    "10.1007": ("Springer", "https://link.springer.com", "Check institutional access"),
    "10.1111": ("Wiley", "https://onlinelibrary.wiley.com", "Check institutional access"),
    "10.1002": ("Wiley", "https://onlinelibrary.wiley.com", "Check institutional access"),
    "10.1080": ("Taylor & Francis", "https://www.tandfonline.com", "Check institutional access"),
    "10.4161": ("Taylor & Francis (Landes)", "https://www.tandfonline.com", "Check institutional access"),
    "10.1155": ("Hindawi/Wiley", "https://www.hindawi.com", "OPEN ACCESS - should be free"),
    "10.1093": ("Oxford University Press", "https://academic.oup.com", "Check institutional access"),
}

def get_publisher(doi):
    if not doi:
        return ("Unknown", "", "")
    for prefix, info in PUBLISHER_MAP.items():
        if doi.startswith(prefix):
            return info
    return ("Other", "", "Check manually")


def refine_classification(row):
    """More careful classification using full abstract text."""
    title = row.get("title", "").lower()
    abstract = row.get("abstract", "").lower()
    text = title + " " + abstract
    
    # ── Hard EXCLUDE: not about fish at all ──
    non_fish = ["rooster", "bull", "bovine", "human", "mouse", "rat", "boar",
                "stallion", "ram", "goat", "buck semen", "canine", "rabbit",
                "coral larvae", "oyster", "mollusk", "mytilus", "mussel",
                "abalone", "haliotis", "crassostrea", "axolotl", "ambystoma"]
    for nf in non_fish:
        if nf in text and "zebrafish" not in text and "danio" not in text:
            return "EXCLUDE", "Not zebrafish/fish species"

    # ── Hard EXCLUDE: clearly not about sperm motility curves ──
    if "review" in title and "sperm" not in text:
        return "EXCLUDE", "Review paper"
    if "embryo" in title and "sperm" not in abstract:
        return "EXCLUDE", "Embryo study, no sperm"
    if "gene expression" in title or "transcriptom" in title or "proteom" in title:
        if "motility" not in text:
            return "EXCLUDE", "Genomics/proteomics without motility"
    
    # ── STRONG INCLUDE: zebrafish + motility time-course indicators ──
    is_zebrafish = "zebrafish" in text or "danio rerio" in text or "danio" in text
    
    strong_include_signals = [
        "motility curve", "motility decline", "time course",
        "post-thaw motility", "post-activation motility",
        "seconds after activation", "minutes after activation",
        "motility over time", "duration of motility",
        "sperm velocity over time", "progressive motility",
        "vcl", "vsl", "vap",  # CASA velocity parameters
    ]
    
    has_cryo = any(w in text for w in [
        "cryopreserv", "cryoprotect", "post-thaw", "frozen", "thaw",
        "dmso", "methanol", "glycerol", "extender"
    ])
    
    has_motility_curve = any(s in text for s in strong_include_signals)
    has_casa = "casa" in text or "computer-assisted" in text or "computer aided" in text
    has_motility = "motility" in text
    
    if is_zebrafish and has_cryo and has_motility_curve:
        return "INCLUDE", "Zebrafish + cryo + motility time-course signals"
    
    if is_zebrafish and has_casa and has_cryo:
        return "INCLUDE", "Zebrafish + CASA + cryopreservation"
    
    if is_zebrafish and has_cryo and has_motility:
        return "INCLUDE", "Zebrafish + cryo + motility mentioned"
    
    # ── Other fish species with cryo + motility curves ──
    is_fish = any(f in text for f in [
        "fish", "sperm", "spermatozoa", "teleost", "salmo", "salmon",
        "trout", "carp", "catfish", "sturgeon", "medaka", "oryzias",
        "xiphophorus", "tilapia", "seabream", "seabass",
    ])
    
    if is_fish and has_cryo and has_motility_curve:
        return "INCLUDE", "Fish + cryo + motility curve signals"
    
    if is_fish and has_casa and has_cryo:
        return "MAYBE", "Fish + CASA + cryo (check if motility curve present)"
    
    if is_fish and has_cryo and has_motility:
        return "MAYBE", "Fish + cryo + motility (check for time-course figure)"
    
    # ── MAYBE: mentions relevant terms but not clearly a curve paper ──
    if has_motility and has_cryo:
        return "MAYBE", "Has motility + cryo terms but unclear species/figure type"
    
    return "EXCLUDE", "No strong indicators of motility time-course data"


def main():
    rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
    
    # ── 1. Publisher analysis ──
    print("=" * 70)
    print("PUBLISHER ANALYSIS FOR INCLUDE/MAYBE PAPERS")
    print("=" * 70)
    
    candidates = [r for r in rows if r["classification"] in ("INCLUDE", "MAYBE")]
    publisher_groups = defaultdict(list)
    
    for r in candidates:
        pub, url, access = get_publisher(r.get("doi", ""))
        publisher_groups[pub].append({
            "doi": r["doi"],
            "title": r["title"][:80],
            "year": r["year"],
            "url": url,
            "access": access,
        })
    
    for pub, papers in sorted(publisher_groups.items(), key=lambda x: -len(x[1])):
        access = papers[0]["access"] if papers else ""
        url = papers[0]["url"] if papers else ""
        print(f"\n  {pub} ({len(papers)} papers) -- {access}")
        if url:
            print(f"  Portal: {url}")
        for p in papers:
            print(f"    [{p['year']}] {p['title']}...")
            print(f"           https://doi.org/{p['doi']}")
    
    # ── 2. Refine classifications ──
    print("\n" + "=" * 70)
    print("REFINING CLASSIFICATIONS")
    print("=" * 70)
    
    changes = []
    for r in rows:
        old_class = r["classification"]
        new_class, reason = refine_classification(r)
        if new_class != old_class:
            changes.append({
                "title": r["title"][:70],
                "year": r["year"],
                "old": old_class,
                "new": new_class,
                "reason": reason,
            })
            r["classification"] = new_class
            r["refinement_reason"] = reason
    
    print(f"\n  Classification changes: {len(changes)}")
    for c in changes:
        print(f"    [{c['year']}] {c['old']} -> {c['new']}: {c['title']}...")
        print(f"           Reason: {c['reason']}")
    
    # New counts
    include = [r for r in rows if r["classification"] == "INCLUDE"]
    maybe   = [r for r in rows if r["classification"] == "MAYBE"]
    exclude = [r for r in rows if r["classification"] == "EXCLUDE"]
    print(f"\n  REVISED COUNTS:")
    print(f"    INCLUDE: {len(include)}")
    print(f"    MAYBE:   {len(maybe)}")
    print(f"    EXCLUDE: {len(exclude)}")
    
    # ── 3. Save refined CSV ──
    refined_csv = OUTPUT_DIR / "epmc_refined_results.csv"
    fieldnames = list(rows[0].keys())
    if "refinement_reason" not in fieldnames:
        fieldnames.append("refinement_reason")
    with open(refined_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for r in include + maybe + exclude:
            writer.writerow(r)
    print(f"\n  Refined CSV saved to: {refined_csv}")
    
    # ── 4. Save publisher-grouped download list ──
    download_guide = OUTPUT_DIR / "download_guide_by_publisher.txt"
    with open(download_guide, "w", encoding="utf-8") as f:
        f.write("# PDF Download Guide - Grouped by Publisher\n")
        f.write("# Papers classified as INCLUDE or MAYBE after refinement\n\n")
        
        refined_candidates = [r for r in rows if r["classification"] in ("INCLUDE", "MAYBE")]
        pub_groups2 = defaultdict(list)
        for r in refined_candidates:
            pub, url, access = get_publisher(r.get("doi", ""))
            pub_groups2[pub].append(r)
        
        for pub, papers in sorted(pub_groups2.items(), key=lambda x: -len(x[1])):
            _, url, access = get_publisher(papers[0].get("doi", ""))
            f.write(f"\n{'='*60}\n")
            f.write(f"{pub} ({len(papers)} papers) -- {access}\n")
            if url:
                f.write(f"Portal: {url}\n")
            f.write(f"{'='*60}\n\n")
            for p in papers:
                f.write(f"  [{p['year']}] {p['title'][:90]}\n")
                f.write(f"  DOI: https://doi.org/{p['doi']}\n")
                f.write(f"  Classification: {p['classification']}\n\n")
    
    print(f"  Download guide saved to: {download_guide}")
    
    # ── 5. ScienceDirect (Elsevier) papers list ──
    elsevier = [r for r in rows if r["classification"] in ("INCLUDE", "MAYBE") 
                and r.get("doi", "").startswith("10.1016")]
    print(f"\n{'='*70}")
    print(f"SCIENCEDIRECT (ELSEVIER) PAPERS - YOU HAVE ACCESS ({len(elsevier)} papers)")
    print(f"{'='*70}")
    for i, r in enumerate(elsevier, 1):
        print(f"  {i}. [{r['year']}] {r['title'][:80]}")
        print(f"     https://www.sciencedirect.com/search?query={r['doi']}")
        print(f"     Direct: https://doi.org/{r['doi']}")
        print()


if __name__ == "__main__":
    main()
