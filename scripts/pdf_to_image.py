#!/usr/bin/env python
"""
pdf_to_image.py – Convert PDF pages to PNG images using pdf2image.

Requires poppler to be installed on the system (Windows: download from
https://github.com/oschwartz10612/poppler-windows/releases). Ensure the
poppler bin directory is on your PATH or set the POPPLER_PATH env var.

Usage:
    python -m scripts.pdf_to_image <pdf_path> <output_dir>
"""
import os
import sys
from pathlib import Path

from pdf2image import convert_from_path


def pdf_to_png(pdf_path: str | Path, output_dir: str | Path) -> list[Path]:
    """Convert each page of *pdf_path* to a PNG image in *output_dir*.

    Returns a list of created image file paths ordered by page number.
    """
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # pdf2image will look for poppler automatically if it is on PATH.
    # On Windows you can also set the POPPLER_PATH environment variable.
    images = convert_from_path(str(pdf_path), fmt="png")
    created = []
    for i, img in enumerate(images, start=1):
        out_file = output_dir / f"{pdf_path.stem}_page_{i}.png"
        img.save(out_file, "PNG")
        created.append(out_file)
    return created


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python -m scripts.pdf_to_image <pdf_path> <output_dir>")
        sys.exit(1)
    pdf_path, out_dir = sys.argv[1], sys.argv[2]
    result = pdf_to_png(pdf_path, out_dir)
    print(f"Created {len(result)} image(s) in {out_dir}")
