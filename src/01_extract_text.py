"""Extract per-page text from a WHO Model Formulary PDF.

Usage:
    python src/01_extract_text.py [pdf_name]

`pdf_name` is a key from the FORMULARIES registry (default: wmfc2010).
Output is written to data/interim/<key>_pages.json.
"""
import json
import sys
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parents[1]

# Registry of formularies handled by this project.
FORMULARIES = {
    "wmfc2010": "WMFc_2010.pdf",   # WHO Model Formulary for Children 2010
    "wmf2008": "WMF_2008.pdf",     # WHO Model Formulary 2008 (general)
}


def extract(key: str):
    pdf_path = ROOT / "data" / "raw" / FORMULARIES[key]
    out = ROOT / "data" / "interim" / f"{key}_pages.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    pages = []
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text(x_tolerance=1.5) or ""
            pages.append({"page": i + 1, "text": text})
            if (i + 1) % 100 == 0:
                print(f"...{i + 1} pages")
    out.write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
    print(f"[{key}] extracted {len(pages)} pages -> {out}")


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else "wmfc2010"
    extract(key)
