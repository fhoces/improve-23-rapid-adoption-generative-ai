# Claude Opus 5.6 (claude-opus-5-6), second check of 2026-12-21.
#
# Compares the per-wave tables of headline.py with the series the authors publish, unrounded, for their adoption tracker
# (the file behind the FRED series of the survey). It needs no file of the replication package.
#   Input: GenAI_All_Series.json from https://github.com/ab-econ/genai_adoption_tracker
#   Nine series, two dates (2024-08-01 is wave 30, 2024-11-01 is wave 31): any use, use last week, use every day last week,
#   each overall, for work and outside work.
# It also asks which weight on August gives the pooled shares from the two waves: the weight must be the same for every
# intensity of one sample, since the pooled file is the two waves appended.
# The tracker has no pooled value, so this does not replace the comparison with the pooled figure (checks.py).
#
# Usage: python3 -I code/check_tracker.py --tracker <GenAI_All_Series.json> --out out
import argparse
import json

import pandas as pd

SAMPLES = {"all": "ALL", "atwork": "WORK", "athome": "NONWORK"}
KINDS = {"any use": ("", [1, 2, 3]), "last week": ("LW_", [2, 3]), "every day": ("EDLW_", [3])}
WAVES = {"30": "2024-08-01", "31": "2024-11-01"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tracker", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    series = {s["source_id"]: dict(s["observations"]) for s in json.load(open(a.tracker))["series"]}
    read = lambda n: pd.read_csv(f"{a.out}/headline_{n}.tsv", sep="\t", comment="#").set_index("sample")
    t = {n: read(n) for n in ("2024", "30", "31")}
    lines = ["Claude Opus 5.6 (claude-opus-5-6), second check of 2026-12-21.",
             "Our per-wave shares against the authors' public tracker series (percent). Match: equal within 0.000002 (our tables keep six decimals).",
             "wave, sample, kind: ours | theirs | verdict", ""]
    ok_all = True
    for w, date in WAVES.items():
        for s, tag in SAMPLES.items():
            for kind, (pre, ks) in KINDS.items():
                ours = sum(t[w].loc[s, f"share{k}"] for k in ks)
                theirs = float(series[f"RPS_GENAI_USAGESHARE_{pre}{tag}"][date])
                ok = abs(ours - theirs) < 2e-6      # our tables keep six decimals; up to three are added
                ok_all &= ok
                lines.append(f"{w}, {s}, {kind}: {ours:.6f} | {theirs:.6f} | {'match' if ok else 'MISS'}")
    lines.append("")
    for s in SAMPLES:
        lam = [(t["2024"].loc[s, f"share{k}"] - t["31"].loc[s, f"share{k}"]) /
               (t["30"].loc[s, f"share{k}"] - t["31"].loc[s, f"share{k}"]) for k in range(4)]
        ok = max(lam) - min(lam) < 1e-4
        ok_all &= ok
        lines.append(f"weight on August that gives the pooled shares, {s}: {min(lam):.5f} to {max(lam):.5f} over four intensities | "
                     f"{'same' if ok else 'DIFFERENT'}")
    aug, nov = (float(series["RPS_GENAI_USAGESHARE_ALL"][d]) for d in WAVES.values())
    lines.append(f"plain average of the two tracker values, overall: {(aug + nov) / 2:.4f} (the paper prints 45.5 for the pooled waves)")
    lines += ["", "ALL CHECKS PASS" if ok_all else "SOME CHECKS FAIL"]
    open(f"{a.out}/check_tracker.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
