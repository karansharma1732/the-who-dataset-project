# Directory Structure

A standard, reproducible research-project layout (loosely following the
*Cookiecutter Data Science* convention: immutable raw data, scripted
transformations, separated outputs). The project covers **two formularies**:

- **WMFc 2010** — WHO Model Formulary for Children 2010 (key: `wmfc2010`)
- **WMF 2008** — WHO Model Formulary 2008, general/all-ages (key: `wmf2008`)

```
the-who-dataset-project/
│
├── README.md                  # Project overview & quick start
├── CITATION.cff               # How to cite this work and the WHO sources
├── LICENSE                    # MIT — covers our code/docs only
├── NOTICE                     # Attribution required by CC BY-NC-SA 3.0 IGO
├── requirements.txt           # Python dependencies
├── .gitignore
│
├── data/
│   ├── raw/                   # Immutable sources — DO NOT EDIT
│   │   ├── WMFc_2010.pdf      # WHO Model Formulary for Children 2010
│   │   └── WMF_2008.pdf       # WHO Model Formulary 2008 (general)
│   ├── interim/               # Per-page extracted text
│   │   ├── wmfc2010_pages.json
│   │   └── wmf2008_pages.json
│   └── processed/             # Final analysis-ready datasets
│       ├── who_formulary_children_2010.{json,jsonl,csv}   # 310 monographs
│       └── who_formulary_2008.{json,jsonl,csv}            # 334 monographs
│
├── src/                       # Pipeline code (run in numeric order)
│   ├── 01_extract_text.py     # PDF  -> data/interim/<key>_pages.json
│   ├── 02_parse_wmfc2010.py   # children's text -> processed (ATC-anchored parser)
│   ├── 03_parse_wmf2008.py    # general text   -> processed (name->form parser)
│   └── 04_make_stats.py       # datasets -> results/ + paper/tables + paper/figures
│
├── docs/                      # Project documentation
│   ├── DIRECTORY_STRUCTURE.md # This file
│   ├── COPYRIGHT.md           # CC BY-NC-SA 3.0 IGO analysis & permitted use
│   ├── DATA_DICTIONARY.md     # Field-by-field schema for both datasets
│   ├── METHODOLOGY.md         # Extraction & parsing methodology (both)
│   └── DATASHEET.md           # "Datasheet for Datasets" (Gebru et al. 2021)
│
├── results/                   # Generated analysis outputs
│   ├── summary_stats_wmfc2010.json
│   └── summary_stats_wmf2008.json
│
└── paper/                     # Manuscript and its assets
    ├── manuscript.md          # The paper (IMRaD)
    ├── references.bib         # Bibliography (BibTeX)
    ├── tables/                # CSV tables (prefixed by dataset key)
    │   ├── wmfc2010_field_completeness.csv
    │   ├── wmfc2010_section_counts.csv
    │   ├── wmf2008_field_completeness.csv
    │   └── wmf2008_section_counts.csv
    └── figures/               # SVG figures (prefixed by dataset key)
        ├── wmfc2010_section_distribution.svg
        ├── wmfc2010_field_completeness.svg
        ├── wmf2008_section_distribution.svg
        └── wmf2008_field_completeness.svg
```

## Reproduction order

```bash
pip install -r requirements.txt
python src/01_extract_text.py wmfc2010    # children PDF  -> interim
python src/01_extract_text.py wmf2008     # general PDF   -> interim
python src/02_parse_wmfc2010.py           # -> 310 monographs
python src/03_parse_wmf2008.py            # -> 334 monographs
python src/04_make_stats.py               # -> tables, figures, summary stats
```

## Data flow

```
WMFc_2010.pdf ─01─> wmfc2010_pages.json ─02─> who_formulary_children_2010.{json,jsonl,csv} ─┐
WMF_2008.pdf  ─01─> wmf2008_pages.json  ─03─> who_formulary_2008.{json,jsonl,csv}          ─┴─04─> results/, tables/, figures/
```
