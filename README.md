# Improvement of "Artificial intelligence, services globalisation and income inequality" (Cornelli, Frost and Mishra)

BIS Working Papers No 1135, October 2023.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, that builds the country panel from public files and estimates Table 2 of the paper. The main number does not come out:
0.00017 (0.00014) here, 0.0005 (0.0002) in the paper. Everything is in `improved/`. The repository holds none of the authors' materials and no
input data.

## Where to get the original materials

The authors published no code and no data for this paper. All inputs are public. Put each file in one inputs folder, under the name in the first
column of `improved/inputs/SOURCES.tsv`, which also gives the address, the date and the hash.

- **The paper**: https://www.bis.org/publ/work1135.pdf. The program reads the list of countries (Table A3) from it.
- **Income inequality**: UNU-WIDER, WIID Companion, version of 31 May 2021, https://doi.org/10.35188/UNU-WIDER/WIIDcomp-310521. Download it in a
  browser, from the page of previous versions.
- **AI investment**: AI Index 2019, public data folder, chapter 4.2, workbook of private investment by country.
- **Trade, bank credit, foreign investment, population**: World Bank, World Development Indicators, archived editions of December 2021 and July 2022.
- **Government consumption**: Penn World Table 10.01, Stata file, https://doi.org/10.34894/QT5BCC. Save it as `look/pwt_a`.
- **Education**: UN Human Development Report 2021/22, https://hdr.undp.org.

## Running

Python 3.11 with pandas, numpy, scipy, PyMuPDF and openpyxl. The first test also needs statsmodels. From `improved/`:

    python3 code/run_all.py <inputs folder>           # Table 2, the variants and the checks, in out/
    python3 test/test_all.py <inputs folder>          # the estimator, a missing input, a planted error
    python3 test/test_panel.py <inputs folder>        # the panel, computed a second way
