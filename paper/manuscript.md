---
title: "Structuring the WHO Model Formularies: Machine-Readable Datasets of the 2008 General and 2010 Children's Editions"
author:
  - name: "[Author Name]"
    affiliation: "[Affiliation]"
    email: "dheeraj.sonkhla15@gmail.com"
date: "2026"
keywords: [essential medicines, paediatric pharmacology, WHO formulary, clinical NLP, dataset, ATC classification]
abstract: |
  The WHO Model Formularies are the authoritative narrative companions to the WHO
  Model Lists of Essential Medicines, yet they exist only as long-form PDFs that
  resist computational analysis. We present two structured, machine-readable
  datasets covering the **WHO Model Formulary for Children 2010** (310 monographs)
  and the **WHO Model Formulary 2008** (general/all-ages; 334 monographs) — 644
  monographs in total. Each monograph is decomposed into typed fields spanning
  identification (name; ATC code where available), classification (WHO
  section/subsection), dosage forms, and the narrative clinical fields of each
  edition (indications/uses, contraindications, precautions, dosing, adverse
  effects, and — for the children's edition — renal and hepatic impairment,
  interactions, warnings and references). We describe two reproducible rule-based
  parsers tailored to the two editions' differing layouts, and report a
  corpus-level characterisation. Anti-infective medicines dominate both editions
  (33% and 32% of monographs); the children's edition spans 283 distinct ATC
  codes and ~170,000 words of clinical text, the general edition ~137,000 words.
  Anchor fields are near-complete (indications/uses populated for 100% of
  monographs). Both sources are licensed CC BY-NC-SA 3.0 IGO, and we release the
  datasets under the same licence. We discuss applications in drug-information
  retrieval, knowledge-base construction, paediatric-vs-general formulary
  comparison, and clinical-NLP benchmarking.
---

# 1. Introduction

Access to reliable, age-appropriate dosing information is a cornerstone of safe
pharmacotherapy. In response to the 2007 World Health Assembly resolution
*"Better Medicines for Children"* [@wha2007better], the World Health Organization
(WHO) maintains the Model List of Essential Medicines (EML) and its paediatric
counterpart (EMLc), each accompanied by a **Model Formulary** that provides, for
every essential medicine, guidance on indications, dosing, contraindications,
precautions, adverse effects and interactions [@who2008wmf; @who2010wmfc].

Despite their importance, these formularies are published only as long-form PDFs
(510 and 644 pages). This format suits human reading but is opaque to
computation: it cannot be queried, aggregated, linked to other drug knowledge
bases, or used to train and evaluate natural-language-processing (NLP) systems
without substantial manual effort. As interest grows in computable
representations of essential-medicine policy and in clinical NLP for
low-resource settings, the absence of structured versions of these resources is
a concrete gap.

**Contributions.** This paper makes three contributions:

1. **Two structured datasets** — the WHO Model Formulary for Children 2010 (310
   monographs) and the WHO Model Formulary 2008 (334 monographs) — released in
   JSON, JSONL and CSV with documented schemas and a field crosswalk.
2. **Two reproducible rule-based parsers** tailored to the editions' different
   monograph layouts (an ATC-anchored parser for the children's edition; a
   name→dosage-form parser for the general edition), with a transparent account
   of their design and limitations.
3. A **corpus-level characterisation and comparison** of the two formularies —
   coverage by WHO section, ATC diversity, field completeness and text volume.

# 2. Background and related work

The 2010 children's formulary is based on the 2nd EMLc (2009); the 2008 general
formulary on the 15th EML (2007) [@who2008wmf; @who2009emlc]. Both organise
medicines into WHO Model List sections and describe each medicine in a
stereotyped monograph. The children's edition additionally classifies children
by age band (neonate 0–28 days; infant 1–12 months; child 1–12 years) and doses
predominantly in mg/kg, using body-surface-area formulae where appropriate
[@mosteller1987bsa].

Structuring clinical reference texts is an established theme in biomedical
informatics. The WHO ATC classification [@whocc_atc] provides a standard backbone
for organising and linking drug entities, which we preserve as a first-class
field where the source supplies it. We follow community norms for dataset
documentation — *Datasheets for Datasets* [@gebru2021datasheets] — to make
provenance and intended use explicit (`docs/DATASHEET.md`).

# 3. Source material

| Property | WMFc 2010 (children) | WMF 2008 (general) |
|----------|----------------------|--------------------|
| Basis | 2nd EMLc (2009) | 15th EML (2007) |
| Publisher | WHO, Geneva | WHO, Geneva |
| ISBN | 978-92-4-159932-0 | 978-92-4-154765-9 |
| Extent (PDF) | 510 pp. | 644 pp. |
| Monograph pages | 20–518 | 25–512 |
| Licence | CC BY-NC-SA 3.0 IGO | CC BY-NC-SA 3.0 IGO |

# 4. Methods

We summarise the pipeline here; full detail is in `docs/METHODOLOGY.md`.

**Extraction.** Per-page text was extracted from both PDFs with `pdfplumber`
(`x_tolerance = 1.5`), preserving page boundaries for provenance and
header/footer handling.

**Children's edition (ATC-anchored).** Each monograph is anchored by a drug-name
line immediately followed by an `ATC code:` line; dosage-form lines and a fixed,
ordered set of labelled fields (Special Notes, Warnings, Indications,
Contraindications, Precautions, Dose, Renal impairment, Hepatic impairment,
Adverse effects, Interactions, Notes, References) follow. We strip footers and
running headers (parsing their numeric prefixes to track section/subsection),
segment monographs at `ATC code:` anchors, segment fields by labelled headings,
and normalise ATC codes (repairing an `E`→`e` font artifact) and Unicode
punctuation.

**General edition (name→form).** The 2008 edition has no ATC anchor and uses
lowercase field labels (Uses, Contraindications, Precautions, Dose, Adverse
effects). We detect monographs by the **drug-name → dosage-form adjacency** and
accept a candidate only if its block contains a `Uses:` or `Dose:` field,
filtering out subsection headings. Preamble lines are split into dosage forms and
free-text description.

**Outputs.** 310 + 334 records are emitted as JSON, JSONL and CSV; a statistics
script produces the tables and figures below.

# 5. Results

## 5.1 Coverage

The datasets contain **310** (children) and **334** (general) monographs. The
children's edition populates 27 of 29 sections — sections 9 (Antiparkinsonism)
and 22 (Oxytocics), correctly empty, were deleted from the 2nd EMLc; the general
edition spans sections 1–27. Both distributions are dominated by infectious
disease (Figures 1a–b; `paper/tables/*_section_counts.csv`):

| Section | WMFc 2010 | WMF 2008 |
|---------|----------:|---------:|
| 6 Anti-infective medicines | 103 | 106 |
| 8 Antineoplastic / palliative care | 34 | 22 |
| 19 Immunologicals | 26 | 10 |
| 13 Dermatological (topical) | 17 | 20 |

Anti-infective medicines alone account for **33%** (children) and **32%**
(general) of all monographs, reflecting the burden of communicable disease.

![Monographs per WHO section — WMFc 2010](figures/wmfc2010_section_distribution.svg)

![Monographs per WHO section — WMF 2008](figures/wmf2008_section_distribution.svg)

## 5.2 ATC diversity (children's edition)

The 310 children's monographs carry **283 distinct ATC codes**. Most are full
7-character codes; 18 are legitimate group-level codes (e.g. `A10AB` for soluble
insulin) or multi-substance entries (e.g. `B03AA; B03AB`), retained verbatim. The
2008 edition does not print ATC codes per monograph.

## 5.3 Field completeness

Anchor fields are highly complete in both editions, evidencing clean
segmentation (Figures 2a–b; `paper/tables/*_field_completeness.csv`):

| Field | WMFc 2010 | WMF 2008 |
|-------|----------:|---------:|
| Indications / Uses | 100.0% | 100.0% |
| Dosage forms | 89.7% | 100.0% |
| Adverse effects | 99.7% | 97.0% |
| Precautions | 94.2% | 96.4% |
| Dose | 92.6% | 88.6% |
| Contraindications | 82.3% | 75.1% |

Lower coverage for some fields reflects the sources themselves (the field is
genuinely absent for many drugs), not parsing failure.

![Field completeness — WMFc 2010](figures/wmfc2010_field_completeness.svg)

![Field completeness — WMF 2008](figures/wmf2008_field_completeness.svg)

## 5.4 Text volume

The narrative fields total **~170,000 words** (children) and **~137,000 words**
(general). *Dose*, *adverse effects*, *precautions* and (children's edition)
*interactions* are the largest fields, making the datasets substantial corpora
for clinical NLP relative to their compact record counts.

# 6. Discussion

**Applications.** The datasets enable (i) structured drug-information retrieval
and question answering over essential medicines; (ii) construction and enrichment
of drug knowledge bases keyed on ATC; (iii) **paediatric-versus-general
comparison** — e.g. differences in dosing guidance, contraindication coverage, or
therapeutic-area composition between the EMLc and EML; and (iv) a benchmark for
PDF-to-structure and clinical information-extraction methods, since the regular
monograph schemas provide natural ground truth.

**Why rule-based.** Both formularies are strongly templated, making transparent,
auditable rule-based parsers preferable to opaque learned models: every field is
traceable to source lines, and errors are inspectable and correctable. The two
editions required distinct strategies (ATC anchor vs name→form), illustrating how
layout drives extraction design.

**Limitations.** The data reflect the 2008/2010 editions and **must not be used
for clinical decisions**. Automated extraction can introduce line-wrap artifacts
in long fields; subsection attribution relies on page-top headers; and the 2008
name→form heuristic trades recall for precision (334 monographs detected vs ~377
`Uses:` mentions, some being sub-uses within grouped monographs). We mitigate
these by retaining the raw per-page text and spot-checking representative
monographs.

**Ethical and legal considerations.** Both WHO sources are licensed under
**CC BY-NC-SA 3.0 IGO** (per the WHO IRIS/publications records), permitting
non-commercial redistribution and adaptation with attribution. We therefore
release the datasets — adaptations — under the **same** licence (ShareAlike),
with the required WHO attribution and adaptation disclaimer; the original
extraction code is separately MIT-licensed [@ccbyncsa3igo] (see
`docs/COPYRIGHT.md` and `NOTICE`).

# 7. Conclusion

We released two structured, machine-readable renderings of the WHO Model
Formularies — 310 children's monographs and 334 general monographs, 644 in total —
together with reproducible parsers and a comparative corpus characterisation. The
resource lowers the barrier to computational work on essential medicines, and on
paediatric-versus-general comparison, while respecting the copyright of the
underlying WHO publications.

# Availability

This repository is dual-licensed: the original extraction code under the **MIT
License**, and the datasets (adaptations of WHO material) under **CC BY-NC-SA 3.0
IGO**, matching the source licences. See `docs/COPYRIGHT.md` and `NOTICE`.

# References
