"""
Downloads official CDC/WHO 0-24 month LMS Growth Standards CSV files
into ml/data/who_lms/ so WHO Z-score math uses exact published parameters.
"""
from pathlib import Path
import httpx

OUT_DIR = Path(__file__).resolve().parent / "who_lms"
OUT_DIR.mkdir(parents=True, exist_ok=True)

URLS = {
    "wtageinf.csv": "https://www.cdc.gov/growthcharts/data/who/wtageinf.csv",
    "lenageinf.csv": "https://www.cdc.gov/growthcharts/data/who/lenageinf.csv",
    "wtleninf.csv": "https://www.cdc.gov/growthcharts/data/who/wtleninf.csv",
}

def main():
    with httpx.Client(timeout=20.0, follow_redirects=True) as client:
        for fname, url in URLS.items():
            dest = OUT_DIR / fname
            try:
                r = client.get(url)
                r.raise_for_status()
                dest.write_bytes(r.content)
                print(f"Downloaded {fname} ({len(r.content)} bytes)")
            except Exception as e:
                print(f"Failed {fname}: {e}")

if __name__ == "__main__":
    main()

