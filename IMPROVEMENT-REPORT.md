# Improvement report: AI investment and income inequality across countries, rebuilt from public data

| | |
|---|---|
| Study | Artificial intelligence, services globalisation and income inequality |
| Authors | Giulio Cornelli, Jon Frost and Saurabh Mishra, 2023 |
| Version used | BIS Working Papers No 1135, October 2023, https://www.bis.org/publ/work1135.htm |
| Census score before | 3 of 6: code not published |
| Census score after | 4 of 6: the full chain runs from public files, and the main number does not come out; mark "our code; a miss" |
| Date | 25 December 2026 |
| Done by | Claude Opus 5.6 (claude-opus-5-6), under the census project's improvement protocol |
| Cost | 5.32 dollars at API list prices: 1.03 for the searches, the code and its checks and 4.29 for the second check and this repository |

## 1. Summary

The authors describe their data and their equation but publish no code and no data set. This improvement builds the panel from public files and estimates column I of Table 2, the link between AI investment per head and the log of the Gini index. The paper reports 0.0005 (standard error 0.0002). We get 0.00017 (0.00014), so the number does not come out, and the new score says that the chain can be run and checked, not that the result is confirmed.

## 2. What the authors published

- The working paper names every source and gives the equation in full. It has no data file, no code and no statement on availability.
- The census searched on 18 November 2026: the BIS page, GitHub, Zenodo, OSF, Dataverse, Hugging Face and the web. No materials of this paper were found.
- One author also worked on the Stanford AI Index. Its public folder for 2019 has private AI investment by country for 2009 to 2019. That table is used here. The paper does not say which edition of the investment data it used.

## 3. What was improved

- **The panel** (`code/run_all.py`). 86 countries, 2010 to 2019, from six public sources: inequality (UNU-WIDER), AI investment (AI Index), trade, bank credit, foreign investment and population (World Bank), government consumption (Penn World Table) and education (UN).
- **Table 2.** All seven columns are estimated with country and year effects and standard errors clustered by year.
- **Variants.** Eight versions change one or two choices that the paper leaves open (`out/variants.tsv`).

## 4. How it was checked

The builder ran these checks. All choices and the rule for a match were written before any estimate (`log/frozen.txt`). The results are in `out/checks.txt`.

- **Main number: a miss.** Coefficient 0.000167 against 0.0005. Standard error 0.000141 against 0.0002. The p value is 0.27, and the paper marks two stars.
- **The other columns: none within 4 percent.** Five of the six have the sign of the paper. For the income of the top tenth we get 65.2 (26.6) against 96.0 (19.2). For the middle tenth, 11.1 (2.5) against 26.7 (7.3).
- **What agrees.** The 86 countries, the smallest and largest Gini (15.16 and 72.88) and the R-squared to two digits (0.98). The R-squared says little here, because country effects explain most of it.
- **What does not agree.** We have 744 rows and the paper has 701. The mean of AI investment per head is 5.96 dollars against 5.10, and its standard deviation 21.15 against 13.67.
- **Variants.** None of the eight meets the rule. The coefficients run from 0.00002 to 0.00039, all positive. The largest comes from cutting the extreme values of AI investment and the controls at the 1st and 99th percentiles.
- **Tests that must fail.** Three wrong versions do not meet the rule: total AI investment, the Gini without the log, and no country effects. When the AI series is given to other countries at random, 1 draw in 200 meets it. The first of these tests is weak: total investment is in dollars, so its coefficient is far too small to round to 0.0005.
- **The estimator.** A second library (statsmodels) gives the same coefficient and standard error. A run without one input stops with a message. A planted error in one country's population changes the result.
- **The panel** (added at the second check). `test/test_panel.py` computes AI investment per head for 11 countries a second way from the raw files and finds the same values. Seven single values that Table 1 prints as a minimum or maximum are in our panel, in the country and year expected.
- **After the fact, to explain the miss.** The largest AI value in our data is 291.84 dollars a head (Israel, 2018), and the largest in Table 1 is 65.01. If our values are capped at 65.01, the coefficient is 0.00053 (0.00020), and this form would meet the rule. It still has 744 rows. With the same cap and the years 2010 to 2018, which give the printed 701 rows, it is 0.00031 (0.00012), and the rule is not met. Without Israel it is 0.00047 (0.00014). All of these were computed after the miss was known, and the cap comes from the paper's own table, so they do not count as a match. They suggest that, in our data, the result depends on how a few very high values are treated. The paper does not mention a cap.

### Second check, 25 December 2026

Another instance of the same model wrote its own program from the frozen choices and the paper before it opened this one. It got the same main number, 0.000167 (0.000141), with 744 rows and 86 countries, and the same eight variants. Three choices without a variant were changed one at a time: controls not carried to the ends of the period give 0.000163, investment divided by the population of its own year gives 0.000165, and clustering by country gives a standard error of 0.000221. None brings a match. Two errors planted in a copy (one country's AI series lost, a sum over four years) were not seen by the first tests, so the panel test was added. It catches both. The reason for keeping 2019 was corrected (section 6). The main number did not move.

## 5. What it does not do

- It does not confirm or refute the paper. Our AI series is not the authors' series.
- It does not rebuild Table 3 (AI investment by field), the results on services exports, productivity or employment.
- It says nothing about cause. The authors say the same of their own estimates.

## 6. Choices the paper does not state

All are in `out/choices.tsv`. The ones that matter most:

- **Extreme values:** not cut. Several maxima in Table 1 suggest a cut near the 99th percentile, but the text states none.
- **AI investment:** the sum over the year and the four years before. The public table starts in 2009, so the sums for 2010 to 2012 are short. Countries without an entry count as zero.
- **Rows:** Gini values are filled in only between two observed years. Controls are also carried to the ends of the period, because one listed country (Canada) has no credit figure after 2008. Leaving out 2019 gives exactly 701 rows and 86 countries. We keep 2019 because the text says 2010 to 2019, and footnote 13 speaks of ten time periods. The means of Table 1 do not settle the question (`out/table1.tsv`). Mean incomes and trade are nearer to the paper with 2019: for the top tenth 75,313 with 2019 and 73,894 without, against 75,624. The Gini and the education index are slightly nearer without it. Either way the main number is a miss: 0.00017 with 2019 and 0.00002 without.
- **Correction, 25 December 2026 (second check):** an earlier version of this report gave another reason to keep 2019, that one printed minimum of Table 1 (foreign investment, -11.68) is the value of Ireland in 2019. That reason is weak. Another printed minimum (mean income of the top tenth, 7,631) is the value of Cambodia in 2009, a year outside the sample. So the limits in Table 1 may come from the wider data set of 2009 to 2020 that its note mentions. No choice and no estimate changed
- **World Bank edition:** December 2021, from the bank's public archive. The current edition has no trade figures for three of the 86 countries.

## 7. How to get the data

The repository holds no data. `inputs/SOURCES.tsv` lists each file with its address, date and hash.

- **Inequality:** UNU-WIDER, WIID Companion, version 31 May 2021, https://doi.org/10.35188/UNU-WIDER/WIIDcomp-310521. The site refuses scripts, so a person downloads the file in a browser.
- **AI investment:** the public folder of the AI Index 2019 report, chapter 4.2.
- **World Bank:** the public interface, archive of past editions, December 2021 and July 2022.
- **Penn World Table 10.01:** https://doi.org/10.34894/QT5BCC.
- **Education:** UN Human Development Report 2021/22, https://hdr.undp.org.
- **The paper:** its list of countries (Table A3) is read from the PDF.

## 8. How to run it

Python 3.11 with pandas 2.2, numpy 1.26, scipy 1.13, PyMuPDF 1.27 and openpyxl. The first test also needs statsmodels. From the folder `improved/`:

    python3 code/run_all.py <inputs folder>
    python3 test/test_all.py <inputs folder>
    python3 test/test_panel.py <inputs folder>

## 9. Files

- `code/`: the program, and the printed numbers of Tables 1 and 2 it is compared with.
- `test/`: the tests of the estimator, of a missing input, of a planted error and of the panel.
- `out/`: `table2.tsv`, `table1.tsv`, `variants.tsv`, `diagnostics.tsv`, `checks.txt`, `choices.tsv`, `notes.txt`.
- `log/frozen.txt`: the choices and the match rule, written before the estimate.
- `inputs/SOURCES.tsv`: the list of inputs.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
