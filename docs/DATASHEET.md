# Datasheet for the WHO Model Formulary Datasets

Following *Datasheets for Datasets* (Gebru et al., 2021). This standardises the
provenance, composition and intended use of the datasets. The project releases
**two datasets**: **WMFc 2010** (children, 310 monographs) and **WMF 2008**
(general/all-ages, 334 monographs).

## Motivation

- **For what purpose were the datasets created?** To turn the narrative WHO Model
  Formularies (the 2010 children's edition and the 2008 general edition) into
  structured, machine-readable corpora that support computational analysis of
  essential-medicine information (dosing, interactions, adverse effects), enable
  comparison between the paediatric and general formularies, and serve as a
  benchmark for document structuring / clinical NLP.
- **Who created it and on whose behalf?** Compiled by the repository author for
  research/educational purposes. The underlying content is authored and
  copyrighted by the **World Health Organization** (see
  [COPYRIGHT.md](COPYRIGHT.md)).
- **Funding.** None declared.

## Composition

- **What do the instances represent?** Each instance is one **drug monograph**
  from a WHO formulary.
- **How many instances?** WMFc 2010: **310** monographs (27 sections). WMF 2008:
  **334** monographs (sections 1–27). Total **644**.
- **What data does each instance contain?** WMFc 2010 has 21 fields including
  `atc_code`, indications, interactions, renal/hepatic impairment, references.
  WMF 2008 has 14 fields (`uses`, `description`, and core clinical fields; no ATC
  or references). A field crosswalk and full schemas are in
  [DATA_DICTIONARY.md](DATA_DICTIONARY.md).
- **Is any information missing?** Yes, by design — empty fields denote
  "not stated in the source". Coverage is reported per field in
  `paper/tables/<key>_field_completeness.csv`.
- **Are the datasets self-contained?** Each derives entirely from one public
  document. Both source PDFs are included under `data/raw/`.
- **Does it contain confidential / personal data?** No. It contains no patient
  data; only published clinical drug information.

## Collection process

- **How was the data acquired?** Programmatic text extraction (pdfplumber) from
  the official WHO PDF, followed by rule-based parsing. See
  [METHODOLOGY.md](METHODOLOGY.md).
- **Over what timeframe?** The source reflects the **2010** edition (2nd EMLc,
  2009). The extraction was performed in 2026.
- **Sampling.** None — the full formulary was processed (a census, not a sample).

## Preprocessing / cleaning / labelling

- Header/footer stripping, field segmentation by labelled headings, ATC
  upper-casing, and Unicode dash/quote normalisation. The raw extracted text is
  retained at `data/interim/pages.json`, so all steps are reversible.

## Uses

- **Suitable uses:** structure/IE research, drug-information retrieval,
  knowledge-base construction, descriptive pharmacoepidemiology of the EMLc,
  teaching, and as a parsing benchmark.
- **Out-of-scope / cautioned uses:** ⚠️ **Not for clinical decision-making.**
  The data is from 2010 and may contain extraction artifacts; always consult the
  current WHO formulary and local guidelines. Do not use to make dosing
  decisions for real patients.

## Distribution

- **Can the dataset be redistributed?** Yes, non-commercially. The WHO source is
  licensed **CC BY-NC-SA 3.0 IGO**, so the dataset (an adaptation) may be
  redistributed under the **same** licence with attribution to WHO and the
  adaptation disclaimer. It may **not** be used commercially or relicensed away
  from CC BY-NC-SA 3.0 IGO (ShareAlike). The original code is MIT-licensed. See
  [COPYRIGHT.md](COPYRIGHT.md) and [../NOTICE](../NOTICE).

## Maintenance

- **Who maintains it?** The repository author.
- **Will it be updated?** It is tied to the 2010 edition; structural fixes may be
  released, but content tracks the fixed source.
- **How to contribute / report errors?** Open an issue or contact the maintainer
  (see [CITATION.cff](../CITATION.cff)).
