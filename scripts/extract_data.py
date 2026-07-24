#!/usr/bin/env python
"""
extract_data.py – Orchestrate literature search, PDF download, and image extraction.

Usage:
    python -m scripts.extract_data --search "Danio rerio sperm motility cryopreservation" --max 5
"""
import argparse
import json
import os
import sys
from pathlib import Path

# Playwright for headless browsing
from playwright.sync_api import sync_playwright

# Local utilities (to be implemented)
# from .pdf_to_image import pdf_to_png

OUTPUT_ROOT = Path(__file__).resolve().parents[1] / "tmp"
PDF_DIR = OUTPUT_ROOT / "pdfs"
IMG_DIR = OUTPUT_ROOT / "images"

def search_and_download(query: str, max_results: int = 5) -> list[Path]:
    """Search Google Scholar for *query* and download the first *max_results* PDFs.
    Returns a list of PDF file paths.
    """
    pdf_paths = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://scholar.google.com")
        page.fill("input[name='q']", query)
        page.press("input[name='q']", "Enter")
        page.wait_for_load_state("networkidle")
        # Collect result entries
        entries = page.query_selector_all("div.gs_ri")[:max_results]
        for i, entry in enumerate(entries, start=1):
            # Find any <a> element whose href contains '.pdf'
            pdf_links = entry.query_selector_all("a")
            href = None
            for a in pdf_links:
                candidate = a.get_attribute("href")
                if candidate and ".pdf" in candidate.lower():
                    href = candidate
                    break
            if not href:
                continue
            pdf_path = PDF_DIR / f"paper_{i}.pdf"
            pdf_path.parent.mkdir(parents=True, exist_ok=True)
            # Download the PDF binary using requests
            import requests
            try:
                resp = requests.get(href, timeout=30)
                resp.raise_for_status()
                with open(pdf_path, "wb") as f:
                    f.write(resp.content)
                pdf_paths.append(pdf_path)
                print(f"Downloaded {href} → {pdf_path}")
            except Exception as e:
                print(f"Failed to download {href}: {e}", file=sys.stderr)
        browser.close()


def main():
    parser = argparse.ArgumentParser(description="Search, download, and convert PDFs for FishMotilDB")
    parser.add_argument("--search", help="Google Scholar query string (optional if --url-list is provided)")
    parser.add_argument("--max", type=int, default=0, help="Maximum number of papers to process (0 = no limit)")
    parser.add_argument("--filetype-pdf", action="store_true", help="Append 'filetype:pdf' to the search query to limit results to PDFs")
    parser.add_argument("--url-list", type=str, help="Path to a text file containing PDF URLs (one per line) to download directly")
    args = parser.parse_args()

    # If a URL list is provided, download those PDFs directly
    if args.url_list:
        url_path = Path(args.url_list)
        if not url_path.is_file():
            print(f"URL list file not found: {url_path}", file=sys.stderr)
            sys.exit(1)
        pdf_urls = [line.strip() for line in url_path.read_text().splitlines() if line.strip()]
        pdfs = []
        for i, href in enumerate(pdf_urls, start=1):
            pdf_path = PDF_DIR / f"paper_{i}.pdf"
            pdf_path.parent.mkdir(parents=True, exist_ok=True)
            try:
                resp = requests.get(href, timeout=30)
                resp.raise_for_status()
                with open(pdf_path, "wb") as f:
                    f.write(resp.content)
                pdfs.append(pdf_path)
                print(f"Downloaded {href} → {pdf_path}")
            except Exception as e:
                print(f"Failed to download {href}: {e}", file=sys.stderr)
        if not pdfs:
            print("No PDFs were downloaded from URL list.")
            sys.exit(0)
    else:
        # Build the search query, optionally adding the filetype filter
        query = args.search or ""
        if args.filetype_pdf:
            query = f"{query} filetype:pdf".strip()
        # Perform the search and download
        pdfs = search_and_download(query, args.max)
        if not pdfs:
            print("No PDFs were downloaded.")
            sys.exit(0)

    # Convert each PDF to images (one image per page)
    # for pdf_path in pdfs:
    #     images = pdf_to_png(pdf_path, IMG_DIR / pdf_path.stem)
    #     print(f"Converted {pdf_path} to {len(images)} image(s)")

    print("Data collection step completed. Next: manual graph selection & digitisation.")

if __name__ == "__main__":
    main()
