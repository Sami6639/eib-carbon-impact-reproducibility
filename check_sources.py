"""Optional, separate comparison against the original EIB workbooks."""
import hashlib,sys
from pathlib import Path
import openpyxl,pandas as pd
for r in pd.read_csv(Path(__file__).with_name('cab_summary.csv')).itertuples():
 p=Path(sys.argv[1])/r.file
 assert hashlib.sha256(p.read_bytes()).hexdigest()==r.sha256
 w=openpyxl.load_workbook(p,read_only=True,data_only=True)
 assert abs(w[r.sheet][r.cell].value-r.signed)<1e-9
 w.close()
 print('Verified',r.year,r.sheet,r.cell)
