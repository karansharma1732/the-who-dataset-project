# WHO Model Formulary Datasets (2008 general + 2010 children)

A research project that converts two **WHO Model Formularies** from PDF into
structured, machine-readable datasets, with a reproducible pipeline, full
documentation, and a manuscript.

| Dataset | Source | Monographs | Sections | Notes |
|---------|--------|-----------:|---------:|-------|
| **WMFc 2010** | WHO Model Formulary for Children 2010 (2nd EMLc, 2009) | **310** | 27 | ATC codes, indications, interactions, renal/hepatic, references |
| **WMF 2008** | WHO Model Formulary 2008 (general/all-ages) | **334** | 27 | uses, description, core clinical fields |

- Combined: **644 monographs**. Anti-infective medicines dominate both (103 and
  106 monographs respectively).
- WMFc 2010: 283 distinct ATC codes; ~170,000 words. WMF 2008: ~137,000 words.

> ⚠️ **Not for clinical use.** These reflect the 2008/2010 editions and may
> contain extraction artifacts. Always consult the current WHO formulary and
> local guidelines.

> ⚠️ **Licensing.** Both WHO sources are licensed **CC BY-NC-SA 3.0 IGO**, so you
> **may** redistribute this repo publicly — provided you **attribute WHO**, keep
> it **non-commercial**, and license the **datasets under the same CC BY-NC-SA 3.0
> IGO** (ShareAlike). The **code** in `src/` is MIT. See
> [docs/COPYRIGHT.md](docs/COPYRIGHT.md) and [NOTICE](NOTICE).

## Repository layout

```
data/raw/        Immutable source PDFs (WMFc_2010.pdf, WMF_2008.pdf)
data/interim/    Per-page extracted text (<key>_pages.json)
data/processed/  Final datasets (JSON, JSONL, CSV)
src/             Pipeline: 01_extract → 02/03_parse → 04_stats
docs/            Copyright, data dictionary, methodology, datasheet, structure
results/         Generated summary statistics
paper/           Manuscript, references, tables, figures
```

Full map: [docs/DIRECTORY_STRUCTURE.md](docs/DIRECTORY_STRUCTURE.md).

## Quick start

```bash
pip install -r requirements.txt
python src/01_extract_text.py wmfc2010    # children PDF -> interim
python src/01_extract_text.py wmf2008     # general PDF  -> interim
python src/02_parse_wmfc2010.py           # -> 310 monographs
python src/03_parse_wmf2008.py            # -> 334 monographs
python src/04_make_stats.py               # -> results/, paper/tables/, paper/figures/
```

## The datasets

| File | Description |
|------|-------------|
| [data/processed/who_formulary_children_2010.json](data/processed/who_formulary_children_2010.json) · [.jsonl](data/processed/who_formulary_children_2010.jsonl) · [.csv](data/processed/who_formulary_children_2010.csv) | WMFc 2010, 310 monographs. |
| [data/processed/who_formulary_2008.json](data/processed/who_formulary_2008.json) · [.jsonl](data/processed/who_formulary_2008.jsonl) · [.csv](data/processed/who_formulary_2008.csv) | WMF 2008, 334 monographs. |

The two schemas overlap but differ (the 2008 formulary has no ATC codes or
references). See the schemas and field crosswalk in
[docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md).

## Documentation

- [Copyright & permitted use](docs/COPYRIGHT.md)
- [Data dictionary (both datasets)](docs/DATA_DICTIONARY.md)
- [Methodology (both parsers)](docs/METHODOLOGY.md)
- [Datasheet for Datasets](docs/DATASHEET.md)
- [Directory structure](docs/DIRECTORY_STRUCTURE.md)

## The paper

A draft manuscript (IMRaD) is in [paper/manuscript.md](paper/manuscript.md), with
[references.bib](paper/references.bib) and generated
[tables](paper/tables/)/[figures](paper/figures/). To build a PDF with Pandoc:

```bash
pandoc paper/manuscript.md --citeproc --bibliography=paper/references.bib \
       -o paper/manuscript.pdf
```

## Citing

See [CITATION.cff](CITATION.cff). Please cite **both** this work and the original
WHO publications (ISBN 978-92-4-159932-0 and 978-92-4-154765-9).

## License

Dual-licensed:
- **Code** (`src/`), original docs and figures: **MIT** ([LICENSE](LICENSE)).
- **Datasets** (`data/`, incl. the structured text) and the WHO PDFs:
  **CC BY-NC-SA 3.0 IGO**, as adaptations of WHO material — attribution +
  non-commercial + ShareAlike required. See [docs/COPYRIGHT.md](docs/COPYRIGHT.md)
  and [NOTICE](NOTICE).
