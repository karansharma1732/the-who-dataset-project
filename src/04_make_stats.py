"""Generate descriptive statistics, tables and figures for each formulary.

Figures are emitted as dependency-free SVG (vector, publication-friendly).

Usage:
    python src/04_make_stats.py            # both datasets
    python src/04_make_stats.py wmfc2010   # one dataset

Outputs (per dataset key):
  results/summary_stats_<key>.json
  paper/tables/<key>_field_completeness.csv
  paper/tables/<key>_section_counts.csv
  paper/figures/<key>_section_distribution.svg
  paper/figures/<key>_field_completeness.svg
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
TABLES = ROOT / "paper" / "tables"
FIGURES = ROOT / "paper" / "figures"
for d in (RESULTS, TABLES, FIGURES):
    d.mkdir(parents=True, exist_ok=True)

# key -> (file stem, text fields, title)
DATASETS = {
    "wmfc2010": (
        "who_formulary_children_2010",
        ["special_notes", "warnings", "indications", "contraindications",
         "precautions", "dose", "renal_impairment", "hepatic_impairment",
         "adverse_effects", "interactions", "notes", "references"],
        "WMFc 2010 (children)",
    ),
    "wmf2008": (
        "who_formulary_2008",
        ["description", "uses", "contraindications", "precautions", "dose",
         "adverse_effects"],
        "WMF 2008 (general)",
    ),
}


def wc(s):
    return len(str(s).split())


def median(xs):
    xs = sorted(xs)
    m = len(xs)
    return 0 if m == 0 else (xs[m // 2] if m % 2 else (xs[m // 2 - 1] + xs[m // 2]) / 2)


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_barh(path, labels, values, title, xlabel, color, vmax=None):
    bar_h, gap, left, top = 22, 8, 320, 50
    width, plot_w = 760, 380
    height = top + len(labels) * (bar_h + gap) + 40
    vmax = vmax or (max(values) if values else 1)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'font-family="Helvetica,Arial,sans-serif" font-size="12">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
        f'<text x="{width/2}" y="24" text-anchor="middle" font-size="15" '
        f'font-weight="bold">{esc(title)}</text>',
    ]
    for i, (lab, val) in enumerate(zip(labels, values)):
        y = top + i * (bar_h + gap)
        bw = (val / vmax) * plot_w if vmax else 0
        parts.append(f'<text x="{left-8}" y="{y+bar_h*0.7:.0f}" text-anchor="end">{esc(lab)}</text>')
        parts.append(f'<rect x="{left}" y="{y}" width="{bw:.1f}" height="{bar_h}" fill="{color}"/>')
        parts.append(f'<text x="{left+bw+5:.1f}" y="{y+bar_h*0.7:.0f}">{val}</text>')
    parts.append(f'<text x="{left+plot_w/2:.0f}" y="{height-10}" text-anchor="middle">{esc(xlabel)}</text>')
    parts.append("</svg>")
    Path(path).write_text("\n".join(parts), encoding="utf-8")


def run(key):
    stem, text_fields, title = DATASETS[key]
    records = json.loads((PROCESSED / f"{stem}.json").read_text(encoding="utf-8"))
    n = len(records)

    # completeness
    comp = []
    for f in ["dosage_forms"] + text_fields:
        if f == "dosage_forms":
            filled = sum(1 for r in records if r.get(f))
        else:
            filled = sum(1 for r in records if str(r.get(f, "")).strip())
        comp.append({"field": f, "filled": filled, "missing": n - filled,
                     "pct_filled": round(100 * filled / n, 1)})
    comp.sort(key=lambda x: x["pct_filled"], reverse=True)
    with (TABLES / f"{key}_field_completeness.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["field", "filled", "missing", "pct_filled"])
        w.writeheader(); w.writerows(comp)

    # section counts
    sc = Counter((r["section_no"], r["section"]) for r in records)
    sec = [{"section_no": s, "section": nm, "n_monographs": k}
           for (s, nm), k in sc.items()]
    sec.sort(key=lambda x: x["section_no"])
    with (TABLES / f"{key}_section_counts.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["section_no", "section", "n_monographs"])
        w.writeheader(); w.writerows(sec)

    words_per_field = {f: sum(wc(r.get(f, "")) for r in records) for f in text_fields}
    total_words = sum(words_per_field.values())
    largest = max(sec, key=lambda x: x["n_monographs"])
    summary = {
        "dataset": key, "title": title, "n_monographs": n,
        "n_sections_with_drugs": len({r["section_no"] for r in records}),
        "largest_section": largest["section"],
        "largest_section_n": largest["n_monographs"],
        "total_words_in_text_fields": total_words,
        "median_dose_words": median([wc(r.get("dose", "")) for r in records]),
        "field_completeness": comp, "words_per_field": words_per_field,
    }
    if all("atc_code" in r for r in records):
        summary["n_unique_atc"] = len({r.get("atc_code", "") for r in records})
    (RESULTS / f"summary_stats_{key}.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8")

    sec_sorted = sorted(sec, key=lambda x: x["n_monographs"])
    svg_barh(FIGURES / f"{key}_section_distribution.svg",
             [s["section"][:42] for s in sec_sorted],
             [s["n_monographs"] for s in sec_sorted],
             f"Monographs per WHO section - {title}",
             "Number of monographs", "#2a6f97")
    comp_sorted = sorted(comp, key=lambda x: x["pct_filled"])
    svg_barh(FIGURES / f"{key}_field_completeness.svg",
             [c["field"] for c in comp_sorted],
             [c["pct_filled"] for c in comp_sorted],
             f"Field completeness - {title}",
             "% of monographs with field populated", "#e07a5f", vmax=100)

    print(f"[{key}] {n} monographs | {total_words:,} words | "
          f"largest: {largest['section']} ({largest['n_monographs']})")


if __name__ == "__main__":
    keys = sys.argv[1:] or list(DATASETS)
    for k in keys:
        run(k)
