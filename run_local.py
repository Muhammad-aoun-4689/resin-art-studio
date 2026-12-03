#!/usr/bin/env python
"""
Setup and run the Resin Art E-commerce App locally
This script:
1. Downloads Google Fonts locally
2. Creates necessary directories
3. Starts the Flask development server
"""

import os
import subprocess
import sys
from pathlib import Path

def ensure_fonts_directory():
    """Create fonts directory if it doesn't exist"""
    fonts_dir = Path("static/fonts")
    fonts_dir.mkdir(parents=True, exist_ok=True)
    return fonts_dir

def download_fonts():
    """Download required Google Fonts"""
    print("\n" + "="*60)
    print("DOWNLOADING GOOGLE FONTS LOCALLY")
    print("="*60)
    
    fonts_dir = ensure_fonts_directory()
    
    # Font URLs from Google Fonts
    fonts = {
        "poppins-300.woff2": "https://fonts.gstatic.com/s/poppins/v20/pxiByp8kv8JHgFVrLDz8Z11lFc-K.woff2",
        "poppins-400.woff2": "https://fonts.gstatic.com/s/poppins/v20/pxiEypQkot1AdLftt9c6OS1C.woff2",
        "poppins-500.woff2": "https://fonts.gstatic.com/s/poppins/v20/pxiByp8kv8JHgFVrLElJZ1xlFc-K.woff2",
        "poppins-600.woff2": "https://fonts.gstatic.com/s/poppins/v20/pxiByp8kv8JHgFVrLEg6Z11lFc-K.woff2",
        "poppins-700.woff2": "https://fonts.gstatic.com/s/poppins/v20/pxiByp8kv8JHgFVrLFj6Z11lFc-K.woff2",
        "playfair-display-400.woff2": "https://fonts.gstatic.com/s/playfairdisplay/v30/nuFvD-vYSZavaoxvPLw0IZFVEygM.woff2",
        "playfair-display-700.woff2": "https://fonts.gstatic.com/s/playfairdisplay/v30/nuFlD-vYSZavaoxvPLA3I5VFVygM.woff2",
        "gilda-display-400.woff2": "https://fonts.gstatic.com/s/gildadisplay/v17/MwQ0bhv11fc0H6k7lBwvVZVJUw.woff2",
        "style-script-400.woff2": "https://fonts.gstatic.com/s/stylescript/v17/tlDcRhs2sVdWLT0G3YERZPy1CA.woff2",
        "inter-300.woff2": "https://fonts.gstatic.com/s/inter/v13/UcCO3FwrK3i6t4kHPW2xWA.woff2",
        "inter-400.woff2": "https://fonts.gstatic.com/s/inter/v13/UcCO3FwrK3i6t4kHPW2xWA.woff2",
        "inter-500.woff2": "https://fonts.gstatic.com/s/inter/v13/UcCPjU5npWJ2l3D47KyqKA.woff2",
        "inter-600.woff2": "https://fonts.gstatic.com/s/inter/v13/UcCO3FwrK3i6t4kHPW2xWA.woff2",
    }
    
    try:
        import requests
    except ImportError:
        print("[WARN] requests library not found. Installing...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "requests"])
        import requests
    
    downloaded_count = 0
    for filename, url in fonts.items():
        filepath = fonts_dir / filename
        
        # Skip if already downloaded
        if filepath.exists():
            print(f"[OK] {filename} (already exists)")
            downloaded_count += 1
            continue
        
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                print(f"[OK] Downloaded {filename}")
                downloaded_count += 1
            else:
                print(f"[ERROR] Failed to download {filename} (HTTP {response.status_code})")
        except Exception as e:
            print(f"[ERROR] Failed to download {filename}: {e}")
    
    print(f"\nDownloaded {downloaded_count}/{len(fonts)} fonts")
    return downloaded_count == len(fonts)

def main():
    print("\n" + "="*60)
    print("RESIN ART E-COMMERCE APP - LOCAL SETUP")
    print("="*60)
    
    # Download fonts
    fonts_ok = download_fonts()
    
    print("\n" + "="*60)
    print("STARTING FLASK DEVELOPMENT SERVER")
    print("="*60)
    print("\n[OK] CSS will be served from: dist/output.css")
    print("[OK] Fonts will be served from: static/fonts/")
    print("[OK] App running at: http://localhost:5000")
    print("\nPress Ctrl+C to stop the server\n")
    
    # Start Flask
    os.system("python app.py")

if __name__ == "__main__":
    main()
