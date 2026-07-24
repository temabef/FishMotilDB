#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
"""
download_pdfs.py - Download open-access PDFs for INCLUDE/MAYBE papers.
Tries multiple sources: PMC OA API, Unpaywall, direct PMC links.
"""
import csv
import time
from pathlib import Path
import requests

CSV_PATH = Path("tmp/metadata/epmc_search_results.csv")
PDF_DIR  = Path("tmp/pdfs")
PDF_DIR.mkdir(parents=True, exist_ok=True)

# Unpaywall requires an email (polite pool)
UNPAYWALL_EMAIL = "fishmotildb@example.com"

def try_pmc_oa_api(pmcid: str) -> str | None:
    """Use the PMC OA web service to get PDF download link."""
    if not pmcid:
        return None
    url = f"https://www.ncbi.nlm.nih.gov/pmc/utils/oa/oa.fcgi?id={pmcid}"
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200 and "pdf" in resp.text.lower():
            # Parse the XML for the PDF href
            import re
            match = re.search(r'href="([^"]+\.pdf[^"]*)"', resp.text)
            if match:
                href = match.group(1)
                if href.startswith("ftp://"):
                    href = href.replace("ftp://", "https://")
                return href
    except Exception:
        pass
    return None


def try_unpaywall(doi: str) -> str | None:
    """Use Unpaywall API to find an open-access PDF link."""
    if not doi:
        return None
    url = f"https://api.unpaywall.org/v2/{doi}?email={UNPAYWALL_EMAIL}"
    try:
        resp = requests.get(url, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            best = data.get("best_oa_location")
            if best:
                pdf_url = best.get("url_for_pdf") or best.get("url")
                if pdf_url:
                    return pdf_url
    except Exception:
        pass
    return None


def try_pmc_direct(pmcid: str) -> str | None:
    """Try direct PMC article PDF link."""
    if not pmcid:
        return None
    return f"https://www.ncbi.nlm.nih.gov/pmc/articles/{pmcid}/pdf/"


def download_pdf(url: str, dest: Path) -> bool:
    """Download a PDF from url to dest, return True on success."""
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) FishMotilDB-bot/1.0"
        }
        resp = requests.get(url, timeout=30, allow_redirects=True, headers=headers)
        content_type = resp.headers.get("Content-Type", "")
        if resp.status_code == 200 and len(resp.content) > 5000:
            # Check if it's actually a PDF (starts with %PDF)
            if resp.content[:5] == b"%PDF-" or "pdf" in content_type.lower():
                with open(dest, "wb") as f:
                    f.write(resp.content)
                return True
    except Exception:
        pass
    return False


def main():
    rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
    candidates = [r for r in rows if r["classification"] in ("INCLUDE", "MAYBE")]
    print(f"Attempting PDF download for {len(candidates)} INCLUDE/MAYBE papers...\n")

    downloaded = 0
    failed = []

    for i, r in enumerate(candidates, 1):
        pmcid = r.get("pmcid", "").strip()
        doi   = r.get("doi", "").strip()
        title = r.get("title", "")[:60]
        year  = r.get("year", "")

        # Build filename
        safe_id = pmcid or doi.replace("/", "_") or f"paper_{i}"
        dest = PDF_DIR / f"{safe_id}.pdf"
        if dest.exists():
            print(f"  [{i:2d}] SKIP (exists): {safe_id}")
            downloaded += 1
            continue

        print(f"  [{i:2d}] Trying: [{year}] {title}...")

        # Strategy 1: PMC OA API
        pdf_url = try_pmc_oa_api(pmcid)
        if pdf_url and download_pdf(pdf_url, dest):
            print(f"       OK via PMC OA API")
            downloaded += 1
            time.sleep(0.5)
            continue

        # Strategy 2: Unpaywall
        pdf_url = try_unpaywall(doi)
        if pdf_url and download_pdf(pdf_url, dest):
            print(f"       OK via Unpaywall")
            downloaded += 1
            time.sleep(0.5)
            continue

        # Strategy 3: Direct PMC link
        pdf_url = try_pmc_direct(pmcid)
        if pdf_url and download_pdf(pdf_url, dest):
            print(f"       OK via PMC direct")
            downloaded += 1
            time.sleep(0.5)
            continue

        print(f"       FAILED - no open-access PDF found")
        failed.append(f"[{year}] {r.get('title','')[:80]} (DOI: {doi})")
        time.sleep(0.3)

    print(f"\n{'='*60}")
    print(f"Downloaded: {downloaded}/{len(candidates)}")
    print(f"Failed:     {len(failed)}/{len(candidates)}")
    if failed:
        print(f"\nPapers requiring manual download:")
        for f in failed:
            print(f"  - {f}")
    print(f"\nPDFs saved to: {PDF_DIR}")


if __name__ == "__main__":
    main()
