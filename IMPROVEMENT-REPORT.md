# Improvement report: The Rapid Adoption of Generative AI

| | |
|---|---|
| Study | The Rapid Adoption of Generative AI |
| Authors | Alexander Bick, Adam Blandin and David J. Deming, 2026 (working paper editions from 2024) |
| Version used | Management Science 72(10), 8440-8456, https://doi.org/10.1287/mnsc.2025.02523, through its replication package. The article itself was not read (access is restricted). Passages and page numbers are from the October 2025 edition, https://doi.org/10.20955/wp.2024.027 |
| Census score before | 4 of 7: code not published, as the census records it today. The replication package does hold the authors' Stata code and survey files (see section 2) |
| Census score after | 6 of 7: the chain runs from processed data and matches the headline; marks "our translation", "processed data" and "matched against the figure in the package, article's Figure 1a not read" |
| Date | 17 December 2026 (searches, code, checks); 21 December 2026 (second check, this report) |
| Done by | Claude Opus 5.5 (searches, code, checks) and Claude Opus 5.6 (second check, report), under the census project's improvement protocol |
| Cost | 8.02 dollars at API list prices: 5.89 for the searches, the code and its checks (17 December) and 2.13 for the second check (21 December) |

## 1. Summary
The authors published their survey files and their code, and the code needs Stata, which is licensed software. This work
translates the part that makes the headline to Python and runs it on the authors' files. It gives 45.48 percent of US
adults aged 18 to 64 using generative AI, against the published 45.5, so the headline can now be checked with free software.
This moves the study from 4 to 6 of 7. The run on the authors' files was made once, on 17 December 2026. The package is on a
disk that was not connected and the publisher's site refuses scripts, so the second check of 21 December worked without it.

## 2. What the authors published
- The replication package of the Management Science article (134,657,501 bytes): 44 Stata do-files, the survey files of the
  2024 waves with weights, the finished figures and the documentation of the survey questions. It was downloaded on 20
  November 2026 through a browser. The publisher's site refuses scripts.
- The authors' adoption tracker, https://github.com/ab-econ/genai_adoption_tracker: result series without code. The same
  series are on FRED.
- The survey site, https://sites.google.com/view/covid-rps: its Data page links the package to the publisher's page. Its
  generative AI page links the October 2025 edition of the paper.

Searched on 17 December 2026 for a newer package or a version in free software: GitHub, Zenodo, OSF and Harvard Dataverse,
nothing found. openICPSR answered with an error. The two pages of the survey site were read again on 21 December 2026, with
the same result.

## 3. What was improved
- `code/headline.py` translates the authors' Stata steps for Figure 1a: append the August and November 2024 waves, recode,
  apply three drop rules, build the intensity of use, and take weighted shares. The Stata lines are listed at its top.
- `code/checks.py` compares the results with the labels of the authors' finished figures and with their sample-size files.
- `code/check_tracker.py` compares the results with the authors' public tracker series (added on 21 December).
- `test/run_test.py` tests the code on a made-up package (added on 21 December).

## 4. How it was checked
**On the authors' files, 17 December 2026: passed.** All 59 printed numbers match to the printed decimal (`out/checks.txt`).

| Pooled August and November 2024 | Ours | Figure in the package | October 2025 edition, Figure 1a |
|---|---|---|---|
| Overall | 45.4830 | 45.5 | 45.5 |
| For work (employed) | 32.1267 | 32.1 | 32.1 |
| Outside work | 37.6646 | 37.7 | 37.7 |
| Overall, every day last week | 10.4786 | 10.5 | 10.4 |
| For work, every workday last week | 10.5786 | 10.6 | 10.5 |
| Outside work, at least one day last week | 24.7133 | 24.7 | 24.8 |
| Respondents | 9,726 | 9,726 | 9,726 |
| Employed respondents | 6,935 | 6,935 | 6,935 |

The other six segments agree in all three columns. The August wave alone gives 44.62 (44.6 in the package), the November
wave 46.34 (46.3) and the June pilot 43.87 (43.9).

**Not repeated on 21 December.** The package was on a disk that was not connected, and it cannot be downloaded by script.
The headline run and the 59 comparisons therefore rest on one run. The second check did the following without the package.

- **Against the authors' unrounded tracker series: passed.** 18 of 18 values agree within 0.000002 percentage points: any use,
  use last week and daily use, for the three samples, in August and in November (`out/check_tracker.txt`). The tracker has no
  pooled value. The plain average of its two overall values is 45.478.
- **Pooled run against the two waves: passed.** One weight on August (0.497 overall, 0.494 for the employed) gives every
  pooled intensity from the two waves, as it must when one file is the two waves appended.
- **Reading: passed.** The Stata lines, as copied in the record of 17 December, were compared again with the Python, line by line. The paper
  was read again. Overall use is a yes to either question (Section 3, p. 6). The work sample is the employed (note to
  Figure 1, p. 7). The rows left out agree with Online Appendix A.1 (p. 1): 154 and 145 employed people who were absent
  from work last week, and 112 and 113 people with no occupation code and so no weight.
- **Execution test on a made-up package: passed, 46 of 46.** The Stata rules were written a second time, one respondent at a
  time, and give the same counts and shares in every run. The checks script fails when one label, one count or one row is
  changed. Six errors planted in the code were each caught.

## 5. What it does not do
- It does not rebuild the survey weights. They are used as the authors published them. The code that makes them is not in the
  package. The weights include an adjustment for people who under-report having heard of generative AI, which raises use by
  about 5 to 6 percentage points (Online Appendix A.2.1, p. 5).
- It has not been compared with the article's own Figure 1a. The article's public abstract says 45 percent overall, and for
  work 27 percent in the last week and 10 percent every workday. The first two agree with our values. The third does not
  settle which segment labels the article prints: ours is 10.58 and the October 2025 edition prints 10.5.
- It does not give the 39.6 percent of the February 2025 working paper, which used other weights.
- It covers Figure 1a only. The December 2024 survey of Figure 1b, the comparison with computers in Figure 2, and the
  results on hours, time saved and productivity are not translated.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- Target: 45.5 percent, not the 39.6 of the February 2025 edition.
- Segments: compared with the figure in the package, which differs from the October 2025 edition by 0.1 in three places.
- Codes of the last-week questions: taken from the labels inside the data files. The survey documentation (pages 12 and 13)
  lists the answers in another order. The authors' code agrees with the labels.
- Missing values: treated as Stata does. A missing value is kept by a rule that drops negative values, and it is ignored when the higher
  of two values is taken.

## 7. How to get the data
- The replication package: supplemental material of https://doi.org/10.1287/mnsc.2025.02523, through a browser. The file is
  `mnsc.2025.02523.zip`; its sha256 is in `inputs/SOURCES.tsv`. It was obtained for this work.
- The tracker file: `GenAI_All_Series.json` in https://github.com/ab-econ/genai_adoption_tracker, a plain download. The commit
  used is b9950868: https://raw.githubusercontent.com/ab-econ/genai_adoption_tracker/b9950868/GenAI_All_Series.json. Its
  sha256 is in `inputs/SOURCES.tsv`. It was obtained.

No data file is included here.

## 8. How to run it
Python 3 with pandas and numpy, and PyMuPDF for `checks.py` and the test. Second check run with Python 3.11.11, pandas 2.2.3,
numpy 1.26.4 and PyMuPDF 1.27.2. `PKG` is the unpacked folder `ms_replication`.

From the folder `improved/`:

```
python3 -I code/headline.py --pkg $PKG --wave 2024 --out out/headline_2024.tsv
python3 -I code/headline.py --pkg $PKG --wave 2024s --out out/headline_2024s.tsv
python3 -I code/headline.py --pkg $PKG --wave 30 --out out/headline_30.tsv
python3 -I code/headline.py --pkg $PKG --wave 31 --out out/headline_31.tsv
python3 -I code/headline.py --pkg $PKG --wave 31 --detail --out out/headline_31_detail.tsv
python3 -I code/headline.py --pkg $PKG --wave 29 --out out/headline_29.tsv
python3 -I code/checks.py --pkg $PKG --out out
python3 -I code/check_tracker.py --tracker GenAI_All_Series.json --out out
python3 test/run_test.py
```

The first seven need the package. The eighth needs the tracker file. The last one needs nothing.

## 9. Files
- The authors' code and data are in their package (section 7). None of it is included here.
- Top folder: this report, `README.md` and `.gitignore`.
- improved/ (the files of this work): `README.md`; `code/`, the three scripts; `out/`, our tables, the two check files and
  the choices; `test/`, the execution test and its result; `inputs/SOURCES.tsv`, where each input comes from.
