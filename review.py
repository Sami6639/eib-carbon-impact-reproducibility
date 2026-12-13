"""Supplementary Tables S14-S15 and population checks. Run offline."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parent
O=R/'review_results'
O.mkdir(exist_ok=True)
def write(t,name):
 print(t.round(6).to_string(index=False))
 t.to_csv(O/(name+'.csv'),index=False)
def read(n):return pd.read_csv(R/'checks/data'/(n+'.csv'))
with ZipFile(next((R/'archive').glob('Green*.zip'))) as z:
 def load(n):return pd.read_csv(z.open(n+'.csv'))
 d=load('upstream/data/eib_input').query("stream=='CAB'").merge(load('upstream/data/eib_features'),on=['year','id'],validate='1:1')
 p=load('data/EIB_pairs').dropna(subset=['G','G0'])
 b=load('data/IBRD_pairs').query('year==2025').dropna(subset=['G','G0']).copy()
assert len(d)==923 and len(p)==214 and len(b)==61
d['eligible']/=np.where(d.year<=2020,1,100)
rows=[]
for t in pd.read_csv(R/'cab_summary.csv').itertuples():
 g=d[d.year==t.year]
 if t.year==2020:g=g[g.type=='Investment loan']
 obs=g.dropna(subset=['G'])
 assert (obs.eligible>0).all()
 n=(obs.A*obs.G/(obs.C*obs.eligible)).sum()
 allv=n/g.A.sum()
 covered=n/obs.A.sum()
 rows.append([t.year,len(g),len(obs),obs.A.sum()/g.A.sum(),-t.signed,allv,covered])
a=pd.DataFrame(rows,columns=['year','n','numeric','share','workbook','all_funds','covered'])
write(a,'coverage')
write(a.set_index('year')[['workbook','all_funds','covered']].pct_change().mul(100).reset_index(),'growth')
assert np.allclose(a.workbook[:4],a.all_funds[:4],atol=1e-4) and np.allclose(a.workbook[4:],a.covered[4:],atol=[.0001,.5])
rows=[]
for y,g in p.groupby('year'):
 c0=g.C0*g.eligible0
 c=g.C*g.eligible
 base=np.average(g.G0/c0,weights=g.A0)
 rows.append([y,len(g)]+[100*(np.average(g.G/k,weights=w)/base-1) for w,k in [(g.A,c),(g.A0,c),(g.A0,c0)]])
e=pd.DataFrame(rows,columns=['year','pairs','M','W','F'])
assert (abs(e.F)<abs(e.M)).all()
write(e,'eligible_cost')
l=read('ledger')
b['included']=b.id.isin(l.id)
assert b.included.sum()==29 and not b.id.duplicated().any()
for year,suf in [(2024,'0'),(2025,'')]:
 for col in 'ACG':
  np.testing.assert_allclose(b[b.included].set_index('id')[col+suf].sort_index(),l.query('year==@year').set_index('id')[col].sort_index(),rtol=1e-8)
rows=[]
for label,g in [('all',b),('balanced',b[b.included]),('other',b[~b.included])]:
 m0=np.average(g.G0/g.C0,weights=g.A0)
 m=np.average(g.G/g.C,weights=g.A)
 rows.append([label,len(g),g.A0.sum()/b.A0.sum(),g.A.sum()/b.A.sum(),m0,m,100*(m/m0-1),sum(g.G==g.G0),sum(abs(g.G-g.G0))])
s=pd.DataFrame(rows,columns=['group','n','w0','w','M0','M','pct','same','absolute_tonnes'])
write(s,'membership')
for k,j in [('w0','M0'),('w','M')]:assert np.isclose((s[k][1:]*s[j][1:]).sum(),s[j][0])
# Exact midpoint split of the broad change by subgroup and by share.
_,u,v=list(s.itertuples())
w=(u.w+u.w0)/2
pp=np.array([w*(u.M-u.M0),(1-w)*(v.M-v.M0),(u.w-u.w0)*(u.M+u.M0-v.M-v.M0)/2])*100/s.M0[0]
assert np.isclose(pp.sum(),s.pct[0])
write(pd.DataFrame([pp],columns=['balanced','other','mix']),'membership_pp')
r=read('model_data')
t=read('main')
dd=r.pivot(index='id',columns='year',values=['deltaA','month_avg'])
x,y=[dd[k][2025]-dd[k][2024] for k in ('month_avg','deltaA')]
beta=np.polyfit(x,y,1)[0]
print('Within slope',beta)
assert abs(beta-1.0003)<.0001
rng=np.random.default_rng(31122026)
rows=[]
for lab,g,y,raw,ann,mid in [('development',r,'deltaA','deltaD','bridge','month_avg'),('earlier',t,'A','A_raw','A_annual','A_mid')]:
 for key in [raw,ann]:
  a=(g[y]-g[key]).abs()
  m=(g[y]-g[mid]).abs()
  h=a-m
  z=h.groupby(g.id).agg(['sum','size'])
  draws=rng.integers(0,len(z),(19999,len(z)))
  boot=z['sum'].values[draws].sum(axis=1)/z['size'].values[draws].sum(axis=1)
  loo=(h.sum()-z['sum'])/(len(h)-z['size'])
  rows.append([lab,key,len(g),len(z),a.mean(),m.mean(),h.mean(),*(np.quantile(boot,[.025,.975])),loo.min(),loo.max(),(h>1e-8).sum(),(abs(h)<=1e-8).sum(),(h< -1e-8).sum()])
write(pd.DataFrame(rows,columns='sample rule n ids benchmark midpoint gain low high loo_min loo_max better tied worse'.split()),'paired')
def change(g):
 return 100*(np.average(g.G/g.C,weights=g.A)/np.average(g.G0/g.C0,weights=g.A0)-1)
j=b[['id','page0','row0','page','row','included','G0','G']].copy()
j['loo_pct']=[change(b[b.id!=i]) for i in b.id]
assert j.loo_pct.max()<0 and j.loc[j.loo_pct.idxmax(),'id']=='P160408'
j.to_csv(O/'broad_deletions.csv',index=False)
print('Omitting P160408',j.loo_pct.max())
v=read('indirect_check').query("elig=='C_lag'").pivot(index='year',columns='method',values='gap_pp')[['bridge','month_avg']]
v.columns=['annual','monthly']
u=read('yearly').query("sample=='active'").set_index('year')
w=u[['M_annual','M_mid']].sub(u.actual,axis=0)
w.columns=v.columns
write(pd.concat([w,v]).reset_index(),'portfolio_errors_pp')
for g in [w,v]: print(g.abs().mean())
