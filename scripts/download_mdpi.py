#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
"""
Download MDPI papers using their direct PDF endpoint.
MDPI articles are always open access.
"""
import requests
import re
import time
from pathlib import Path

PDF_DIR = Path("tmp/pdfs")
PDF_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Referer": "https://www.mdpi.com/",
}

# MDPI DOIs from our search
MDPI_DOIS = [
    "10.3390/ijms24087035",   # Type I Diabetes in Zebrafish
    "10.3390/ani11061558",    # Optimization of Sperm Management in Zebrafish
    "10.3390/ijerph20053928", # Tebuconazole social behavior
    "10.3390/ani14050702",    # Powdered Milk in Semen Cryopreservation (review)
]


def resolve_mdpi_pdf(doi):
    """Resolve MDPI DOI to find the actual PDF URL."""
    # First, get the article page
    try:
        resp = requests.get(f"https://doi.org/{doi}", timeout=20, 
                           allow_redirects=True, headers=HEADERS)
        if resp.status_code == 200:
            final_url = str(resp.url)
            print(f"  Resolved to: {final_url}")
            
            # Try /pdf endpoint
            pdf_url = final_url.rstrip("/") + "/pdf"
            
            # Also look for direct PDF link in page
            match = re.search(r'href="([^"]*\.pdf[^"]*)"', resp.text)
            if match:
                candidate = match.group(1)
                if not candidate.startswith("http"):
                    candidate = "https://www.mdpi.com" + candidate
                return [pdf_url, candidate]
            
            return [pdf_url]
    except Exception as e:
        print(f"  Error resolving: {e}")
    return []


def download_pdf(url, dest):
    """Download a PDF file."""
    try:
        resp = requests.get(url, timeout=30, allow_redirects=True, headers=HEADERS)
        content = resp.content
        if resp.status_code == 200 and len(content) > 5000 and content[:5] == b"%PDF-":
            with open(dest, "wb") as f:
                f.write(content)
            return True
        # Sometimes MDPI returns the PDF with a different content start
        if resp.status_code == 200 and len(content) > 50000:
            # Check if it might be a PDF even without the magic bytes
            ct = resp.headers.get("Content-Type", "")
            if "pdf" in ct.lower():
                with open(dest, "wb") as f:
                    f.write(content)
                return True
    except Exception as e:
        print(f"  Download error: {e}")
    return False


def main():
    print("Downloading MDPI open-access papers...\n")
    
    downloaded = 0
    for doi in MDPI_DOIS:
        safe_name = doi.replace("/", "_").replace(".", "-")
        dest = PDF_DIR / f"{safe_name}.pdf"
        
        if dest.exists():
            print(f"[SKIP] {doi} - already exists")
            downloaded += 1
            continue
        
        print(f"[TRY]  {doi}")
        urls = resolve_mdpi_pdf(doi)
        
        success = False
        for url in urls:
            print(f"  Trying: {url[:80]}")
            if download_pdf(url, dest):
                print(f"  -> SUCCESS!")
                downloaded += 1
                success = True
                break
            time.sleep(1)
        
        if not success:
            # Last resort: try the v2 endpoint
            article_id = doi.split("/")[-1]
            # MDPI article IDs follow pattern: journal_code + volume + issue + article_num
            # e.g., ijms24087035 -> journal=ijms, vol=24, issue=8, article=7035
            # URL: https://www.mdpi.com/1422-0067/24/8/7035/pdf
            alt_url = f"https://mdpi-res.com/d_attachment/{doi.split('/')[-1]}"
            print(f"  Trying alt: {alt_url[:80]}")
            if download_pdf(alt_url, dest):
                print(f"  -> SUCCESS via alt!")
                downloaded += 1
            else:
                print(f"  -> FAILED - download manually from https://doi.org/{doi}")
        
        time.sleep(1)
    
    print(f"\nDownloaded: {downloaded}/{len(MDPI_DOIS)}")
    print(f"PDFs in: {PDF_DIR}")


if __name__ == "__main__":
    main()
