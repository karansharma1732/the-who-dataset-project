"""Parse the WHO Model Formulary for Children 2010 into a structured dataset.

Each drug monograph is anchored by a drug-name line immediately followed by an
``ATC code:`` line. Between the ATC line and the first labelled field sit the
dosage-form / strength lines (and occasionally an unlabelled warning). The body
is a fixed set of labelled fields.
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = ROOT / "data" / "interim" / "wmfc2010_pages.json"
OUT_DIR = ROOT / "data" / "processed"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Monograph pages (PDF page numbers). Front matter ends at 19; Index starts 519.
FIRST_PAGE, LAST_PAGE = 20, 518

# Section number -> name (from the table of contents).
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
    28: "Ear, nose and throat conditions in children",
    29: "Specific medicines for neonatal care",
}

# Field labels in document order. Matched at the start of a line, before ':'.
FIELD_LABELS = [
    ("special_notes", "Special Notes"),
    ("warnings", "Warnings"),
    ("indications", "Indications"),
    ("contraindications", "Contraindications"),
    ("precautions", "Precautions"),
    ("dose", "Dose"),
    ("renal_impairment", "Renal impairment"),
    ("hepatic_impairment", "Hepatic impairment"),
    ("adverse_effects", "Adverse effects"),
    ("interactions", "Interactions with other medicines"),
    ("notes", "Notes"),
    ("references", "References"),
]

FOOTER_RE = re.compile(r"^\s*\d*\s*WHO Model Formulary for Children 2010\s*\d*\s*$")
HEADER_RE = re.compile(r"^(\d{1,2}(?:\.\d{1,4})*)\s+[A-Za-z(]")
ATC_RE = re.compile(r"^ATC code:\s*(.*)$", re.IGNORECASE)
DOSAGE_FORM_RE = re.compile(
    r"^(Tablet|Capsule|Caplet|Oral|Injection|Solution|Inhalation|Cream|Ointment|"
    r"Suppositor|Powder|Eye|Ear|Suspension|Syrup|Gel|Lotion|Patch|Drops|Granule|"
    r"Gas|Liquid|Spray|Pessar|Implant|Concentrate|Infusion|Lozenge|Paste|Sachet|"
    r"Mouthwash|Foam|Enema|Vaccine|Paste|Film|Dispersible|Effervescent|Mixture)",
    re.IGNORECASE,
)

# Fix mojibake from the PDF's Windows-1252 -> latin1 mishandling of common glyphs.
REPLACEMENTS = {
    "�": "-",  # replacement char used for en/em dashes and a few accents
    "–": "-",
    "—": "-",
    "’": "'",
    "‘": "'",
    "“": '"',
    "”": '"',
}


def clean_text(s: str) -> str:
    for bad, good in REPLACEMENTS.items():
        s = s.replace(bad, good)
    return re.sub(r"[ \t]+", " ", s).strip()


def parse_header(lines):
    """Return (section_no, subsection) from leading heading lines, or None."""
    section_no = None
    subsection = None
    for ln in lines:
        s = ln.strip()
        if not s:
            continue
        m = HEADER_RE.match(s)
        if not m:
            break
        num = m.group(1)
        top = int(num.split(".")[0])
        if not 1 <= top <= 29:
            break
        section_no = top
        subsection = clean_text(s)
    return section_no, subsection


def load_body_lines():
    """Yield (page, subsection, line) for every monograph-body line, with
    footers and page-top running headers stripped."""
    pages = json.loads(PAGES.read_text(encoding="utf-8"))
    pd = {p["page"]: p["text"] for p in pages}
    last_section, last_sub = 1, None
    for pno in range(FIRST_PAGE, LAST_PAGE + 1):
        raw = pd.get(pno, "")
        lines = raw.split("\n")
        # Strip page-top running header lines.
        i = 0
        head_lines = []
        while i < len(lines):
            s = lines[i].strip()
            if not s:
                i += 1
                continue
            if HEADER_RE.match(s) and 1 <= int(HEADER_RE.match(s).group(1).split(".")[0]) <= 29:
                head_lines.append(lines[i])
                i += 1
            else:
                break
        sec, sub = parse_header(head_lines)
        if sec is not None:
            last_section = sec
        if sub is not None:
            last_sub = sub
        for ln in lines[i:]:
            if FOOTER_RE.match(ln):
                continue
            yield pno, last_section, last_sub, ln


def split_field_label(line):
    """If line begins with a known field label followed by ':', return
    (key, remainder); else (None, None)."""
    for key, label in FIELD_LABELS:
        # allow an optional parenthetical between label and colon (interactions)
        m = re.match(rf"^{re.escape(label)}\b[^:]*:\s*(.*)$", line.strip())
        if m:
            return key, m.group(1)
    return None, None


def main():
    body = list(load_body_lines())

    # Locate monograph starts: line[k] starts with "ATC code:"; name = previous
    # non-empty body line.
    monos = []  # (start_index_of_name, name, atc, section, subsection, page)
    for k, (pno, sec, sub, ln) in enumerate(body):
        m = ATC_RE.match(ln.strip())
        if not m:
            continue
        # find preceding non-empty line as the drug name
        j = k - 1
        while j >= 0 and not body[j][3].strip():
            j -= 1
        if j < 0:
            continue
        name = clean_text(body[j][3])
        # ATC codes are all-uppercase; the PDF font renders some 'E' glyphs as
        # lowercase 'e', so normalise the whole code.
        atc = clean_text(m.group(1)).upper()
        # name's page determines section/subsection
        np_, nsec, nsub, _ = body[j]
        monos.append({
            "name_idx": j,
            "atc_idx": k,
            "name": name,
            "atc_code": atc,
            "section_no": nsec,
            "section": SECTIONS.get(nsec, ""),
            "subsection": nsub or "",
            "page": np_,
        })

    records = []
    for mi, mono in enumerate(monos):
        start = mono["atc_idx"] + 1
        end = monos[mi + 1]["name_idx"] if mi + 1 < len(monos) else len(body)
        block = [body[t][3] for t in range(start, end)]

        # Split block into preamble (before first field label) and fields.
        fields = {key: [] for key, _ in FIELD_LABELS}
        preamble = []
        current = None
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

        # Classify preamble into dosage forms vs unlabelled warnings.
        dosage_forms, warn_extra = [], []
        for ln in preamble:
            s = ln.strip()
            if not s:
                continue
            if DOSAGE_FORM_RE.match(s):
                dosage_forms.append(clean_text(s))
            else:
                warn_extra.append(clean_text(s))

        rec = {
            "id": mi + 1,
            "formulary": "WHO Model Formulary for Children 2010",
            "name": mono["name"],
            "atc_code": mono["atc_code"],
            "section_no": mono["section_no"],
            "section": mono["section"],
            "subsection": mono["subsection"],
            "dosage_forms": dosage_forms,
            "pdf_page": mono["page"],
        }
        for key, _ in FIELD_LABELS:
            text = clean_text(" ".join(fields[key])) if fields[key] else ""
            if key == "warnings" and warn_extra:
                wt = clean_text(" ".join(warn_extra))
                text = (wt + " " + text).strip() if text else wt
            rec[key] = text
        records.append(rec)

    # ---- write JSON ----
    (OUT_DIR / "who_formulary_children_2010.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    # ---- write JSONL ----
    with (OUT_DIR / "who_formulary_children_2010.jsonl").open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    # ---- write CSV (list fields joined) ----
    cols = [
        "id", "formulary", "name", "atc_code", "section_no", "section", "subsection",
        "dosage_forms", "special_notes", "warnings", "indications",
        "contraindications", "precautions", "dose", "renal_impairment",
        "hepatic_impairment", "adverse_effects", "interactions", "notes",
        "references", "pdf_page",
    ]
    with (OUT_DIR / "who_formulary_children_2010.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in records:
            row = dict(r)
            row["dosage_forms"] = " | ".join(r["dosage_forms"])
            w.writerow({c: row.get(c, "") for c in cols})

    print(f"Parsed {len(records)} monographs.")
    return records


if __name__ == "__main__":
    main()
