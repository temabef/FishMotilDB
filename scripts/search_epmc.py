#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
"""
search_epmc.py – Search Europe PMC for zebrafish cryopreservation papers,
                 export metadata to CSV, and download open-access PDFs.

Usage:
    python scripts/search_epmc.py
"""
import csv
import json
import os
import sys
import time
from pathlib import Path

try:
    import requests
except ImportError:
    print("Installing requests...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
    import requests

# ── Config ─────────────────────────────────────────────────────────────
OUTPUT_ROOT = Path(__file__).resolve().parents[1] / "tmp"
PDF_DIR     = OUTPUT_ROOT / "pdfs"
META_DIR    = OUTPUT_ROOT / "metadata"

EPMC_SEARCH_URL = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

# Broad search terms to cast a wide net
QUERIES = [
    '(zebrafish OR "Danio rerio") AND (sperm OR spermatozoa) AND (cryopreservation OR cryoprotectant OR "post-thaw") AND (motility)',
    '(zebrafish OR "Danio rerio") AND sperm AND (DMSO OR methanol OR glycerol) AND motility',
    '(zebrafish OR "Danio rerio") AND sperm AND ("freezing" OR "thawing") AND ("motility curve" OR "time course" OR "post-activation")',
]

PAGE_SIZE = 25  # Europe PMC returns max 25 per page by default (can go up to 1000)


def search_europe_pmc(query: str, max_results: int = 200) -> list[dict]:
    """
    Query Europe PMC REST API and return a list of article metadata dicts.
    """
    results = []
    cursor_mark = "*"

    while len(results) < max_results:
        params = {
            "query": query,
            "format": "json",
            "pageSize": min(PAGE_SIZE, max_results - len(results)),
            "cursorMark": cursor_mark,
            "resultType": "core",  # full metadata including abstract
        }
        try:
            resp = requests.get(EPMC_SEARCH_URL, params=params, timeout=30)
            resp.raise_for_status()
        except requests.RequestException as e:
            print(f"  API error: {e}", file=sys.stderr)
            break

        data = resp.json()
        result_list = data.get("resultList", {}).get("result", [])
        if not result_list:
            break

        for r in result_list:
            results.append({
                "pmid":       r.get("pmid", ""),
                "pmcid":      r.get("pmcid", ""),
                "doi":        r.get("doi", ""),
                "title":      r.get("title", ""),
                "authors":    r.get("authorString", ""),
                "journal":    r.get("journalTitle", ""),
                "year":       r.get("pubYear", ""),
                "abstract":   r.get("abstractText", ""),
                "is_oa":      r.get("isOpenAccess", "N"),
                "source":     r.get("source", ""),
            })

        # Pagination
        next_cursor = data.get("nextCursorMark", "")
        if not next_cursor or next_cursor == cursor_mark:
            break
        cursor_mark = next_cursor
        time.sleep(0.3)  # polite delay

    return results


def deduplicate(papers: list[dict]) -> list[dict]:
    """Remove duplicates by DOI (primary) or title (fallback)."""
    seen_doi = set()
    seen_title = set()
    unique = []
    for p in papers:
        doi = p.get("doi", "").strip().lower()
        title = p.get("title", "").strip().lower()
        if doi and doi in seen_doi:
            continue
        if not doi and title in seen_title:
            continue
        if doi:
            seen_doi.add(doi)
        if title:
            seen_title.add(title)
        unique.append(p)
    return unique


def classify_abstract(abstract: str, title: str) -> str:
    """
    Quick rule-based pre-screen to classify papers.
    Returns INCLUDE / MAYBE / EXCLUDE.
    """
    text = (title + " " + abstract).lower()

    # Strong excluders
    exclude_signals = [
        "review", "meta-analysis", "systematic review",
        "gene expression", "transcriptom", "proteom", "genom",
        "embryo", "oocyte", "egg quality",
    ]
    for sig in exclude_signals:
        if sig in text:
            # But don't exclude if it also has strong include signals
            include_signals = ["motility curve", "time course", "post-thaw motility",
                               "post-activation", "motility %", "motility decline",
                               "seconds after activation", "CASA"]
            if any(inc in text for inc in include_signals):
                return "MAYBE"
            return "EXCLUDE"

    # Strong includers – these strongly suggest a motility time-course figure
    strong_include = [
        "motility curve", "motility decline", "time course",
        "post-thaw motility", "post-activation motility",
        "seconds after activation", "minutes after activation",
        "sperm velocity", "CASA",
    ]
    if any(s in text for s in strong_include):
        return "INCLUDE"

    # Moderate signals
    moderate = ["motility", "cryopreservation", "cryoprotectant",
                "DMSO", "methanol", "glycerol", "extender"]
    score = sum(1 for m in moderate if m.lower() in text)
    if score >= 3:
        return "INCLUDE"
    elif score >= 2:
        return "MAYBE"

    return "EXCLUDE"


def extract_cryo_info(abstract: str) -> dict:
    """
    Extract cryoprotectant-related info from abstract text.
    """
    text = abstract.lower()
    info = {
        "cryoprotectants": [],
        "concentrations": [],
        "extender": "",
        "motility_method": "",
    }

    # Cryoprotectants
    for cryo in ["dmso", "methanol", "glycerol", "ethylene glycol",
                 "propylene glycol", "trehalose", "sucrose"]:
        if cryo in text:
            info["cryoprotectants"].append(cryo.upper() if cryo == "dmso" else cryo.title())

    # Concentrations (simple pattern: digits followed by %)
    import re
    conc_matches = re.findall(r'(\d+(?:\.\d+)?)\s*%', text)
    info["concentrations"] = conc_matches

    # Extender
    for ext in ["hank", "ringer", "cortland", "physiological saline",
                "immobilizing solution", "non-activating medium"]:
        if ext in text:
            info["extender"] = ext.title()
            break

    # Motility method
    if "casa" in text or "computer-assisted" in text:
        info["motility_method"] = "CASA"
    elif "visual" in text or "subjective" in text:
        info["motility_method"] = "Visual estimate"

    return info


def download_oa_pdf(pmcid: str, dest: Path) -> bool:
    """
    Try to download an open-access PDF from Europe PMC.
    """
    if not pmcid:
        return False
    url = f"https://europepmc.org/backend/ptpmcrender.fcgi?accid={pmcid}&blobtype=pdf"
    try:
        resp = requests.get(url, timeout=30, allow_redirects=True)
        if resp.status_code == 200 and len(resp.content) > 1000:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with open(dest, "wb") as f:
                f.write(resp.content)
            return True
    except Exception:
        pass
    return False


def main():
    print("=" * 70)
    print("FishMotilDB – Europe PMC Literature Search")
    print("=" * 70)

    # ── Step 1: Search ─────────────────────────────────────────────────
    all_papers = []
    for i, q in enumerate(QUERIES, 1):
        print(f"\n[Query {i}/{len(QUERIES)}] {q[:80]}...")
        papers = search_europe_pmc(q, max_results=200)
        print(f"  -> {len(papers)} results")
        all_papers.extend(papers)

    # Deduplicate
    unique = deduplicate(all_papers)
    print(f"\nTotal unique papers: {len(unique)}")

    # ── Step 2: Classify ───────────────────────────────────────────────
    for p in unique:
        p["classification"] = classify_abstract(p.get("abstract", ""), p.get("title", ""))
        cryo = extract_cryo_info(p.get("abstract", ""))
        p["cryoprotectants"] = "; ".join(cryo["cryoprotectants"])
        p["concentrations"]  = "; ".join(cryo["concentrations"])
        p["extender"]        = cryo["extender"]
        p["motility_method"] = cryo["motility_method"]

    include = [p for p in unique if p["classification"] == "INCLUDE"]
    maybe   = [p for p in unique if p["classification"] == "MAYBE"]
    exclude = [p for p in unique if p["classification"] == "EXCLUDE"]
    print(f"\nClassification results:")
    print(f"  INCLUDE: {len(include)}")
    print(f"  MAYBE:   {len(maybe)}")
    print(f"  EXCLUDE: {len(exclude)}")

    # ── Step 3: Export CSV ─────────────────────────────────────────────
    META_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = META_DIR / "epmc_search_results.csv"
    fieldnames = [
        "classification", "pmid", "pmcid", "doi", "title", "authors",
        "journal", "year", "cryoprotectants", "concentrations",
        "extender", "motility_method", "is_oa", "abstract",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        # Write INCLUDE first, then MAYBE, then EXCLUDE
        for p in include + maybe + exclude:
            writer.writerow(p)
    print(f"\nMetadata CSV saved to: {csv_path}")

    # ── Step 4: Download open-access PDFs for INCLUDE + MAYBE ──────────
    to_download = [p for p in include + maybe if p.get("pmcid")]
    print(f"\nAttempting PDF download for {len(to_download)} open-access papers...")
    downloaded = 0
    for p in to_download:
        pmcid = p["pmcid"]
        dest = PDF_DIR / f"{pmcid}.pdf"
        if dest.exists():
            print(f"  [skip] {pmcid} already downloaded")
            downloaded += 1
            continue
        if download_oa_pdf(pmcid, dest):
            print(f"  [ok]   {pmcid} -> {dest.name}")
            downloaded += 1
        else:
            print(f"  [fail] {pmcid} - not available or restricted")
        time.sleep(0.5)

    print(f"\nDownloaded {downloaded}/{len(to_download)} PDFs to {PDF_DIR}")

    # ── Summary ────────────────────────────────────────────────────────
    print("\n" + "=" * 70)
    print("DONE. Next steps:")
    print(f"  1. Review the CSV:  {csv_path}")
    print(f"  2. Check PDFs in:   {PDF_DIR}")
    print("  3. Manually inspect INCLUDE/MAYBE papers for motility time-course figures")
    print("  4. Use WebPlotDigitizer to extract (time, motility%) data points")
    print("=" * 70)


if __name__ == "__main__":
    main()
