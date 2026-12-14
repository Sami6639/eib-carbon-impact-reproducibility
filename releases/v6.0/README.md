# Green bond portfolio replication materials

Version 6.0 · 14 December 2026

Download [the archive](Green_Bonds_Replication_v6_0.zip) and compare its SHA-256 digest with [SHA256SUMS](SHA256SUMS). Extract into a fresh directory. The enclosed README maps the five tables and three figures to the scripts and their source records. Use Python 3.12 and run the following commands from the extracted archive root.

```sh
python -m pip install -r requirements.txt
python integrity.py
python run.py
```

The analysis works offline after installation. The archive contains code and analytical data only. Refer to the source registers for the original issuers’ reports.
