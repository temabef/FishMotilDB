#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
"""
Download PDFs from truly open-access publishers (MDPI, Frontiers, PLoS, Hindawi)
using their known URL patterns more aggressively.
"""
import csv
import re
import time
from pathlib import Path
import requests

CSV_PATH = Path("tmp/metadata/epmc_refined_results.csv")
PDF_DIR  = Path("tmp/pdfs")
PDF_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def download_file(url, dest):
    """Download and verify it's a PDF."""
    try:
        resp = requests.get(url, timeout=30, allow_redirects=True, headers=HEADERS)
        if resp.status_code == 200 and len(resp.content) > 5000:
            if resp.content[:5] == b"%PDF-":
                with open(dest, "wb") as f:
                    f.write(resp.content)
                return True
    except Exception:
        pass
    return False


def try_mdpi(doi):
    """MDPI pattern: articles are at https://www.mdpi.com/{article_id}/pdf
    DOI format: 10.3390/{journal_code}{volume}{issue}{article_id}
    E.g. 10.3390/ani11102836 -> https://www.mdpi.com/2076-2615/11/10/2836/pdf
    
    Better approach: resolve DOI, find citation_pdf_url.
    """
    urls = []
    # First try resolving DOI to get the actual article page
    try:
        resp = requests.get(f"https://doi.org/{doi}", timeout=15, allow_redirects=True,
                           headers=HEADERS)
        if resp.status_code == 200:
            # Find citation_pdf_url
            match = re.search(r'citation_pdf_url"\s+content="([^"]+)"', resp.text)
            if match:
                urls.append(match.group(1))
            # Also try appending /pdf to the final URL
            final_url = str(resp.url).rstrip("/")
            urls.append(final_url + "/pdf")
    except Exception:
        pass
    return urls


def try_frontiers(doi):
    """Frontiers pattern: https://www.frontiersin.org/articles/{doi}/pdf"""
    urls = []
    try:
        resp = requests.get(f"https://doi.org/{doi}", timeout=15, allow_redirects=True,
                           headers=HEADERS)
        if resp.status_code == 200:
            match = re.search(r'citation_pdf_url"\s+content="([^"]+)"', resp.text)
            if match:
                urls.append(match.group(1))
            final_url = str(resp.url).rstrip("/")
            urls.append(final_url + "/pdf")
    except Exception:
        pass
    return urls


def try_hindawi(doi):
    """Hindawi/Wiley OA"""
    urls = []
    try:
        resp = requests.get(f"https://doi.org/{doi}", timeout=15, allow_redirects=True,
                           headers=HEADERS)
        if resp.status_code == 200:
            match = re.search(r'citation_pdf_url"\s+content="([^"]+)"', resp.text)
            if match:
                urls.append(match.group(1))
    except Exception:
        pass
    return urls


def try_liebert(doi):
    """Mary Ann Liebert - try resolving and finding PDF link."""
    urls = []
    try:
        resp = requests.get(f"https://doi.org/{doi}", timeout=15, allow_redirects=True,
                           headers=HEADERS)
        if resp.status_code == 200:
            match = re.search(r'citation_pdf_url"\s+content="([^"]+)"', resp.text)
            if match:
                urls.append(match.group(1))
            # Liebert pattern: /doi/pdf/10.1089/xxx
            final_url = str(resp.url)
            if "/doi/" in final_url:
                pdf_url = final_url.replace("/doi/", "/doi/pdf/")
                urls.append(pdf_url)
    except Exception:
        pass
    return urls


def try_springer(doi):
    """Springer/Nature - try content/pdf endpoint."""
    urls = []
    try:
        resp = requests.get(f"https://doi.org/{doi}", timeout=15, allow_redirects=True,
                           headers=HEADERS)
        if resp.status_code == 200:
            match = re.search(r'citation_pdf_url"\s+content="([^"]+)"', resp.text)
            if match:
                urls.append(match.group(1))
            final_url = str(resp.url)
            if "link.springer.com" in final_url:
                # /article/10.1007/xxx -> /content/pdf/10.1007/xxx.pdf
                urls.append(final_url.replace("/article/", "/content/pdf/") + ".pdf")
            if "nature.com" in final_url:
                urls.append(final_url + ".pdf")
    except Exception:
        pass
    return urls


def main():
    rows = list(csv.DictReader(open(CSV_PATH, encoding="utf-8")))
    candidates = [r for r in rows if r["classification"] in ("INCLUDE", "MAYBE")]
    
    # Skip already-downloaded
    existing = {p.stem for p in PDF_DIR.glob("*.pdf")}
    
    downloaded = 0
    already = 0
    failed_list = []
    
    print(f"Processing {len(candidates)} INCLUDE/MAYBE papers...")
    print(f"Already have {len(existing)} PDFs\n")
    
    for i, r in enumerate(candidates, 1):
        doi = r.get("doi", "").strip()
        pmcid = r.get("pmcid", "").strip()
        year = r.get("year", "")
        title = r.get("title", "")[:65]
        
        safe_id = pmcid or doi.replace("/", "_").replace(".", "-") or f"paper_{i}"
        dest = PDF_DIR / f"{safe_id}.pdf"
        
        if dest.exists() or safe_id in existing:
            print(f"  [{i:2d}] SKIP (exists): {safe_id}")
            already += 1
            continue
        
        print(f"  [{i:2d}] [{year}] {title}...")
        
        urls_to_try = []
        
        # Publisher-specific URL resolution
        if doi.startswith("10.3390"):
            urls_to_try.extend(try_mdpi(doi))
        elif doi.startswith("10.3389"):
            urls_to_try.extend(try_frontiers(doi))
        elif doi.startswith("10.1155"):
            urls_to_try.extend(try_hindawi(doi))
        elif doi.startswith("10.1089"):
            urls_to_try.extend(try_liebert(doi))
        elif doi.startswith("10.1007") or doi.startswith("10.1038"):
            urls_to_try.extend(try_springer(doi))
        
        # Generic fallback: resolve DOI and look for citation_pdf_url
        if not urls_to_try:
            try:
                resp = requests.get(f"https://doi.org/{doi}", timeout=15,
                                   allow_redirects=True, headers=HEADERS)
                if resp.status_code == 200:
                    match = re.search(r'citation_pdf_url"\s+content="([^"]+)"', resp.text)
                    if match:
                        urls_to_try.append(match.group(1))
            except Exception:
                pass
        
        success = False
        for url in urls_to_try:
            if download_file(url, dest):
                print(f"       -> OK: {url[:70]}")
                downloaded += 1
                success = True
                break
            time.sleep(0.3)
        
        if not success:
            print(f"       -> FAILED")
            failed_list.append(r)
        
        time.sleep(0.5)
    
    # Summary
    print(f"\n{'='*60}")
    print(f"RESULTS:")
    print(f"  Already had: {already}")
    print(f"  New downloads: {downloaded}")
    print(f"  Failed: {len(failed_list)}")
    print(f"  Total PDFs now: {len(list(PDF_DIR.glob('*.pdf')))}")
    print(f"{'='*60}")
    
    if failed_list:
        print(f"\nStill need manual download ({len(failed_list)} papers):")
        for r in failed_list:
            pub = "Elsevier" if r['doi'].startswith("10.1016") else \
                  "Liebert" if r['doi'].startswith("10.1089") else \
                  "Other"
            print(f"  [{pub}] https://doi.org/{r['doi']}")


if __name__ == "__main__":
    main()
