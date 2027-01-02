# Improvement of "The Rapid Adoption of Generative AI" (Bick, Blandin and Deming)

Management Science 72(10), 2026, https://doi.org/10.1287/mnsc.2025.02523 (working paper editions from 2024).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors wrote the
headline chain in Stata, which is licensed software. This work translates it to Python and compares the result (45.48 percent of US
adults aged 18 to 64 using generative AI, against the published 45.5) with the authors' figures and their public tracker series. Everything is
in `improved/`. It holds none of the authors' materials: no paper, no survey file, no figure.

## Where to get the original materials

- **The article**: https://doi.org/10.1287/mnsc.2025.02523 (publisher's access). The October 2025 edition of the paper is linked from
  https://sites.google.com/view/covid-rps/generative-ai.
- **The authors' replication package** (Stata code, survey files with weights, finished figures): supplemental material of the article, through a
  browser. The publisher's site refuses scripts. The checksum is in `improved/inputs/SOURCES.tsv`.
  A reader gets it from the journal under the journal's own terms, after a form. Read them first: they allow the use of the package only to
  verify the main results of the paper. That is the only use made of it here.
- **The authors' adoption tracker** (result series, no code): https://github.com/ab-econ/genai_adoption_tracker. A plain download, used by
  `improved/code/check_tracker.py`:
  https://raw.githubusercontent.com/ab-econ/genai_adoption_tracker/b9950868/GenAI_All_Series.json

## Running

Python 3 with pandas and numpy, and PyMuPDF for `checks.py` and the test. From `improved/`:

    python3 test/run_test.py                                  # made-up package, needs no input
    python3 -I code/check_tracker.py --tracker GenAI_All_Series.json --out out    # needs the tracker file
    python3 -I code/headline.py --pkg <path>/ms_replication --wave 2024 --out out/headline_2024.tsv   # needs the package

The other runs and the checks against the package are listed in `improved/README.md` and in section 8 of the report.
