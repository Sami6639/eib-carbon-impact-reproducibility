# Replication guide

Use Python 3.12 in a fresh copy of the directory containing run.py. In the submission package this directory is Data_and_Code. Run the following commands in order.

    python -m pip install -r requirements.txt
    python integrity.py
    python run.py

Check file integrity before running the analysis. Calculations run offline after installation and replace derived outputs. File names remain stable across analyses. The table below uses the numbering in the submitted manuscript. The technical notes retain the original computational identifiers.

## Main article

Tables 1–5 use article/table1.csv through article/table5.csv. Table 5 also uses article/table5B.csv for portfolio errors. Figures 1–3 are in article as figure1, figure2 and figure3 in PNG and PDF formats.

## Supplement

| Exhibit | Content | Data or calculation |
| --- | --- | --- |
| Figure S1 | Selection stages | extension/screen.csv and extension.py |
| Table S1 | Project characteristics | extension/selection.csv and extension/composition.csv |
| Table S2 | Financial denominators | article/bank_bridge.csv |
| Table S3 | Four-report cohort | history/extra/full.csv (base, stock, start 2022) |
| Table S4 | Transaction contributions | article/tableS4a.csv |
| Table S5 | Equivalence tests | robustness/results/models.csv |
| Table S6 | Allocation substitutions | exhibits/loan_transfer.csv |
| Table S7 | Eligibility bounds | robustness/results/bounds.csv |
| Table S8 | Annual signed contributions | article/annual_errors.csv (main) |
| Table S9 | Valuation thresholds | conditional/valuation.csv |
| Table S10 | Attribution orders | extension/shapley.csv |
| Table S11 | Sample sensitivity | article/table5B.csv |
| Table S12 | Project exclusions | sensitivity/tableS29.csv |
| Table S13 | Annual comparisons | sensitivity/tableS31.csv |
| Table S14 | Fixed cohort | sensitivity/tableS33.csv |
| Table S15 | Exchange rates | sensitivity/tableS32.csv |
| Table S16 | Illustrative reconciliation | Reporting template in Section S13, with no estimated coefficients |

## Source records

The IBRD register history/src/documents.csv includes the annual reports for FY2015–25. For FY2015 and FY2016, history/src/early.csv provides the PDF pages and row numbers. Blank hash fields for those two reports indicate that only the source links were recorded. For P155007, filter history/src/basic/ibrd_input.csv by project and year. Use history/src/api.csv for monthly data, history/src/basic/sources.csv for EIB workbooks and adb/sources.csv for ADB reports.

The analysis uses 142 consistent identifiers after four conflicts among 146 matches. The excluded group in Table S1 comprises 105 of those 142. In Table S13 the columns M_G0 and K_G0 hold expected savings at opening values. The shares and scope sensitivities use overlapping observations.
