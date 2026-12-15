"""Run via run.py or directly with Python 3.12. Uses the unmodified IBRD comparison37.csv."""
from pathlib import Path
import csv
from itertools import combinations
from math import fsum
root = Path(__file__).resolve().parent
(root/"sensitivity").mkdir(exist_ok=True)
with (root/'analysis/comparison37.csv').open(encoding='utf-8-sig') as f:
    data = [{k:float(v) if k!='id' else v for k,v in row.items()} for row in csv.DictReader(f)]
assert len(data)==len(set(r['id'] for r in data))==37
bounded=[r for r in data if max(r['b0'],r['b1'])<=1]
exact=[r for r in bounded if r['G0']==r['G1']]
assert len(bounded)==35 and len(exact)==25
def measure(rows,date,share_date=None,alternative=False):
    def savings(r):
        g=520000 if alternative and r['id']=='P155007' else r['G'+date]
        return g if share_date is None else g*r['b'+share_date]*r['e'+share_date]
    m=fsum(r['A'+date]*savings(r)/r['C'+date] for r in rows)/fsum(r['A'+date] for r in rows)
    k=fsum(savings(r) for r in rows)/fsum(r['C'+date] for r in rows)
    return m,k
def growth(x,y): return 100*(y/x-1)
def test(rows,kind,alt):
    if kind=='full_M_vs_K':
        m0,k0=measure(rows,'0')
        m1,k1=measure(rows,'1')
        return growth(m0,m1),growth(k0,k1)
    m0=measure(rows,'0','0',alt)[0]
    return tuple(growth(m0,measure(rows,'1',s,alt)[0]) for s in ('0','1'))
with (root/'sensitivity/project_deletions.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['test','original_n','P155007_scenario_tonnes','omitted','retained_n','first_growth_pct','second_growth_pct','positive_to_negative'])
    for kind,source,alt in [('full_M_vs_K',data,False)]+[('M_opening_vs_current_shares',pool,a) for pool in (data,bounded,exact) for a in (False,True)]:
        for size in range(3 if kind=='full_M_vs_K' else 2):
            outcomes=[]
            for skip in combinations([r['id'] for r in source],size):
                rows=[r for r in source if r['id'] not in skip]
                u,v=test(rows,kind,alt)
                result=int(u>0 and v<0)
                outcomes.append(result)
                w.writerow([kind,len(source),520000 if alt else 1200000,'+'.join(skip) or 'none',len(rows),f'{u:.10f}',f'{v:.10f}',result])
            print(kind,len(source),alt,size,sum(outcomes),len(outcomes))
# Reconcile Table S29 and joint exclusions using the same omitted identifiers.
with (root/'sensitivity/project_deletions.csv').open() as f:
    results=list(csv.DictReader(f))
def require(ok,detail):
    if not ok: raise ValueError(detail)
require(len(results)==904,'Unexpected scenario count')
require(len({(r['test'],r['original_n'],r['P155007_scenario_tonnes'],r['omitted']) for r in results})==904,'Duplicate identifiers')
expected={(37,1200000):(36,8.261,-3.495),(37,520000):(3,11.891,1.739),
          (35,1200000):(34,9.216,-2.693),(35,520000):(3,12.878,2.582),
          (25,1200000):(20,0.242,-13.961),(25,520000):(23,2.652,-9.669)}
summary=[]
joint={}
for kind,n,target in [('full_M_vs_K',37,1200000)]+[('M_opening_vs_current_shares',n,t) for n,t in expected]:
    group=[r for r in results if r['test']==kind and int(r['original_n'])==n and int(r['P155007_scenario_tonnes'])==target]
    base,=[r for r in group if r['omitted']=='none']
    singles=[r for r in group if int(r['retained_n'])==n-1]
    require(len(singles)==n,'Missing deletion')
    success={r['omitted'] for r in singles if int(r['positive_to_negative'])}
    first,second=(float(base[k]) for k in ['first_growth_pct','second_growth_pct'])
    if kind=='full_M_vs_K':
        pairs=[r for r in group if r['retained_n']=='35']
        require(len(pairs)==666 and sum(int(r['positive_to_negative']) for r in pairs)==665,'Paired exclusions')
        goal=(37,8.993,-2.866)
    else:
        goal=expected[n,target]
        if n==25:joint[target]=success
    require((len(success),round(first,3),round(second,3))==goal,(kind,n,target))
    summary.append([kind,n,target,f'{first:.3f}',f'{second:.3f}',len(success),n])
require(len(joint[1200000] & joint[520000])==19,'Joint deletions')
with (root/'sensitivity/tableS29.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['test','projects','P155007_tonnes','first_pct','second_pct','positive_then_negative','single_deletions'])
    w.writerows(summary)
print('Verified 904 cases, 7 summary rows and 19 common reversals among 25 single exclusions.')
