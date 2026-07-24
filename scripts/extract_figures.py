#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
"""
extract_figures.py - Extract all pages from downloaded PDFs as images.
Uses PyMuPDF (fitz) which doesn't require Poppler.
Also extracts embedded images from each page.
"""
import fitz  # PyMuPDF
from pathlib import Path

PDF_DIR = Path("tmp/pdfs")
IMG_DIR = Path("tmp/figures")
IMG_DIR.mkdir(parents=True, exist_ok=True)


def extract_pages_as_images(pdf_path: Path, output_dir: Path, dpi: int = 200):
    """Convert each PDF page to a PNG image."""
    doc = fitz.open(str(pdf_path))
    stem = pdf_path.stem
    page_dir = output_dir / stem
    page_dir.mkdir(parents=True, exist_ok=True)
    
    page_count = len(doc)
    images_saved = 0
    
    for page_num in range(page_count):
        page = doc[page_num]
        
        # Render page at specified DPI
        zoom = dpi / 72  # 72 is the default PDF DPI
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat)
        
        img_path = page_dir / f"page_{page_num + 1:03d}.png"
        pix.save(str(img_path))
        images_saved += 1
    
    doc.close()
    return page_count, images_saved


def extract_embedded_images(pdf_path: Path, output_dir: Path, min_size: int = 10000):
    """Extract embedded images (figures, charts) from the PDF.
    Only saves images larger than min_size bytes to filter out icons/logos.
    """
    doc = fitz.open(str(pdf_path))
    stem = pdf_path.stem
    fig_dir = output_dir / stem / "embedded"
    fig_dir.mkdir(parents=True, exist_ok=True)
    
    img_count = 0
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        image_list = page.get_images(full=True)
        
        for img_index, img_info in enumerate(image_list):
            xref = img_info[0]
            try:
                base_image = doc.extract_image(xref)
                if base_image and len(base_image["image"]) > min_size:
                    ext = base_image["ext"]
                    img_path = fig_dir / f"p{page_num + 1:03d}_img{img_index + 1:02d}.{ext}"
                    with open(img_path, "wb") as f:
                        f.write(base_image["image"])
                    img_count += 1
            except Exception:
                continue
    
    doc.close()
    return img_count


def main():
    pdfs = sorted(PDF_DIR.glob("*.pdf"))
    print(f"Found {len(pdfs)} PDFs in {PDF_DIR}\n")
    
    total_pages = 0
    total_embedded = 0
    
    for pdf_path in pdfs:
        size_mb = pdf_path.stat().st_size / (1024 * 1024)
        print(f"Processing: {pdf_path.name} ({size_mb:.1f} MB)")
        
        try:
            pages, page_imgs = extract_pages_as_images(pdf_path, IMG_DIR)
            embedded = extract_embedded_images(pdf_path, IMG_DIR)
            total_pages += pages
            total_embedded += embedded
            print(f"  -> {pages} pages rendered, {embedded} embedded images extracted")
        except Exception as e:
            print(f"  -> ERROR: {e}")
    
    print(f"\n{'='*60}")
    print(f"DONE")
    print(f"  Total pages rendered: {total_pages}")
    print(f"  Total embedded images: {total_embedded}")
    print(f"  Output directory: {IMG_DIR}")
    print(f"{'='*60}")
    
    # List output structure
    print(f"\nOutput structure:")
    for subdir in sorted(IMG_DIR.iterdir()):
        if subdir.is_dir():
            page_files = list(subdir.glob("page_*.png"))
            embedded_dir = subdir / "embedded"
            embedded_files = list(embedded_dir.glob("*")) if embedded_dir.exists() else []
            print(f"  {subdir.name}/")
            print(f"    {len(page_files)} page images")
            if embedded_files:
                print(f"    {len(embedded_files)} embedded figures")


if __name__ == "__main__":
    main()
