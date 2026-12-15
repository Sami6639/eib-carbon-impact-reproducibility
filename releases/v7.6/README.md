# Green bond portfolio replication materials

Version 7.6 · 15 December 2026

Download [the archive](Green_Bonds_Replication_v7_6.zip) and check its SHA-256 against [SHA256SUMS](SHA256SUMS). Extract to a new directory. From its root, using Python 3.12, run

```sh
python -m pip install -r requirements.txt
python integrity.py
python run.py
```

The full offline run includes the earlier analysis plus the selection, five-factor Shapley, loan membership and commitment limit checks for Tables S25–S28. To run only those checks on the supplied extracts use `python extension.py`. See the enclosed README for the input register and file map. These are retrospective accounting checks. Original reports remain with the issuers.

Use only the archive in this directory for v7.6. Files outside this directory belong to earlier revisions.
