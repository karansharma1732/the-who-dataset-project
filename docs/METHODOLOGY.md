# Methodology

This document describes how the two structured datasets were produced from their
source PDFs, so that the pipeline is fully reproducible and its limitations are
explicit. The two formularies have **different monograph layouts** and therefore
use **two parsers** (`src/02_parse_wmfc2010.py` and `src/03_parse_wmf2008.py`)
sharing a common extraction step (`src/01_extract_text.py`).

| Dataset | Source PDF | Parser | Records |
|---------|-----------|--------|--------:|
| WMFc 2010 (children) | `data/raw/WMFc_2010.pdf` (510 pp.) | `02_parse_wmfc2010.py` | 310 |
| WMF 2008 (general) | `data/raw/WMF_2008.pdf` (644 pp.) | `03_parse_wmf2008.py` | 334 |

## 1. Source acquisition

The *WHO Model Formulary for Children 2010* (ISBN 978 92 4 159932 0) is a
510-page PDF distributed via the WHO Institutional Repository for Information
Sharing (IRIS), handle `10665/44309`. The *WHO Model Formulary 2008* (ISBN
978 92 4 154765 9) is the 644-page general/all-ages companion. Both are stored,
unmodified, under `data/raw/` and treated as immutable. Both are licensed
**CC BY-NC-SA 3.0 IGO** (see [COPYRIGHT.md](COPYRIGHT.md)).

## 2. Text extraction (`src/01_extract_text.py`)

- Library: **pdfplumber** (`extract_text`, `x_tolerance=1.5`).
- Output: `data/interim/<key>_pages.json`, one `{page, text}` object per page,
  where `<key>` is `wmfc2010` or `wmf2008`.
- We deliberately keep page boundaries to enable header/footer handling and to
  record provenance (`pdf_page`) for every monograph.

# Part I — WMFc 2010 (children)

## 3. Document model

By inspecting the front matter ("How to use the WMFC", pp. xii–xiv) and many
monograph pages, we established the following structure:

- Front matter occupies PDF pages 1–19; the **Index** begins at PDF page 519.
  Monographs therefore lie in **PDF pages 20–518**.
- Every monograph is anchored by a **drug-name line immediately followed by an
  `ATC code:` line**.
- Between the ATC line and the first labelled field sit **dosage-form / strength
  lines** (and, occasionally, an unlabelled warning).
- The body is a fixed, ordered set of **labelled fields**: Special Notes,
  Warnings, Indications, Contraindications, Precautions, Dose, Renal impairment,
  Hepatic impairment, Adverse effects, Interactions with other medicines, Notes,
  References.
- Every page carries a **running header** (section/subsection, e.g.
  `1.1 General anaesthetics and oxygen`) and a **footer**
  (`WHO Model Formulary for Children 2010` + page number).

## 4. Parsing (`src/02_parse_monographs.py`)

1. **Page-level cleaning.** For each monograph page we strip the footer line and
   the leading running-header line(s). Before discarding a header we parse its
   numeric prefix to maintain the current **section / subsection** context, so
   no structural information is lost.
2. **Section mapping.** Section numbers (1–29) are mapped to names from the table
   of contents. Each monograph inherits the section/subsection of the page on
   which its name appears.
3. **Monograph segmentation.** We scan the cleaned line stream for `ATC code:`
   lines; the preceding non-empty line is the **drug name**. Each ATC line opens
   a new record that runs until the next drug name (or end of corpus).
4. **Field segmentation.** Within a record, lines beginning with a known field
   label (allowing an optional parenthetical before the colon, e.g.
   `Interactions with other medicines (* indicates severe):`) start a new field;
   subsequent lines accumulate into the current field.
5. **Preamble classification.** Lines between the ATC code and the first field
   label are classified as **dosage forms** (matched against a list of dosage-
   form keywords: Tablet, Capsule, Injection, Oral, Inhalation, …) or, failing
   that, prepended to **warnings**.
6. **Normalisation.**
   - ATC codes are upper-cased — the PDF font renders some uppercase `E` glyphs
     as lowercase `e` (e.g. `M01Ae01` → `M01AE01`).
   - Mojibake dashes/quotes (`–`, `—`, curly quotes, the `�` replacement
     character) are normalised to ASCII equivalents; runs of whitespace are
     collapsed.

## 5. Outputs

`src/02_parse_monographs.py` writes three representations of the same 310
records: pretty JSON, JSONL (one record per line), and a flat CSV (list fields
joined with ` | `). See [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 6. Validation

- **Coverage.** 310 monographs across the 27 populated WHO sections. Sections 9
  and 22, confirmed by the source to be "deleted from the 2nd WHO Model List of
  Essential Medicines for Children", correctly yield zero monographs.
- **Anchor integrity.** `indications` and `references` are populated for 100% of
  records; `adverse_effects` for 99.7%. High coverage of the anchor and bracket
  fields indicates clean segmentation.
- **ATC validity.** After normalisation, every record carries a valid ATC code;
  the 18 non-7-character codes are legitimate group-level or multi-substance
  codes (e.g. `A10AB`, `B03AA; B03AB`).
- **Spot checks.** Individual monographs (e.g. Halothane, Ketamine, Oxygen) were
  compared field-by-field against the PDF.

# Part II — WMF 2008 (general)

## 8. Document model

The 2008 general formulary uses a **different, simpler layout** with no
`ATC code:` anchor. Each monograph is:

- a **drug-name line** (e.g. `Ketamine`), followed by
- one or more **dosage-form / strength lines** (`Injection: 50 mg ...`),
- optional **descriptive text**, then
- lowercase-labelled fields: **Uses, Contraindications, Precautions, Dose,
  Adverse effects** (interactions, pregnancy and renal/hepatic advice are
  delegated to source Appendices 1–3 rather than per-monograph fields).

Monographs occupy PDF pages 25–512; Appendix 1 (Interactions) begins at page 513.

## 9. Parsing (`src/03_parse_wmf2008.py`)

1. **Page-level cleaning.** Strip footers (`WHO Model Formulary 2008` + page no.)
   and numbered page-top running headers, tracking section/subsection context.
2. **Monograph detection.** Because there is no ATC anchor, a monograph start is
   detected by the **drug-name → dosage-form adjacency**: a short, title-case,
   non-label line whose next non-empty line begins with a dosage-form keyword.
3. **Validation filter.** A candidate is accepted only if its block (up to the
   next candidate) contains a `Uses:` or `Dose:` field. This removes subsection
   headings that happen to precede a form-like line (e.g. "Surface anaesthesia"
   followed by "Topical preparations …").
4. **Field segmentation.** Lines beginning with a known lowercase label start a
   new field; the name→first-label preamble is split into `dosage_forms`
   (keyword-matched) and `description`.
5. **Normalisation.** Mojibake dashes/quotes normalised; whitespace collapsed.

## 10. Validation (WMF 2008)

- **Coverage.** 334 monographs across sections 1–27; `uses` and `dosage_forms`
  100% populated, `adverse_effects` 97.0%, `precautions` 96.4%.
- **Count check.** 334 detected vs ~377 `Uses:` mentions; the difference is
  largely sub-uses within grouped monographs and a few unusually formatted
  entries. The drug-name→form heuristic favours precision over recall.
- **Spot checks.** Halothane, Ketamine, Imipenem + cilastatin and others were
  compared against the PDF.

# Part III — Threats to validity / limitations (both datasets)

- Automated extraction can introduce line-wrap artifacts inside long fields.
- Subsection attribution relies on page-top running headers; a subsection that
  both starts and ends mid-page could in principle be mis-attributed (not
  observed in spot checks).
- For WMF 2008, the name→form detection trades recall for precision: a small
  number of grouped/atypical entries may be merged or omitted.
- Rare accented characters in reference/author lists may be imperfectly recovered.
- The datasets reflect the **2008/2010** editions and must not be read as current
  clinical guidance.
