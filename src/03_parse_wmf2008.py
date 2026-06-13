"""Parse the WHO Model Formulary 2008 (general) into a structured dataset.

The 2008 formulary uses a different monograph layout from the 2010 children's
edition: there is no ``ATC code:`` anchor. Each entry is a drug-name line
followed by one or more dosage-form lines, optional descriptive text, and a set
of lowercase-labelled fields (Uses, Contraindications, Precautions, Dose,
Adverse effects). Monographs are therefore detected by the
**drug-name -> dosage-form** adjacency and validated by the presence of a
``Uses:`` or ``Dose:`` field.
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "data" / "interim" / "wmf2008_pages.json"
OUT_DIR = ROOT / "data" / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)
STEM = "who_formulary_2008"
FORMULARY = "WHO Model Formulary 2008"

# Monographs span PDF pages 25-512; Appendix 1 begins at 513.
FIRST_PAGE, LAST_PAGE = 25, 512

SECTIONS = {
    1: "Anaesthetics",
    2: "Analgesics, antipyretics, NSAIMs, medicines for gout and DMARDs",
    3: "Antiallergics and medicines used in anaphylaxis",
    4: "Antidotes and other substances used in poisonings",
    5: "Anticonvulsants/antiepileptics",
    6: "Anti-infective medicines",
    7: "Antimigraine medicines",
    8: "Antineoplastic, immunosuppressives and palliative care medicines",
    9: "Antiparkinsonism medicines",
    10: "Medicines affecting the blood",
    11: "Blood products and plasma substitutes",
    12: "Cardiovascular medicines",
    13: "Dermatological medicines (topical)",
    14: "Diagnostic agents",
    15: "Disinfectants and antiseptics",
    16: "Diuretics",
    17: "Gastrointestinal medicines",
    18: "Hormones, other endocrine medicines and contraceptives",
    19: "Immunologicals",
    20: "Muscle relaxants (peripherally-acting) and cholinesterase inhibitors",
    21: "Ophthalmological preparations",
    22: "Oxytocics and antioxytocics",
    23: "Peritoneal dialysis solution",
    24: "Psychotherapeutic medicines",
    25: "Medicines acting on the respiratory tract",
    26: "Solutions correcting water, electrolyte and acid-base disturbances",
    27: "Vitamins and minerals",
}

# Lowercase field labels in the 2008 monographs.
FIELD_LABELS = [
    ("uses", "Uses"),
    ("contraindications", "Contraindications"),
    ("precautions", "Precautions"),
    ("dose", "Dose"),
    ("adverse_effects", "Adverse effects"),
]
EXTRA_LABELS = ["Warnings", "Cautions", "Important", "Counselling",
                "Renal impairment", "Hepatic impairment", "Interactions",
                "Administration", "Reconstitution", "Overdosage"]

FOOTER_RE = re.compile(r"^\s*\d*\s*WHO Model Formulary 2008\s*\d*\s*$")
HEADER_RE = re.compile(r"^(\d{1,2}(?:\.\d{1,3})*)[.:]?\s+[A-Za-z(]")
FORM_RE = re.compile(
    r"^(Tablet|Capsule|Caplet|Oral liquid|Oral solid|Oral powder|Oral|Injection|"
    r"Injectable|Powder for|Solution|Inhalation|Cream|Ointment|Suppositor|Pessar|"
    r"Powder|Eye|Ear|Suspension|Syrup|Gel|Lotion|Patch|Drops|Granule|Gas|Liquid|"
    r"Spray|Implant|Concentrate|Infusion|Lozenge|Paste|Sachet|Mouthwash|Foam|"
    r"Enema|Vaccine|Immunoglobulin|Volatile|Aqueous|Oily|Dental|Intravenous fluid|"
    r"Topical|Mixture|Elixir|Tincture|Effervescent|Dispersible|Modified-release|"
    r"Vaginal|Antivenom)\b",
    re.IGNORECASE,
)
ALL_LABEL_RE = re.compile(
    r"^(Uses|Contraindications|Precautions|Dose|Adverse effects|" +
    "|".join(EXTRA_LABELS) + r")\b[^:]*:", re.IGNORECASE)

REPLACEMENTS = {"�": "-", "–": "-", "—": "-", "’": "'",
                "‘": "'", "“": '"', "”": '"'}


def clean_text(s: str) -> str:
    for bad, good in REPLACEMENTS.items():
        s = s.replace(bad, good)
    return re.sub(r"[ \t]+", " ", s).strip()


def is_namelike(s: str) -> bool:
    if not s or len(s) > 46:
        return False
    if not re.match(r"^[A-Z][A-Za-z]", s):
        return False
    if s.isupper():
        return False
    if s.endswith(":") or s.endswith("."):
        return False
    if ALL_LABEL_RE.match(s) or FORM_RE.match(s):
        return False
    return True


def load_body_lines():
    pages = json.loads(PAGES.read_text(encoding="utf-8"))
    pd = {p["page"]: p["text"] for p in pages}
    last_section, last_sub = 1, None
    out = []
    for pno in range(FIRST_PAGE, LAST_PAGE + 1):
        lines = pd.get(pno, "").split("\n")
        i = 0
        head = []
        while i < len(lines):
            s = lines[i].strip()
            if not s:
                i += 1
                continue
            m = HEADER_RE.match(s)
            if m and 1 <= int(m.group(1).split(".")[0]) <= 27:
                head.append(s)
                i += 1
            else:
                break
        # update section/subsection from header lines
        for h in head:
            m = HEADER_RE.match(h)
            num = m.group(1)
            top = int(num.split(".")[0])
            last_section = top
            if "." in num:
                last_sub = clean_text(h)
        for ln in lines[i:]:
            if FOOTER_RE.match(ln):
                continue
            # inline subsection heading updates context too
            s = ln.strip()
            m = HEADER_RE.match(s)
            if m and "." in m.group(1) and 1 <= int(m.group(1).split(".")[0]) <= 27 \
                    and len(s) < 60:
                last_sub = clean_text(s)
            out.append((pno, last_section, last_sub, ln))
    return out


def split_field_label(line):
    for key, label in FIELD_LABELS:
        m = re.match(rf"^{label}\b[^:]*:\s*(.*)$", line.strip(), re.IGNORECASE)
        if m:
            return key, m.group(1)
    return None, None


def main():
    body = load_body_lines()
    texts = [b[3] for b in body]

    def next_ne(i):
        j = i + 1
        while j < len(texts) and not texts[j].strip():
            j += 1
        return j

    # forward name detection
    name_pos = []
    for i, ln in enumerate(texts):
        s = ln.strip()
        if not is_namelike(s):
            continue
        j = next_ne(i)
        if j < len(texts) and FORM_RE.match(texts[j].strip()):
            name_pos.append(i)

    records = []
    for idx, start in enumerate(name_pos):
        end = name_pos[idx + 1] if idx + 1 < len(name_pos) else len(body)
        block = texts[start + 1:end]
        # require a real monograph (has Uses or Dose)
        if not any(re.match(r"^(Uses|Dose)\b[^:]*:", b.strip(), re.IGNORECASE)
                   for b in block):
            continue

        name = clean_text(texts[start])
        _, sec, sub, _ = body[start]

        fields = {key: [] for key, _ in FIELD_LABELS}
        preamble, current = [], None
        for ln in block:
            key, remainder = split_field_label(ln)
            if key is not None:
                current = key
                if remainder:
                    fields[current].append(remainder)
            elif current is not None:
                fields[current].append(ln)
            else:
                preamble.append(ln)

        dosage_forms, desc = [], []
        for ln in preamble:
            s = ln.strip()
            if not s:
                continue
            (dosage_forms if FORM_RE.match(s) else desc).append(clean_text(s))

        rec = {
            "id": len(records) + 1,
            "formulary": FORMULARY,
            "name": name,
            "section_no": sec,
            "section": SECTIONS.get(sec, ""),
            "subsection": sub or "",
            "dosage_forms": dosage_forms,
            "description": clean_text(" ".join(desc)),
            "pdf_page": body[start][0],
        }
        for key, _ in FIELD_LABELS:
            rec[key] = clean_text(" ".join(fields[key])) if fields[key] else ""
        records.append(rec)

    # ---- write outputs ----
    (OUT_DIR / f"{STEM}.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    with (OUT_DIR / f"{STEM}.jsonl").open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    cols = ["id", "formulary", "name", "section_no", "section", "subsection",
            "dosage_forms", "description", "uses", "contraindications",
            "precautions", "dose", "adverse_effects", "pdf_page"]
    with (OUT_DIR / f"{STEM}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in records:
            row = dict(r)
            row["dosage_forms"] = " | ".join(r["dosage_forms"])
            w.writerow({c: row.get(c, "") for c in cols})

    print(f"Parsed {len(records)} monographs (WMF 2008).")
    return records


if __name__ == "__main__":
    main()
