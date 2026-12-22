# The headline of "The Rapid Adoption of Generative AI", in free software

Bick, Blandin and Deming, Management Science (2026), doi 10.1287/mnsc.2025.02523. The authors published their
code in Stata. This folder translates the part of it that makes the headline (the share of US adults aged 18 to 64
who use generative AI, at work or outside work, August and November 2024 survey waves pooled: 45.5 percent) to
Python, runs it on the survey files the authors published, and compares the result with their own figure.

Result: 45.4830 percent, which rounds to the 45.5 of the authors' shipped figure (a difference of 0.037 percent of
the published value).
The sample sizes (9,726 respondents, 6,935 employed) and every segment of the shipped figures for the pooled
sample, the August wave, the November wave and the June pilot match to the printed decimal. See `out/checks.txt`.

Marks: our translation (Stata to Python); processed data (the survey files arrive with the weight `wgt5` and built
variables; the authors did not publish the code that builds the weights). The match is against the figure shipped in
the package; the article's own Figure 1a has not been read (the article is behind the publisher's access), so the
comparison with the article is still open. What was improved and how it was checked: see
[`../IMPROVEMENT-REPORT.md`](../IMPROVEMENT-REPORT.md).

## What each script does

- `code/headline.py`: the translation. Reads the wave files, applies the authors' cleaning (the not employed set to
  non-users at work; three drop rules; the intensity of use at work, outside work and overall), then takes weighted
  means with `wgt5` for three samples (all, employed, all). Writes one table per run to `out/headline_<run>.tsv`
  (N and the share of each intensity, in percent, unrounded; `total_users` is the sum of intensities 1 and up, the
  number printed at the end of each bar) and the row counts after each drop rule to `out/headline_<run>_rows.tsv`.
  The Stata lines translated are listed at the top of the script.
- `code/checks.py`: reads the labels printed on the authors' shipped figures and their sample-size files, compares
  them with our tables, checks that our append of the two waves equals the authors' shipped pooled file, and writes
  `out/checks.txt`.
- `code/check_tracker.py`: compares the August and November tables with the unrounded series the
  authors publish for their adoption tracker. Needs no file of the package. Writes `out/check_tracker.txt`.
- `test/run_test.py`: runs both main scripts on a made-up package, against a second version of the
  Stata rules written one respondent at a time, and checks that `checks.py` can fail. Writes `test/results.txt`.

## Input layout

Nothing is copied here. Both scripts take the path of the unpacked package folder `ms_replication/` (argument `--pkg`):

    ms_replication/rawdata/ai_wave29_wgts.dta, ai_wave30_wgts.dta, ai_wave31_wgts.dta, ai_wave2024_wgts.dta
    ms_replication/texinput/fig_aishare_w2024.pdf, fig_aishare_w30.pdf, fig_aishare_d_w31.pdf, fig_aishare_w29.pdf
    ms_replication/texinput/numbers/fig_aishare_*_{athome,atwork}.tex
    ms_replication/dofiles/ (read, not run: Stata is not needed)

## How to get the inputs

The package is public: the replication files of the Management Science article (doi 10.1287/mnsc.2025.02523, on the
publisher's page, supplemental material; the survey's own Data page, https://sites.google.com/view/covid-rps/data, links
there). The publisher's site refuses scripts, so download it through a browser and unzip it. Its sha256 is in
`inputs/SOURCES.tsv`. The survey data are the authors' Real-Time Population Survey, generative AI module, with weights.
The tracker file `GenAI_All_Series.json` is a plain download. The address below is the commit that was used (its sha256 is in
`inputs/SOURCES.tsv`); the file on the main branch has since grown:

    curl -sSL -o GenAI_All_Series.json https://raw.githubusercontent.com/ab-econ/genai_adoption_tracker/b9950868/GenAI_All_Series.json

## How to run

From the folder `improved/`:

    PKG=<path>/ms_replication
    python3 -I code/headline.py --pkg $PKG --wave 2024 --out out/headline_2024.tsv     # the headline
    python3 -I code/headline.py --pkg $PKG --wave 2024s --out out/headline_2024s.tsv   # from the shipped pooled file
    python3 -I code/headline.py --pkg $PKG --wave 30 --out out/headline_30.tsv
    python3 -I code/headline.py --pkg $PKG --wave 31 --out out/headline_31.tsv
    python3 -I code/headline.py --pkg $PKG --wave 31 --detail --out out/headline_31_detail.tsv
    python3 -I code/headline.py --pkg $PKG --wave 29 --out out/headline_29.tsv
    python3 -I code/checks.py --pkg $PKG --out out
    python3 -I code/check_tracker.py --tracker <path>/GenAI_All_Series.json --out out   # github.com/ab-econ/genai_adoption_tracker
    python3 test/run_test.py                                                            # needs no input

The first seven commands need the package, the eighth the tracker file. The last needs nothing.

Needs Python 3 with pandas and numpy; `checks.py` and `test/run_test.py` also need PyMuPDF (`fitz`). Each run takes a few seconds.

## Switches

- `--wave 2024`: append waves 30 and 31 as the authors' master script does; `2024s`: read their shipped pooled file;
  `29`, `30`, `31`: one wave.
- `--detail`: the detailed intensity scale (used every day, more than one day, one day, not last week), which the
  authors use for the November wave's own figure.

## Choices

Every choice the paper and the code do not settle is in `out/choices.tsv`. The ones that matter: the target is the
article's 45.5, not the 39.6 of the February 2025 working paper (the weights changed between editions: the package's
do-files use `wgt5`, and its documentation, page 3, says the older weight `wgt3` replicates earlier editions; not run); the weights are taken as shipped; the value codes come from the data files' own labels, which
disagree with the order printed in the survey documentation and agree with the authors' code.

## Not done

The 1984 computer-use rates of Figure 2 (a last tier that adds no level), the
December 2024 SWAA comparison (Figure 1b), and the rebuilding of the weights (the raking code is not in the package).
