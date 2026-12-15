# How Financing Shapes Carbon Metrics in Green Bond Portfolios

## Replication materials for version 8.2

Download Green_Bonds_Replication_v8_2.zip and verify the archive with SHA256SUMS. In a clean directory extract the ZIP, install the requirements under Python 3.12 and run the following commands in order.

    python -m pip install -r requirements.txt
    python integrity.py
    python run.py

The full analysis runs offline after installation. To reproduce Table S30 separately run python denominators.py. The script reads analysis/comparison37.csv and writes sensitivity/tableS30.csv. Section S27 compares two weighting rules for savings per committed dollar with full expected savings per dollar allocated. It covers 37 continuing IBRD projects, an alternative P155007 estimate and 27 exact matches. The embedded README maps the remaining analyses to the manuscript. Original reports remain with the providers.
