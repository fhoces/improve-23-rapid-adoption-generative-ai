# Claude Opus 5.6 (claude-opus-5-6), second check of 2026-12-21.
#
# Execution test of code/headline.py and code/checks.py on a made-up package. It needs no file of the authors.
#  1. A made-up package (random answers with the authors' column names and codes) is written to a temporary folder.
#  2. The Stata rules are applied a second time, one respondent at a time in plain Python (function stata_row), and every
#     share and count of headline.py must agree with that second version, for every run.
#  3. checks.py must pass when the made-up figures carry the right labels, and fail when one label, one sample size or
#     one row of the pooled file is changed.
# The made-up shares are never printed or kept: the results file holds passed or failed only.
#
# Usage: python3 test/run_test.py
import math
import os
import shutil
import subprocess
import sys
import tempfile

import fitz
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "..", "code")
RUNS = [("2024", False), ("2024s", False), ("30", False), ("31", False), ("31", True), ("29", False)]
results = []


def note(name, ok):
    results.append((name, bool(ok)))


def make_wave(rng, wave, n, detail):
    emp = (rng.random(n) < 0.7).astype(float)
    absent = (emp == 1) & (rng.random(n) < 0.05)
    use_w = (rng.random(n) < 0.35).astype(float)
    lw_w = np.where(use_w == 1, rng.choice([0, 1, 2, 3], n), 0).astype(float)
    use_h = (rng.random(n) < 0.4).astype(float)
    lw_h = np.where(use_h == 1, rng.choice([0, 1, 2], n), 0).astype(float)
    det_w = np.select([lw_w == 1, lw_w == 3, lw_w == 2], [1, 4, rng.choice([2, 3], n)], 0).astype(float)
    det_h = np.select([lw_h == 1, lw_h == 2], [1, rng.choice([2, 3], n)], 0).astype(float)
    lw_w[absent], det_w[absent] = -2, -2          # employed, absent last week: dropped by the authors' rule
    for v in (use_w, lw_w, det_w):
        v[emp == 0] = -2                          # not employed: set to 0 before the drops, so kept
    use_h[rng.random(n) < 0.01] = np.nan          # a missing answer must be ignored by max()
    w = rng.uniform(0.2, 3, n)
    w[rng.random(n) < 0.03] = np.nan              # no weight: not counted
    w = 2 * w / np.nansum(w)
    d = {"pid": np.arange(n, dtype=float), "wave": np.full(n, float(wave)), "emp_simple": emp, "ai_atwork_usage": use_w,
         "ai_atwork_lw_usage": lw_w, "ai_athome_usage": use_h, "ai_athome_lw_usage": lw_h, "wgt5": w}
    if detail:
        d["ai_atwork_lw_usage_detail"], d["ai_athome_lw_usage_detail"] = det_w, det_h
    return pd.DataFrame(d).astype("float32")


def stata_row(r, no_detail):
    """One respondent through the authors' rules. None: dropped. Missing is None and, as in Stata, never below 0."""
    g = lambda c: None if c not in r or math.isnan(r[c]) else r[c]
    emp, uw, lw = g("emp_simple"), g("ai_atwork_usage"), g("ai_atwork_lw_usage")
    dw = None if no_detail else g("ai_atwork_lw_usage_detail")
    dh = None if no_detail else g("ai_athome_lw_usage_detail")
    if emp == 0:
        uw, lw, dw = 0, 0, 0
    if any(v is not None and v < 0 for v in (uw, lw, dw)):
        return None
    plain = {None: None, 2: 2, 1: 3, 3: 3}
    fine = {3: 2, 2: 3, 1: 4, 4: 4}
    out = {}
    for tag, table, w_, h_ in (("", plain, lw, g("ai_athome_lw_usage")), ("d", fine, dw, dh)):
        a = table.get(w_) or uw
        b = table.get(h_) or g("ai_athome_usage")
        known = [v for v in (a, b) if v is not None]
        out[tag] = {"atwork": a, "athome": b, "all": max(known) if known else None}
    return emp, g("wgt5"), out


def reference(df, no_detail, detail):
    acc = {s: {"N": 0, "w": 0.0, "k": [0.0] * 5} for s in ("all", "atwork", "athome")}
    for r in df.astype("float64").to_dict("records"):
        x = stata_row(r, no_detail)
        if x is None or x[1] is None:
            continue
        emp, w, val = x
        for s, a in acc.items():
            if s == "atwork" and emp != 1:
                continue
            a["N"] += 1
            a["w"] += w
            v = val["d" if detail else ""][s]
            if v is not None:
                a["k"][int(v)] += w
    return acc


def run(script, *args):
    return subprocess.run([sys.executable, "-I", os.path.join(CODE, script), *args], capture_output=True, text=True)


def figure(path, rows):
    doc = fitz.open()
    page = doc.new_page(width=700, height=300)
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            page.insert_text((60 + 90 * j, 50 + 80 * i), f"{v:.1f}")
    doc.save(path)


def main():
    tmp = tempfile.mkdtemp()
    pkg, out = os.path.join(tmp, "pkg"), os.path.join(tmp, "out")
    for d in ("rawdata", "texinput/numbers"):
        os.makedirs(os.path.join(pkg, d))
    os.makedirs(out)
    rng = np.random.default_rng(23)
    waves = {"29": make_wave(rng, 29, 700, False), "30": make_wave(rng, 30, 900, False), "31": make_wave(rng, 31, 1000, True)}
    waves["2024"] = pd.concat([waves["30"], waves["31"]], ignore_index=True)
    for k, d in waves.items():
        d.to_stata(f"{pkg}/rawdata/ai_wave{k}_wgts.dta", write_index=False, version=118)

    for w, det in RUNS:
        name = f"headline_{w}" + ("_detail" if det else "")
        p = run("headline.py", "--pkg", pkg, "--wave", w, "--out", f"{out}/{name}.tsv", *(["--detail"] if det else []))
        note(f"{name}: runs", p.returncode == 0)
        ours = pd.read_csv(f"{out}/{name}.tsv", sep="\t", comment="#").set_index("sample")
        ref = reference(waves["2024" if w == "2024s" else w], w in ("29", "30"), det)
        for s, a in ref.items():
            note(f"{name}, {s}: count equals the second version", ours.loc[s, "N"] == a["N"])
            top = 4 if det else 3
            note(f"{name}, {s}: shares equal the second version",
                 all(abs(ours.loc[s, f"share{k}"] - 100 * a["k"][k] / a["w"]) < 2e-6 for k in range(top + 1)))

    figs = [("headline_2024", "fig_aishare_w2024", 3), ("headline_30", "fig_aishare_w30", 3),
            ("headline_31_detail", "fig_aishare_d_w31", 4), ("headline_29", "fig_aishare_w29", 3)]
    labels = {}
    for ours_f, fig, top in figs:
        o = pd.read_csv(f"{out}/{ours_f}.tsv", sep="\t", comment="#").set_index("sample")
        labels[fig] = [[round(o.loc[s, f"share{k}"], 1) for k in range(top, 0, -1)] + [round(o.loc[s, "total_users"], 1)]
                       for s in ("all", "atwork", "athome")]
        figure(f"{pkg}/texinput/{fig}.pdf", labels[fig])
        for s in ("athome", "atwork"):
            open(f"{pkg}/texinput/numbers/{fig}_{s}.tex", "w").write(f"{int(o.loc[s, 'N'])}\n")
    verdict = lambda: run("checks.py", "--pkg", pkg, "--out", out).stdout.strip().split("\n")[-1]
    note("checks.py passes on matching figures", verdict() == "ALL CHECKS PASS")
    bad = [list(r) for r in labels["fig_aishare_w2024"]]
    bad[1][2] += 0.1
    figure(f"{pkg}/texinput/fig_aishare_w2024.pdf", bad)
    note("checks.py fails when one label moves by 0.1", verdict() == "SOME CHECKS FAIL")
    figure(f"{pkg}/texinput/fig_aishare_w2024.pdf", labels["fig_aishare_w2024"])
    f = f"{pkg}/texinput/numbers/fig_aishare_w30_atwork.tex"
    n = open(f).read()
    open(f, "w").write(str(int(n) + 1))
    note("checks.py fails when one sample size moves by 1", verdict() == "SOME CHECKS FAIL")
    open(f, "w").write(n)
    d = waves["2024"].copy()
    d.loc[5, "wgt5"] = 0.5
    d.to_stata(f"{pkg}/rawdata/ai_wave2024_wgts.dta", write_index=False, version=118)
    note("checks.py fails when one row of the pooled file changes", verdict() == "SOME CHECKS FAIL")
    shutil.rmtree(tmp)

    good = sum(ok for _, ok in results)
    lines = ["Execution test on a made-up package (passed or failed only; no made-up share is kept)."]
    lines += [f"{'passed' if ok else 'FAILED'}: {name}" for name, ok in results]
    lines.append(f"{good} of {len(results)} passed")
    open(os.path.join(HERE, "results.txt"), "w").write("\n".join(lines) + "\n")
    print(lines[-1])
    print("\n".join(l for l in lines if l.startswith("FAILED")))
    sys.exit(0 if good == len(results) else 1)


if __name__ == "__main__":
    main()
