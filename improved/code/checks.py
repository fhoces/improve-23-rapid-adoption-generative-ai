# Opus 5.5 (claude-opus-5-5), launched with no effort flag, 2026-12-17.
#
# Compares the outputs of headline.py with the authors' shipped results:
#  - the labels printed on the shipped figures texinput/fig_aishare_*.pdf (read from the PDF text layer
#    with PyMuPDF: each bar row carries its segment labels left to right, then the total);
#  - the sample sizes in texinput/numbers/fig_aishare_*_{athome,atwork}.tex;
#  - the append of wave 30 and wave 31 against the shipped rawdata/ai_wave2024_wgts.dta (rows, columns used).
# Writes out/checks.txt. Match rule: the pooled Overall share rounds to the shipped 45.5,
# or lies within 4 percent of it in levels; every other comparison: our unrounded value, rounded to one decimal, equals the
# printed value.
#
# Usage: python3 -I checks.py --pkg <path to ms_replication> --out <work folder>/out
import argparse

import fitz  # PyMuPDF
import numpy as np
import pandas as pd

RUNS = [  # (our file, shipped figure, shipped numbers prefix, detail)
    ("headline_2024.tsv", "fig_aishare_w2024", "fig_aishare_w2024", False),
    ("headline_30.tsv", "fig_aishare_w30", "fig_aishare_w30", False),
    ("headline_31_detail.tsv", "fig_aishare_d_w31", "fig_aishare_d_w31", True),
    ("headline_29.tsv", "fig_aishare_w29", "fig_aishare_w29", False),
]
LABELS = {"all": "Overall", "atwork": "For Work", "athome": "Outside of Work"}


def figure_rows(path):
    """Return three lists of printed numbers, one per bar (top to bottom), left to right."""
    words = fitz.open(path)[0].get_text("words")
    nums = [(round(w[1]), w[0], float(w[4])) for w in words
            if "." in w[4] and w[4].replace(".", "").isdigit()]
    ys = sorted({y for y, _, _ in nums})
    return [[v for y, x, v in sorted(n for n in nums if n[0] == yy)] for yy in ys]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    lines = ["Opus 5.5 (claude-opus-5-5), launched with no effort flag, 2026-12-17.",
             "Checks of the translation against the authors' shipped figures and sample-size files.",
             "Format: run, sample, quantity: ours (unrounded) | theirs (printed) | verdict", ""]
    allok = True
    for ours_f, fig, num, detail in RUNS:
        ours = pd.read_csv(f"{a.out}/{ours_f}", sep="\t", comment="#").set_index("sample")
        rows = figure_rows(f"{a.pkg}/texinput/{fig}.pdf")
        top = 4 if detail else 3
        for i, s in enumerate(["all", "atwork", "athome"]):
            printed = rows[i]
            # left to right: the most intense segment first, down to intensity 1, then the total
            segs = printed[:top]
            total = printed[top]
            ourseg = [ours.loc[s, f"share{k}"] for k in range(top, 0, -1)]
            for k, (o, t) in zip(range(top, 0, -1), zip(ourseg, segs)):
                ok = abs(round(o, 1) - t) < 1e-9
                allok &= ok
                lines.append(f"{ours_f[:-4]}, {LABELS[s]}, intensity {k}: {o:.4f} | {t:.1f} | {'match' if ok else 'MISS'}")
            o = ours.loc[s, "total_users"]
            ok = abs(round(o, 1) - total) < 1e-9
            allok &= ok
            lines.append(f"{ours_f[:-4]}, {LABELS[s]}, total: {o:.4f} | {total:.1f} | {'match' if ok else 'MISS'}")
        for s in ["athome", "atwork"]:
            t = int(open(f"{a.pkg}/texinput/numbers/{num}_{s}.tex").read().strip())
            o = int(ours.loc[s, "N"])
            ok = o == t
            allok &= ok
            lines.append(f"{ours_f[:-4]}, N {s}: {o} | {t} | {'match' if ok else 'MISS'}")
        lines.append("")
    # main output under the match rule
    o = pd.read_csv(f"{a.out}/headline_2024.tsv", sep="\t", comment="#").set_index("sample").loc["all", "total_users"]
    t = 45.5
    rel = 100 * (o - t) / t
    lines.append(f"MAIN OUTPUT (pooled Overall share, percent): ours {o:.4f} | theirs {t} | "
                 f"difference {rel:+.3f} percent of the published value | rounds to {round(o, 1)} | "
                 f"{'match (rounds to 45.5)' if round(o, 1) == t else ('within 4 percent' if abs(rel) <= 4 else 'MISS')}")
    # wave 31: the non-detail totals equal the detail totals
    a31 = pd.read_csv(f"{a.out}/headline_31.tsv", sep="\t", comment="#").set_index("sample")["total_users"]
    d31 = pd.read_csv(f"{a.out}/headline_31_detail.tsv", sep="\t", comment="#").set_index("sample")["total_users"]
    ok = bool(np.allclose(a31, d31, atol=1e-9))
    allok &= ok
    lines.append(f"wave 31 totals, plain against detail variables: {list(a31.round(4))} | {list(d31.round(4))} | {'equal' if ok else 'DIFFER'}")
    # append check
    cols = ["emp_simple", "ai_atwork_usage", "ai_atwork_lw_usage", "ai_atwork_lw_usage_detail",
            "ai_athome_usage", "ai_athome_lw_usage", "ai_athome_lw_usage_detail", "wgt5", "wave", "pid"]
    r = f"{a.pkg}/rawdata/ai_wave"
    mine = pd.concat([pd.read_stata(r + "30_wgts.dta", convert_categoricals=False),
                      pd.read_stata(r + "31_wgts.dta", convert_categoricals=False)], ignore_index=True)
    ship = pd.read_stata(r + "2024_wgts.dta", convert_categoricals=False)
    cols = [c for c in cols if c in ship.columns]
    same = len(mine) == len(ship) and all(mine[c].equals(ship[c]) for c in cols)
    allok &= same
    lines.append(f"append of waves 30 and 31 against shipped ai_wave2024_wgts.dta: rows {len(mine)} | {len(ship)}; "
                 f"columns compared {', '.join(cols)}: {'identical' if same else 'DIFFER'}")
    lines.append("")
    lines.append("ALL CHECKS PASS" if allok else "SOME CHECKS FAIL")
    open(f"{a.out}/checks.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
