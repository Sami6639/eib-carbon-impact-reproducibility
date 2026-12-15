# Green bond portfolio replication materials

Version 7.0 · 15 December 2026

Download [the archive](Green_Bonds_Replication_v7_0.zip) and compare its SHA-256 digest with [SHA256SUMS](SHA256SUMS). Extract into a fresh directory. The enclosed README maps the five tables and three figures to the scripts and their source records. Use Python 3.12 and run the following commands from the extracted archive root.

```sh
python -m pip install -r requirements.txt
python integrity.py
python run.py
```

The analysis works offline after installation. The archive contains code and analytical data only. Refer to the source registers for the original issuers’ reports.

Use this directory for version 7.0. Files outside it belong to earlier analyses. In addition to the original project extracts, this archive provides the annual error calculations, concentration tests and leave-one-year-out comparisons. See `article/table5B.csv` and the documentation inside the archive.
