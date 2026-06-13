# Copyright, Licensing and Permitted Use

> **Short version:** The WHO Model Formulary for Children 2010 is available under
> the **Creative Commons Attribution-NonCommercial-ShareAlike 3.0 IGO licence
> (CC BY-NC-SA 3.0 IGO)**. You **may redistribute and adapt it publicly** —
> including pushing this repository to a public git remote — provided you (1)
> **attribute WHO**, (2) use it **non-commercially**, and (3) license your
> **adaptation (the dataset) under the same CC BY-NC-SA 3.0 IGO** licence
> (ShareAlike). The original **code** in `src/` is independent software and is
> released under the **MIT License**.

## 1. The source publication

| | |
|---|---|
| Title | WHO Model Formulary for Children 2010 |
| Publisher | World Health Organization, Geneva |
| Year | 2010 |
| ISBN | 978 92 4 159932 0 |
| Based on | 2nd WHO Model List of Essential Medicines for Children (2009) |
| **Licence** | **CC BY-NC-SA 3.0 IGO** |
| Licence URL | https://creativecommons.org/licenses/by-nc-sa/3.0/igo/ |
| Record | https://iris.who.int/handle/10665/44309 — https://www.who.int/publications/i/item/9789241599320 |

> **Note on the printed notice.** The PDF's interior copyright page (p. ii) still
> reads *"© World Health Organization 2010. All rights reserved."* WHO
> subsequently **relicensed** much of its back-catalogue under CC BY-NC-SA 3.0
> IGO, and the **authoritative WHO IRIS / publications record for this title now
> states CC BY-NC-SA 3.0 IGO**. We rely on the current WHO record.

## 2. What the licence lets you do

Under CC BY-NC-SA 3.0 IGO you **may**:

- **Copy and redistribute** the work in any medium or format (push the dataset
  and PDF to a public repository, mirror it, etc.).
- **Adapt** it — remix, transform and build upon it (e.g. produce this
  structured dataset).

…**subject to three conditions:**

| Condition | What it requires of this project |
|---|---|
| **BY — Attribution** | Credit WHO using the suggested citation and the *adaptation* disclaimer in [§4](#4-required-attribution--how-to-credit-who). Do **not** imply WHO endorsement; do **not** use the WHO logo. |
| **NC — NonCommercial** | The dataset and PDF may not be used for **commercial** purposes (e.g. sold, or bundled into a paid product). Academic research, teaching and non-commercial publication are fine. |
| **SA — ShareAlike** | Because the dataset is an **adaptation** of WHO text, it must be distributed under the **same licence, CC BY-NC-SA 3.0 IGO** (or a compatible one). It **cannot** be released as MIT, CC0, or proprietary. |

## 3. How this repository is licensed (dual licence)

| Part of the repo | Licence | Why |
|---|---|---|
| `src/**` (extraction & parsing code) | **MIT** ([LICENSE](../LICENSE)) | Independently authored software; not an adaptation of the WHO text. |
| `data/raw/WMFc_2010.pdf` | **CC BY-NC-SA 3.0 IGO** | The WHO work itself. |
| `data/interim/**`, `data/processed/**` (extracted & structured text) | **CC BY-NC-SA 3.0 IGO** | These contain verbatim WHO text → **adaptations**, so ShareAlike applies. |
| `docs/**`, `paper/**`, `results/**`, figures, schema | **MIT** for our original prose/figures; any **embedded WHO excerpts** remain CC BY-NC-SA 3.0 IGO and must be attributed. | Mixed: our writing is ours; quoted WHO content stays under WHO's licence. |

See the root [`NOTICE`](../NOTICE) file for the attribution that must travel with
the data.

## 4. Required attribution / how to credit WHO

**Suggested citation (use this wherever the data is distributed):**

> World Health Organization. *WHO Model Formulary for Children 2010.* Geneva:
> World Health Organization; 2010. Licence: CC BY-NC-SA 3.0 IGO.

**Adaptation disclaimer (required because this dataset adapts the work):**

> This dataset is an adaptation of an original work by the World Health
> Organization (WHO): *WHO Model Formulary for Children 2010* (Geneva: WHO; 2010;
> licensed under CC BY-NC-SA 3.0 IGO). Views and opinions expressed in the
> adaptation are the sole responsibility of the author(s) of the adaptation and
> are not endorsed by WHO. WHO is not responsible for the content or accuracy of
> this adaptation.

**Also required by the IGO licence:**

- No suggestion of WHO endorsement of any organization, product or service.
- The **WHO logo may not be used**.
- Any **third-party material** in the work (e.g. some figures/tables) may need
  separate permission; responsibility for clearing such rests with the reuser.
- Disputes under the licence are handled per **WIPO** mediation rules.

## 5. Practical guidance

| Action | Status |
|---|---|
| Push this repo (code + dataset + PDF) to a **public** remote | ✅ Allowed — keep attribution + ShareAlike + non-commercial. |
| Release the dataset on Zenodo / HuggingFace / GitHub | ✅ Allowed — label it **CC BY-NC-SA 3.0 IGO** and include the [`NOTICE`](../NOTICE). |
| Publish a research paper using the dataset | ✅ Allowed (non-commercial). Cite WHO as in §4. |
| License *your dataset* as MIT/CC0/proprietary | ❌ Not allowed — ShareAlike requires CC BY-NC-SA 3.0 IGO. |
| Sell the dataset, or include it in a paid/commercial product | ❌ Not allowed — NonCommercial. Contact permissions@who.int for other terms. |
| Use the WHO name/logo to imply endorsement | ❌ Not allowed. |

## 6. Disclaimer

This document is informational, not legal advice. The binding terms are those of
the CC BY-NC-SA 3.0 IGO licence:
https://creativecommons.org/licenses/by-nc-sa/3.0/igo/legalcode. For commercial
use or anything outside the licence, contact WHO Press (permissions@who.int).
