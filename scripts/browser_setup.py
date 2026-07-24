#!/usr/bin/env python
"""
browser_setup.py – Install Playwright and download the Chromium browser for headless operation.

Usage:
    python -m scripts.browser_setup
"""
import subprocess
import sys

def install_playwright():
    """Install playwright via pip and then download browsers."""
    # Install the playwright package (already in optional deps) and browsers
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-e", ".[extraction]"])
    # Install browsers (Chromium by default)
    subprocess.check_call([sys.executable, "-m", "playwright", "install", "chromium"])
    print("Playwright installed and Chromium browser downloaded.")

if __name__ == "__main__":
    install_playwright()
