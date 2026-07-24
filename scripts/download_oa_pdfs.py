#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
"""
download_oa_pdfs.py - Download PDFs from known open-access publishers.
Uses direct publisher PDF URLs for MDPI, PLoS, Frontiers, Nature (Sci Rep), Hindawi.
"""
import csv
import time
import re
from pathlib import Path
import requests

CSV_PATH = Path("tmp/metadata/epmc_search_results.csv")
PDF_DIR  = Path("tmp/pdfs")
PDF_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0",
    "Accept": "application/pdf,*/*",
}

def doi_to_pdf_url(doi: str) -> list[str]:
    """Map a DOI to possible direct PDF download URLs based on publisher patterns."""
    urls = []
    if not doi:
        return urls

    # MDPI (e.g. 10.3390/ani11102836)
    if "10.3390/" in doi:
        # MDPI PDF pattern: https://www.mdpi.com/{journal_code}/{volume}/{issue}/{article_id}/pdf
        # Simpler: use the DOI redirect and append /pdf
        urls.append(f"https://doi.org/{doi}")
        # Alternative: direct MDPI download
        urls.append(f"https://www.mdpi.com/{doi.split('10.3390/')[1]}/pdf")

    # PLoS ONE (e.g. 10.1371/journal.pone.0039397)
    if "10.1371/" in doi:
        article_id = doi.split("10.1371/")[1]
        urls.append(f"https://journals.plos.org/plosone/article/file?id=10.1371/{article_id}&type=printable")

    # Frontiers (e.g. 10.3389/fcell.2022.870743)
    if "10.3389/" in doi:
        urls.append(f"https://doi.org/{doi}")

    # Nature Scientific Reports (e.g. 10.1038/s41598-...)
    if "10.1038/s41598" in doi:
        article_num = doi.split("10.1038/")[1]
        urls.append(f"https://www.nature.com/articles/{article_num}.pdf")

    # Hindawi (e.g. 10.1155/)
    if "10.1155/" in doi:
        urls.append(f"https://doi.org/{doi}")

    # Wiley OA (e.g. 10.1111/dgd.70061) - some are OA
    if "10.1111/" in doi:
        urls.append(f"https://doi.org/{doi}")

    # Heliyon / Elsevier OA
    if "10.1016/j.heliyon" in doi:
        urls.append(f"https://doi.org/{doi}")

    # Springer OA
    if "10.1007/" in doi:
        urls.append(f"https://doi.org/{doi}")

    # Taylor & Francis
    if "10.1080/" in doi:
        urls.append(f"https://doi.org/{doi}")

    # Channels (Landes Bioscience / Taylor & Francis)
    if "10.4161/" in doi:
        urls.append(f"https://doi.org/{doi}")

    # Zebrafish journal (Mary Ann Liebert)
    if "10.1089/" in doi:
        urls.append(f"https://doi.org/{doi}")

    # Unpaywall as last resort
    urls.append(f"https://api.unpaywall.org/v2/{doi}?email=fishmotildb@example.com")

    return urls


def download_pdf(url: str, dest: Path) -> bool:
    """Download a PDF, following redirects. Returns True on success."""
    try:
        # Special handling for Unpaywall API
        if "unpaywall.org" in url:
            resp = requests.get(url, timeout=15, headers=HEADERS)
            if resp.status_code == 200:
                data = resp.json()
                best = data.get("best_oa_location")
                if best:
                    pdf_url = best.get("url_for_pdf")
                    if pdf_url:
                        return download_pdf(pdf_url, dest)
            return False

        resp = requests.get(url, timeout=30, allow_redirects=True, headers=HEADERS,
                           stream=True)

        content_type = resp.headers.get("Content-Type", "").lower()

        # If we got HTML, try to find a PDF link in it
        if "html" in content_type:
            # Check if the page has a PDF download link
            text = resp.text[:10000]
            # Look for meta redirect or PDF link
            pdf_match = re.search(r'(https?://[^"\'>\s]+\.pdf[^"\'>\s]*)', text)
            if pdf_match:
                return download_pdf(pdf_match.group(1), dest)
            # Look for citation_pdf_url meta tag
            meta_match = re.search(r'citation_pdf_url["\s]+content="([^"]+)"', text)
            if meta_match:
                return download_pdf(meta_match.group(1), dest)
            return False

        # Check if it's a PDF
        if resp.status_code == 200:
            content = resp.content
            if len(content) > 5000 and (content[:5] == b"%PDF-" or "pdf" in content_type):
                with open(dest, "wb") as f:
                    f.write(content)
                return True
    except Exception as e:
        pass
    return False


def main():
    rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
    candidates = [r for r in rows if r["classification"] in ("INCLUDE", "MAYBE")]

    # Prioritize papers marked OA
    oa_papers = [r for r in candidates if r.get("is_oa", "").upper() == "Y"]
    non_oa = [r for r in candidates if r.get("is_oa", "").upper() != "Y"]

    print(f"Total candidates: {len(candidates)}")
    print(f"  Marked OA: {len(oa_papers)}")
    print(f"  Non-OA:    {len(non_oa)}")
    print()

    downloaded = 0
    failed_list = []

    for i, r in enumerate(oa_papers + non_oa, 1):
        doi   = r.get("doi", "").strip()
        pmcid = r.get("pmcid", "").strip()
        title = r.get("title", "")[:65]
        year  = r.get("year", "")
        is_oa = r.get("is_oa", "N")

        safe_id = pmcid or doi.replace("/", "_").replace(".", "-") or f"paper_{i}"
        dest = PDF_DIR / f"{safe_id}.pdf"
        if dest.exists():
            print(f"  [{i:2d}] SKIP: {safe_id}")
            downloaded += 1
            continue

        oa_tag = "[OA]" if is_oa.upper() == "Y" else "[--]"
        print(f"  [{i:2d}] {oa_tag} [{year}] {title}...")

        success = False
        urls = doi_to_pdf_url(doi)
        for url in urls:
            if download_pdf(url, dest):
                print(f"       -> Downloaded OK")
                success = True
                downloaded += 1
                break
            time.sleep(0.3)

        if not success:
            print(f"       -> FAILED")
            failed_list.append({"doi": doi, "title": r.get("title", ""), "year": year})
        time.sleep(0.5)

    # Summary
    print(f"\n{'='*60}")
    print(f"RESULTS: {downloaded}/{len(candidates)} PDFs downloaded")
    print(f"{'='*60}")

    if failed_list:
        print(f"\nManual download needed ({len(failed_list)} papers):")
        print(f"Use Sci-Hub (https://sci-hub.se) or institutional access:\n")
        for f in failed_list:
            print(f"  https://doi.org/{f['doi']}")

    # Save manual download list
    manual_path = Path("tmp/metadata/manual_download_list.txt")
    with open(manual_path, "w", encoding="utf-8") as fh:
        fh.write("# Papers requiring manual PDF download\n")
        fh.write("# Use institutional access or Sci-Hub\n\n")
        for f in failed_list:
            fh.write(f"https://doi.org/{f['doi']}\n")
            fh.write(f"  Title: {f['title']}\n")
            fh.write(f"  Year: {f['year']}\n\n")
    print(f"\nManual download list saved to: {manual_path}")
    print(f"PDFs saved to: {PDF_DIR}")


if __name__ == "__main__":
    main()
