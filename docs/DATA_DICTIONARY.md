# Data Dictionary

This project ships **two related datasets**, one per source formulary. They share
several fields but are **not identical schemas**, because the two source
documents have different monograph layouts.

| Dataset | File stem | Records | Unit |
|---------|-----------|--------:|------|
| WHO Model Formulary for Children 2010 | `who_formulary_children_2010` | 310 | one drug monograph (drug + ATC entry) |
| WHO Model Formulary 2008 (general) | `who_formulary_2008` | 334 | one drug monograph |

Each is provided as `.json`, `.jsonl` and `.csv` in `data/processed/`.

---

## Dataset A — `who_formulary_children_2010` (310 records)

| # | Field | Type | Null? | Description |
|---|-------|------|-------|-------------|
| 1 | `id` | integer | no | Sequential id (1–310), document order. |
| 2 | `formulary` | string | no | `"WHO Model Formulary for Children 2010"`. |
| 3 | `name` | string | no | Drug / preparation name. |
| 4 | `atc_code` | string | no | ATC code(s); usually 7-char, sometimes group-level (`A10AB`) or multiple (`B03AA; B03AB`). |
| 5 | `section_no` | integer | no | WHO section number (1–29; 9 & 22 empty). |
| 6 | `section` | string | no | Section name. |
| 7 | `subsection` | string | yes | Subsection heading. |
| 8 | `dosage_forms` | list[string] | yes | Dosage form(s) and strengths. CSV: joined with ` \| `. |
| 9 | `special_notes` | string | yes | Naming / class-representative notes. |
| 10 | `warnings` | string | yes | Significant warnings/risks. |
| 11 | `indications` | string | no | Indications (from EMLc). |
| 12 | `contraindications` | string | yes | Contraindications. |
| 13 | `precautions` | string | yes | Precautions / monitoring. |
| 14 | `dose` | string | yes | Dosing by route, age band, frequency. |
| 15 | `renal_impairment` | string | yes | Advice in renal impairment. |
| 16 | `hepatic_impairment` | string | yes | Advice in hepatic impairment. |
| 17 | `adverse_effects` | string | yes | Adverse effects, graded by incidence where stated. |
| 18 | `interactions` | string | yes | Interactions; `*` marks hazardous combinations. |
| 19 | `notes` | string | yes | Administration / storage / patient advice. |
| 20 | `references` | string | no | References for the monograph. |
| 21 | `pdf_page` | integer | no | Start page in the source PDF. |

**Completeness** ([table](../paper/tables/wmfc2010_field_completeness.csv)):
indications & references 100%; adverse_effects 99.7%; renal/interactions 97.4%;
hepatic 96.5%; precautions 94.2%; dose 92.6%; notes 90.3%; dosage_forms 89.7%;
contraindications 82.3%; special_notes 65.2%; warnings 44.8%.

---

## Dataset B — `who_formulary_2008` (334 records)

The 2008 general formulary has a simpler layout: no ATC code, no separate
indications/interactions/references fields, and lowercase field labels.

| # | Field | Type | Null? | Description |
|---|-------|------|-------|-------------|
| 1 | `id` | integer | no | Sequential id (1–334), document order. |
| 2 | `formulary` | string | no | `"WHO Model Formulary 2008"`. |
| 3 | `name` | string | no | Drug / preparation name. |
| 4 | `section_no` | integer | no | WHO section number (1–27). |
| 5 | `section` | string | no | Section name. |
| 6 | `subsection` | string | yes | Subsection heading. |
| 7 | `dosage_forms` | list[string] | yes | Dosage form(s) and strengths. CSV: ` \| `-joined. |
| 8 | `description` | string | yes | Free-text descriptor preceding the fields (e.g. class-representative notes). |
| 9 | `uses` | string | no | Uses/indications (the 2008 equivalent of `indications`). |
| 10 | `contraindications` | string | yes | Contraindications. |
| 11 | `precautions` | string | yes | Precautions; interactions/pregnancy refer to source Appendices 1–3. |
| 12 | `dose` | string | yes | Dosing by route, patient group (ADULT/CHILD), frequency. |
| 13 | `adverse_effects` | string | yes | Adverse effects. |
| 14 | `pdf_page` | integer | no | Start page in the source PDF. |

**Completeness** ([table](../paper/tables/wmf2008_field_completeness.csv)):
dosage_forms & uses 100%; adverse_effects 97.0%; precautions 96.4%; dose 88.6%;
contraindications 75.1%; description 59.6%.

### Field crosswalk between the two datasets

| Concept | WMFc 2010 field | WMF 2008 field |
|---------|-----------------|----------------|
| Indications | `indications` | `uses` |
| Contraindications | `contraindications` | `contraindications` |
| Precautions | `precautions` | `precautions` |
| Dose | `dose` | `dose` |
| Adverse effects | `adverse_effects` | `adverse_effects` |
| Dosage forms | `dosage_forms` | `dosage_forms` |
| ATC code | `atc_code` | *(not present)* |
| Interactions | `interactions` | *(in source Appendix 1)* |
| Renal/Hepatic | `renal_impairment`, `hepatic_impairment` | *(in source Appendices 2–3)* |
| References | `references` | *(not present)* |

---

## Controlled vocabularies & notes

- **Sections** — WMFc 2010 populates 27 of 29 sections (9 & 22 deleted from the
  children's list); WMF 2008 covers sections 1–27.
- **`atc_code`** (Dataset A) — WHO ATC classification; 283 distinct codes.
- **Empty values** denote "not stated in the source", which is itself
  informative.

## Known limitations

- Text is from automated PDF extraction; long fields may contain minor wrapping
  artifacts. Validate against the source PDF for clinical use.
- Dashes/quotes normalised from the PDF encoding; rare accented characters in
  references may be imperfect.
- Dataset B monographs are detected by the drug-name→dosage-form pattern; a small
  number of grouped or unusually formatted entries may be merged or omitted (334
  detected vs ~377 `Uses:` mentions, some of which are sub-uses within a single
  monograph). See [METHODOLOGY.md](METHODOLOGY.md).
