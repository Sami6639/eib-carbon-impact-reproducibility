"""Generate Table S30 with the same project set at both dates."""
from pathlib import Path
import csv
from math import fsum,isclose
root=Path(__file__).resolve().parent
with (root/'analysis/comparison37.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
assert len(rows)==len({r['id'] for r in rows})==37
out=root/'sensitivity'
out.mkdir(exist_ok=True)
with (out/'tableS30.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['projects','P155007_tonnes','metric','FY2024','FY2025','growth_pct'])
    for sample in [rows,[r for r in rows if float(r['G0'])==float(r['G1'])]]:
        for target in ([1200000,520000] if len(sample)==37 else [1200000]):
            levels=[]
            for t in '01':
                a,c,g=([float(r[k+t]) for r in sample] for k in 'ACG')
                assert min(a+c)>0
                for i,r in enumerate(sample):
                    if r['id']=='P155007':
                        assert g[i]==1200000
                        g[i]=target
                m=fsum(x*y/z for x,y,z in zip(a,g,c))/fsum(a)
                k=fsum(g)/fsum(c)
                l=fsum(g)/fsum(a)
                assert isclose(l,k/(fsum(a)/fsum(c)),rel_tol=1e-12)
                levels.append([m,k,l])
            for label,x,y in zip('MKL',*levels):
                w.writerow([len(sample),target,label,format(x,'.10f'),format(y,'.10f'),format(100*(y/x-1),'.10f')])
print('Table S30 verified')
