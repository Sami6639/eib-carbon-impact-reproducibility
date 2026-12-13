"""Stage 8. Run from any directory with numpy, scipy and pandas installed."""
import numpy as np,pandas as pd
from pathlib import Path
from cre import fit
from itertools import combinations
base=Path(__file__).resolve().parent
out=base/'results'
out.mkdir(exist_ok=True)
def read(name):return pd.read_csv(base/'data'/(name+'.csv'))
def save(d,name):pd.DataFrame(d).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
def eq(a,b):np.testing.assert_allclose(a,b,atol=2e-7,rtol=1e-8)
d=read('ledger')
assert len(d)==87 and d.id.nunique()==29 and not d.duplicated(['id','year']).any()
z=d.groupby('id').G.agg(lambda a:a.max()-a.min())
assert (z==0).sum()==21 and (z<=1).sum()==26
a=read('attribution')
e=a[a.scope.eq('EIB')]
assert len(e)==6 and (e.initial_weights.abs()<e.actual.abs()).all()
eq(a.actual,a.weights_pp+a.denom_pp+a.carbon_pp)
def make(x,y):
 A=x.A.to_numpy();C=x.C.to_numpy();G=x.G.to_numpy()
 assert (C>0).all() and A.sum()>0
 I=G/C;u=A/C
 avg=lambda t:np.average(t,weights=C)
 M=np.average(I,weights=A);K=avg(I)
 cov=avg((I-K)*(u-avg(u)))
 eq(M-K,cov/avg(u))
 return dict(A=A.sum(),C=C.sum(),G=G.sum(),M=M,K=K,mean_u=avg(u),cov=cov,tilt=M-K,
 W=np.average(y.G/y.C,weights=A),F=np.average(y.G/C,weights=A))
new=[];loo=[]
def compare(x,y,tag,yr,expand=False):
 x=x.sort_values('id').reset_index(drop=True);y=y.sort_values('id').reset_index(drop=True)
 assert (x.id==y.id).all() and x.id.is_unique
 for n in (range(3) if expand else range(1)):
  for om in combinations(x.id,n):
   keep=~x.id.isin(om);u=x[keep];v=y[keep]
   b=make(u,v);t=make(v,u)
   g=lambda c:100*(t[c]/b[c]-1)
   eq(g('M'),100*(t['K']-b['K']+t['tilt']-b['tilt'])/b['M'])
   line=dict(sample=tag,end=yr,n=len(u),M_pct=g('M'),K_pct=g('K'),opposite=g('M')*g('K')<0)
   if n:loo.append(dict(**line,k=n,omit=' '.join(om)));continue
   new.append(dict(**line,W_pct=100*(b['W']/b['M']-1),F_pct=100*(b['F']/b['M']-1),K_pp=100*(t['K']-b['K'])/b['M'],tilt_pp=100*(t['tilt']-b['tilt'])/b['M'],**{k+i:q[k] for i,q in [('0',b),('1',t)] for k in b if k not in ['W','F']}))
for n in [29,26,21]:
 m=d[d.id.isin(z.index if n==29 else z[z<=(1 if n==26 else 0)].index)]
 for yr in [2024,2025]:
  compare(m[m.year==yr-1],m[m.year==yr],str(n),yr,True)
  if n!=26:
   r=a[(a.scope=='IBRD_'+str(n))&(a.year==yr)].iloc[0]
   eq([new[-1][k] for k in ['M_pct','W_pct','F_pct']],[r.actual,r.initial_weights,r.initial_finance])
  if yr==2025:
   def P(j):
    v=m[m.year==j]
    return np.average(v.G*v.b*v.e/v.C,weights=v.A)
   new[-1]['P_pct']=100*(P(2025)/P(2024)-1)
h=read('main');assert len(h)==49
for yr,m in h.groupby('year'):
 compare(m[['id','A0','C0','G0']].rename(columns=lambda s:s.rstrip('0')),m,'historical',yr,True)
 eq(new[-1]['M_pct'],read('yearly').query("sample=='active' and year==@yr").actual.iloc[0])
save(new,'weights');save(loo,'leave_out')
f=pd.DataFrame(loo).groupby(['sample','end','k']).opposite.agg(['sum','size']).reset_index()
save(f,'influence')
print(pd.DataFrame(new)[['sample','end','M_pct','W_pct','F_pct','K_pct','K_pp','tilt_pp','P_pct']].round(5).to_string(index=False))
print(f.to_string(index=False))
j=read('deletions').query("group=='29' and end==2025")
assert j.groupby('k').opposite.sum().loc[[1,2]].tolist()==[28,377]
sh=read('shapley').query("sample=='all' and mode=='stock' and score=='M'")
eq(sh[['bridge','used','new','cancel','fx','bank','elig','G']].sum(axis=1),sh.observed)
z=read('model_data');z['bank']='IBRD'
assert len(z)==58
rr=[]
for key,ctrl in [('month_avg',[]),('netD',['reval'])]:
 name='full_'+key+('_fx' if ctrl else '')
 for r in fit(z,ctrl,name,outcome='deltaA',carbon=key):
  if r['term'].startswith(('W_', 'B_')) and r['term']!='W_minus_B':
   v=read('mundlak');q=v[(v['sample']==name)&(v.term==r['term'])].iloc[0]
   eq([r[t] for t in ['coef','lo','hi']],q[['coef','lo','hi']].astype(float))
   rr.append(r)
save(rr,'reestimated')
b=read('records');assert len(b)==100
for l in ['A','C']:
 err=(b['label_'+l]-b[l]).abs()
 eq(err.mean(),read('scores').query("sample=='main' and mode=='label'").iloc[0]['MAE_'+l])
 assert (err<=.1+1e-9).sum()==(97 if l=='A' else 98)
w=read('test');assert len(w)==20 and w.ok.sum()==18 and set(w[~w.ok].id)=={'P168862'}
eq(w.A-w.single,w.res)
v=read('audit').sort_values(['year','id'])
vals=[]
for yr in [2024,2025]:
 u=v[v.year==yr-1].copy().reset_index(drop=True)
 t=v[v.year==yr].copy().reset_index(drop=True)
 assert (u.id==t.id).all()
 def evaluate(m):
  return np.average(m.G/m.C,weights=m.A),m.G.sum()/m.C.sum()
 def pair(x,y,kind):
  a,b=evaluate(x);c,e=evaluate(y)
  vals.append(dict(year=yr,check=kind,M=100*(c/a-1),K=100*(e/b-1),opposite=(c-a)*(e-b)<0))
 for c in t.country.unique():
  ix=t.country!=c
  pair(u[ix],t[ix],'drop '+c)
 def bounds(m):
  a=m.A;c=m.C;da=m.Atol;dc=m.Ctol;g=m.G
  return np.array([((a-da).clip(lower=0)*g/(c+dc)).sum()/(a+da).sum(),g.sum()/(c+dc).sum()]),np.array([((a+da)*g/(c-dc)).sum()/(a-da).clip(lower=0).sum(),g.sum()/(c-dc).sum()])
 for name,pct in [('lower',100*(bounds(t)[0]/bounds(u)[1]-1)),('upper',100*(bounds(t)[1]/bounds(u)[0]-1))]:
  vals.append(dict(year=yr,check=name,M=pct[0],K=pct[1],opposite=pct[0]*pct[1]<0))
 for m in [u,t]:
  m.A=u.estar*(m.drawn_d+u.fx*m.drawn_r)
  m.C=u.estar*(m.net_d+u.fx*m.net_r)
 pair(u,t,'constant FX')
 eq(vals[-1]['M'],read('counterfactuals').query("sample=='all' and year==@yr and mode=='stock' and score=='M' and scenario=='hold_fx'").change.iloc[0])
save(vals,'checks')
print(pd.DataFrame(vals).query("not opposite or not check.str.startswith('drop')").to_string(index=False))
z=z.merge(read('v2_pairs')[['id','year','energy0','transport0']],on=['id','year'],validate='1:1')
z['sector']=z.groupby('id').energy0.transform('first')
z['lnAc']=np.log(z.Ac);z['lnCc0']=np.log(z.Cc0)
for name,rset in [('full_fixedFX',z),('no_cebu_fixedFX',z[z.id!='P119343'])]:
 for r in fit(rset,['lnCc0','util0','lnage0','sector','transport0'],name,outcome='lnAc',carbon='carbon_c0'):
  if r['term'] not in ('B_carbon_c0','W_carbon_c0'):continue
  q=read('mundlak');r0=q[(q['sample']==name)&(q.term==r['term'])].iloc[0]
  eq([r[t] for t in ['coef','lo','hi']],r0[['coef','lo','hi']].astype(float))
  rr.append(r)
save(rr,'reestimated')
a['H1']=a.initial_finance.abs()<a.actual.abs()
save(a[['scope','year','n','actual','initial_finance','H1']],'H1')
assert a.groupby('scope').H1.sum().loc[['EIB','IBRD_29','IBRD','IBRD_checked']].tolist()==[6,2,5,6]
panel=[]
for yr,data in z.groupby('year'):
 panel.append(dict(end=yr,n=len(data),monthly=abs(data.month_avg-data.deltaA).mean(),raw=abs(data.deltaD-data.deltaA).mean()))
for tag,g in [('FY19-23',h),('new countries',h[h.new_country])]:
 panel.append(dict(end=tag,n=len(g),monthly=abs(g.A_mid-g.A).mean(),raw=abs(g.A_raw-g.A).mean()))
panel=pd.DataFrame(panel);panel['H2']=panel.monthly<panel.raw
assert panel.H2.tolist()==[True,True,True,False]
save(panel,'H2')
print(panel)
for row in read("overview").query("end==2025").itertuples():
 if row.n in (21,26,29):eq(next(x for x in new if x["sample"]==str(row.n) and x["end"]==2025)["P_pct"],row.proportional)
print('All checks passed.')
