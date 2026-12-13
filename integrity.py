"""Check distributed files before running the analysis."""
import hashlib
from pathlib import Path
base = Path(__file__).resolve().parent
rows=(base/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines()
for row in rows:
    digest,name=row.split('  ',1)
    if hashlib.sha256((base/name).read_bytes()).hexdigest()!=digest:
        raise ValueError('File mismatch: '+name)
print('Verified',len(rows),'files')
