"""Tables S16-S17 and Sections 3-6. Uses only frozen extracts and Python standard library."""
from pathlib import Path
from zipfile import ZipFile
from io import StringIO
import csv,math
from decimal import Decimal, ROUND_HALF_UP
base=Path(__file__).resolve().parent
root=base/'sensitivity_results'
root.mkdir(exist_ok=True)
def read(z,n):
 return list(csv.DictReader(StringIO(z.read(n).decode('utf-8-sig'))))
def write(name,fields,rows):
 with (root/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(fields.split());w.writerows(rows)
def source(name):
 with (base/'checks'/'data'/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
rows=source('ledger.csv')
hist=source('main.csv')
with ZipFile(base/'archive'/'Green_Bonds_Replication_v2_0.zip') as w:
 pairs=read(w,'data/IBRD_pairs.csv')
 loans=read(w,'data/loan_status_locators.csv')
 eib=read(w,'data/EIB_pairs.csv')
data={(r['id'],int(r['year'])):r for r in rows}
ids=sorted(set(k for k,y in data))
assert len(ids)==29 and len(data)==len(rows)==87
def G(k,t):
 return Decimal(data[k,t]['G'])
def rounded(x):return x.quantize(Decimal('1'),rounding=ROUND_HALF_UP)
same=[k for k in ids if G(k,2023)==G(k,2024)==G(k,2025)]
assert len(same)==21
def sample(t,p=pairs):
 return {r['id']:r for r in p if r['year']==str(t) and all(r[v]!='' for v in ('A','A0','C','C0','G','G0')) and min(float(r[v]) for v in ('A','A0','C','C0'))>0}
def metrics(d,S,common=False):
 def val(k,v):return float(rounded(Decimal(d[k][v]))) if common and v.startswith('G') else float(d[k][v])
 def mean(a,g,c):
  return math.fsum(val(k,a)*val(k,g)/val(k,c) for k in S)/math.fsum(val(k,a) for k in S)
 b=mean('A0','G0','C0')
 return [100*(x/b-1) for x in (mean('A','G','C'),mean('A0','G','C'),mean('A0','G','C0'))]
sc=[];deletions=[];precision=[];control=[]
for t in (2024,2025):
 d=sample(t)
 for k in ids:
  for v in 'ACG':
   for suffix,j in [('',t),('0',t-1)]:
    assert abs(float(d[k][v+suffix])-float(data[k,j][v]))<1e-6
 for label,S in [('balanced',ids),('constant',same)]:
  for removed in ([],['P155007'],['P119343']):
   if not set(removed)<=set(S):continue
   retained=sorted(set(S)-set(removed))
   sc.append([t,label,','.join(removed) or 'none',len(retained),*metrics(d,retained)])
  for k in S:
   retained=[i for i in S if i!=k]
   deletions.append([t,label,'project',k,len(retained),*metrics(d,retained)])
  if label=='balanced':
   for country in sorted(set(data[k,t]['country'] for k in S)):
    retained=[i for i in S if data[i,t]['country']!=country]
    deletions.append([t,label,'country',country,len(retained),*metrics(d,retained)])
 sc.append([t,'broad','none',len(d),*metrics(d,sorted(d))])
 if t==2025:
  assert len(d)==61
  sc.append([t,'common_precision','none',len(ids),*metrics(d,ids,True)])
  for k in ids:
   g0,g1=G(k,2024),G(k,2025)
   precision.append([k,g0,g1,g1-g0,rounded(g0),rounded(g0)==g1])
  assert all(row[-1] for row in precision)
  denom=math.fsum(float(d[k]['A0'])*float(d[k]['G0'])/float(d[k]['C0']) for k in ids)
  contrib=[[k,100*float(d[k]['A0'])*float(d[k]['G'])*(1/float(d[k]['C'])-1/float(d[k]['C0']))/denom] for k in ids]
  _,W,F=metrics(d,ids)
  assert abs(sum(r[1] for r in contrib)-(W-F))<1e-9
  write('denominator.csv','id contribution_to_W_minus_F_pp',contrib)
for y in range(2020,2024):
 q={r['id']:r for r in hist if r['year']==str(y)}
 assert len(q)==sum(r['year']==str(y) for r in hist)
 control.append(['IBRD_historical',y,len(q),sum(Decimal(r['G'])==Decimal(r['G0']) for r in q.values()),*metrics(q,sorted(q))])
for y in range(2020,2026):
 q=sample(y,eib)
 control.append(['EIB_total_cost',y,len(q),sum(Decimal(r['G'])==Decimal(r['G0']) for r in q.values()),*metrics(q,sorted(q))])
write('cohorts.csv','end group omitted n M_pct W_pct F_pct',sc)
write('deletions.csv','end group type omitted n M_pct W_pct F_pct',deletions)
write('precision.csv','id G_FY24 G_FY25 difference G_FY24_whole identical_at_whole_tonne',precision)
write('periods.csv','sample end n unchanged_G M_pct W_pct F_pct',control)
write('cebu.csv','id date status closing_date_snapshot',[[r[k] for k in ('project_id','end_of_period','loan_status','closing_date_in_snapshot')] for r in loans if r['project_id']=='P119343'])

# Verify comparisons and distinguish mechanical equality from empirical attenuation.
assert len(precision)==29 and sum(r[3]==0 for r in precision)==24
assert sum(r[3] for r in precision)==Decimal('-0.80')
assert sum(abs(r[3]) for r in precision)==Decimal('1.58')
assert [r[2]-r[3] for r in control[:4]]==[0,0,0,9]
assert all(abs(r[-1])<abs(r[-3]) and r[2]>r[3] for r in control[4:])
assert all(abs(s[6])<abs(s[4]) for s in sc if s[1]=='balanced' and s[2]=='none')
x=[s for s in deletions if s[0]==2025 and s[1]=='balanced' and s[2]=='project']
assert len(x)==29 and min(s[5] for s in x)>0 and max(abs(s[7]) for s in x)<.00001
assert [s[3] for s in x if s[6]<0]==['P155007']
assert abs(dict(contrib)['P155007']-5.14311043)<1e-6
assert len([r for r in loans if r['project_id']=='P119343'])==3
for y in (2024,2025):
 for kind,key in [('project','P155007'),('country','India'),('project','P119343')]:
  s,=[i for i in deletions if i[:4]==[y,'balanced',kind,key]]
  print(y,key,s[4],*[round(x,6) for x in s[5:]])
print('Verified sensitivity tables and source precision')
