# Opus 5.5 (claude-opus-5-5), launched with no effort flag, 2026-12-17.
#
# Translation to Python (pandas) of the authors' Stata chain for the headline of
# Bick, Blandin and Deming, "The Rapid Adoption of Generative AI" (Management Science, 2026):
# the share of US adults aged 18 to 64 who use generative AI, at work or outside work.
#
# Stata lines translated (package folder ms_replication/):
#   dofiles/ms_replication.do   lines 20-22   append wave 30 and wave 31 (the "2024" file)
#   dofiles/genai_prep_rps.do   lines 83-138  recodes, three drop rules, intensity variables, dummies
#   dofiles/genai_bars_all.do   lines 11-27   weight wgt5, weighted means by intensity and sample
#   dofiles/genai_bars_all_detail.do lines 21-27 (switch --detail): the same with the detail variables
# Not translated: prep lines 12-52 (SWAA only), 55-76 (exposure merges: they keep every survey row and
# touch no column used here), 140-366 (variables not on this chain; no survey row is dropped there).
#
# Usage:
#   python3 -I headline.py --pkg <path to ms_replication> --wave 2024 --out <file.tsv>
#   --wave 2024   : append rawdata/ai_wave30_wgts.dta and ai_wave31_wgts.dta (as the master does)
#   --wave 2024s  : read the shipped rawdata/ai_wave2024_wgts.dta instead (check of the append)
#   --wave 30 | 31 | 29 : one wave file
#   --detail      : use the detail intensity variables (genai_bars_all_detail.do); intensities 0-4
import argparse
import sys

import numpy as np
import pandas as pd

HEADER = "# Opus 5.5 (claude-opus-5-5), launched with no effort flag, 2026-12-17.\n"


def read(pkg, name):
    df = pd.read_stata(f"{pkg}/rawdata/ai_wave{name}_wgts.dta", convert_categoricals=False)
    return df


def load(pkg, wave):
    if wave == "2024":
        # ms_replication.do lines 20-21: use wave 30, append wave 31 (force). Columns absent in one
        # file become missing for its rows, as in Stata.
        a = read(pkg, "30")
        b = read(pkg, "31")
        return pd.concat([a, b], ignore_index=True, sort=False)
    if wave == "2024s":
        return read(pkg, "2024")
    return read(pkg, wave)


def prep(df, wave, log):
    df = df.copy()
    # Stata computes in double: cast the chain's columns to float64 (they are stored as float).
    for c in df.columns:
        if df[c].dtype == np.float32:
            df[c] = df[c].astype(np.float64)
    log.append(("rows read", len(df)))
    emp0 = df["emp_simple"] == 0
    # prep lines 83-84: the not employed (code -2) are set to non-users at work.
    df.loc[emp0, "ai_atwork_usage"] = 0
    df.loc[emp0, "ai_atwork_lw_usage"] = 0
    # prep lines 85-88: the detail variables are created as missing for waves 29 and 30 only.
    # For "2024" the appended file already holds them (missing for the wave 30 rows).
    if wave in ("29", "30"):
        df["ai_atwork_lw_usage_detail"] = np.nan
        df["ai_athome_lw_usage_detail"] = np.nan
    # prep line 89
    df.loc[emp0, "ai_atwork_lw_usage_detail"] = 0
    # prep lines 96-98: drop if x < 0. In Stata a missing value is larger than any number, so
    # missing values are kept: written as ~(x < 0), which is True for NaN.
    for c in ["ai_atwork_usage", "ai_atwork_lw_usage", "ai_atwork_lw_usage_detail"]:
        df = df[~(df[c] < 0)]
        log.append((f"after drop if {c} < 0", len(df)))
    # prep lines 102-105: sample indicators.
    df["samp_all"] = 1.0
    df["samp_atwork"] = df["emp_simple"]
    df["samp_athome"] = 1.0
    # prep lines 114-118: intensity of use (0 none, 1 used but not last week, 2 at least one day
    # last week, 3 every day last week). Codes of the last-week variables from the .dta value labels:
    # 1 "Yes, every workday", 2 "Yes, at least one workday", 3 "Yes [workdays lw=1]", 0 "No".
    for ai in ["atwork", "athome"]:
        v = df[f"ai_{ai}_usage"].copy()
        lw = df[f"ai_{ai}_lw_usage"]
        v[lw == 2] = 2
        v[(lw == 1) | (lw == 3)] = 3
        df[f"ai_{ai}"] = v
    # prep lines 121-126: detail intensity (0 none, 1 not last week, 2 one day, 3 more than one day,
    # 4 every day).
    for ai in ["atwork", "athome"]:
        v = df[f"ai_{ai}_usage"].copy()
        lwd = df[f"ai_{ai}_lw_usage_detail"]
        v[lwd == 3] = 2
        v[lwd == 2] = 3
        v[(lwd == 1) | (lwd == 4)] = 4
        df[f"ai_{ai}_detail"] = v
    # prep lines 129-130: Stata max() ignores missing values (missing only if all are missing).
    df["ai_all"] = df[["ai_atwork", "ai_athome"]].max(axis=1, skipna=True)
    df["ai_all_detail"] = df[["ai_atwork_detail", "ai_athome_detail"]].max(axis=1, skipna=True)
    # prep lines 133-138: dummies. In Stata (x == k) is 0, not missing, when x is missing.
    for ai in ["all", "atwork", "athome"]:
        for k in range(5):
            df[f"ai_{ai}{k}"] = (df[f"ai_{ai}"] == k).astype(np.float64)
            df[f"ai_{ai}_detail{k}"] = (df[f"ai_{ai}_detail"] == k).astype(np.float64)
    return df


def shares(df, detail):
    # bars lines 15-27: sum ai_<ai><k> [aw=wgt] if samp_<ai> == 1.
    # summarize with aweights uses the rows where the condition holds and the weight is non-missing
    # and positive; the mean is sum(w x) / sum(w); r(N) counts those rows.
    w = df["wgt5"]
    if (w <= 0).any():
        sys.exit("a weight is zero or negative: Stata would drop those rows; stop and report")
    rows = []
    top = 4 if detail else 3
    for ai in ["all", "atwork", "athome"]:
        use = (df[f"samp_{ai}"] == 1) & w.notna()
        ww = w[use]
        rec = {"sample": ai, "N": int(use.sum())}
        tot = 0.0
        for k in range(top + 1):
            col = f"ai_{ai}_detail{k}" if detail else f"ai_{ai}{k}"
            m = float((ww * df.loc[use, col]).sum() / ww.sum())
            rec[f"share{k}"] = 100 * m
            if k >= 1:
                tot += 100 * m
        rec["total_users"] = tot
        rows.append(rec)
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pkg", required=True)
    ap.add_argument("--wave", required=True, choices=["2024", "2024s", "29", "30", "31"])
    ap.add_argument("--detail", action="store_true")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    wave_logic = "2024" if a.wave == "2024s" else a.wave
    log = []
    df = prep(load(a.pkg, a.wave), wave_logic, log)
    res = shares(df, a.detail)
    res.insert(0, "run", a.wave + ("_detail" if a.detail else ""))
    with open(a.out, "w") as f:
        f.write(HEADER)
        res.to_csv(f, sep="\t", index=False, float_format="%.6f")
    with open(a.out.replace(".tsv", "_rows.tsv"), "w") as f:
        f.write(HEADER)
        f.write("step\trows\n")
        for s, n in log:
            f.write(f"{s}\t{n}\n")
    print(res.to_string(index=False))
    for s, n in log:
        print(f"  {s}: {n}")


if __name__ == "__main__":
    main()
