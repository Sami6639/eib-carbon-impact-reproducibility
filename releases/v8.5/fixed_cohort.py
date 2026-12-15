"""Table S33. Full annual estimates and recalculated financial weights."""
from pathlib import Path
from math import fsum, isclose
import csv
root = Path(__file__).resolve().parent
def read(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
years = (2023,2024,2025)
panel = read('validation/results/carbon212.csv')
groups = {y:[r for r in panel if int(r['year'])==y] for y in years}
for rows in groups.values():
    assert len(rows)==len({r['id'] for r in rows})
ids = sorted(set.intersection(*({r['id'] for r in g} for g in groups.values())))
historical = next(r for r in read('history/out/balanced.csv') if r['start']=='2022')
assert len(ids)==20 and ids==sorted(historical['ids'].split())
s31 = {int(r['FY']):r for r in read('sensitivity/tableS31.csv')}
def levels(records):
    a,c,g = zip(*records)
    assert min(a)>0 and min(c)>0
    return fsum(x*z/y for x,y,z in records)/fsum(a),fsum(g)/fsum(c),fsum(c),fsum(g)
def snapshot(rows,suffix):
    return {r['id']:tuple(float(r[k+suffix]) for k in 'ACG') for r in rows}
result=[]
previous=None
for y,rows in groups.items():
    start,end = snapshot(rows,'0'),snapshot(rows,'')
    if previous is not None:
        assert all(previous[i]==start[i] for i in ids)
    previous=end
    def change(keys):
        left,right = [levels([s[i] for i in keys]) for s in (start,end)]
        return [100*(right[j]/left[j]-1) for j in (0,1)]+[right[j]-left[j] for j in (2,3)]
    m,k,dc,dg=change(ids)
    full=change(sorted(start))
    assert all(isclose(full[i],float(s31[y][key]),abs_tol=1e-8) for i,key in enumerate(('M','K')))
    result.append([y,len(ids),m,k,dc,dg,len(rows),full[0],full[1],full[2]])
with (root/'sensitivity/tableS33.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('FY fixed_n fixed_M_pct fixed_K_pct fixed_delta_C_USDm fixed_delta_G_tonnes paired_n paired_M_pct paired_K_pct paired_delta_C_USDm'.split())
    for row in result:
        w.writerow([format(v,'.12g') for v in row])
print('Table S33 verified against the FY2022 cohort register and Table S31.')
