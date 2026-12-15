# How Financing Shapes Carbon Metrics in Green Bond Portfolios

## Replication materials for version 8.3

Verify Green_Bonds_Replication_v8_3.zip against SHA256SUMS and extract into a clean directory. Use Python 3.12 from the extracted directory.

    python -m pip install -r requirements.txt
    python integrity.py
    python run.py

After installation the analysis runs offline. For Sections S28 and S29 alone, run python annual_tests.py. The four outputs in sensitivity cover ten matched annual comparisons (FY2016–25), project omissions, illustrative targets and seven opening-rate scenarios (FY2019–25). The windows overlap and include the main FY2025 comparison. The embedded README documents inputs and definitions. The separate script and CSV files here are convenience copies. Original reports remain with the providers.
