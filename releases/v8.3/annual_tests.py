"""Matched IBRD annual comparisons. Run after validation/validate.py."""
from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
out=root/'sensitivity'
def read(f):return pd.read_csv(root/(f+'.csv'))
def save(rows,name):pd.DataFrame(rows).to_csv(out/(name+'.csv'),index=False,float_format='%.12g')
d=read('validation/results/carbon212')
reference=read('validation/results/portfolios').set_index('year')
assert len(d)==212 and d.id.nunique()==62 and not d.duplicated(['id','year']).any()
assert d[['A','C','G','A0','C0','G0']].min().min()>0
def growth(x,g0=False,a=None,c=None):
    a=x.A if a is None else a
    c=x.C if c is None else c
    g=x.G0 if g0 else x.G
    m=np.average(g/c,weights=a)/np.average(x.G0/x.C0,weights=x.A0)
    k=(g.sum()/c.sum())/(x.G0.sum()/x.C0.sum())
    return 100*(m-1),100*(k-1)
annual=[];omissions=[];targets=[]
for y,x in d.groupby('year'):
    m,k=growth(x)
    assert np.allclose([m,k],reference.loc[y,['M','K']].astype(float),atol=1e-7,rtol=0)
    fm,fk=growth(x,True)
    count=0
    for pid in x.id:
        u,v=growth(x[x.id!=pid])
        count+=int(u*v<0)
        omissions.append([y,pid,u,v,int(u*v<0)])
    for t in (0,5,10):
        targets.append([y,t,int(m>=t),int(k>=t),int((m>=t)!=(k>=t))])
    annual.append(dict(FY=y,n=len(x),M=m,K=k,M_G0=fm,K_G0=fk,opposite_after_omission=count,
        lower_exclusive=min(m,k),upper_inclusive=max(m,k),max_A_share_pct=100*(x.A/x.A.sum()).max(),max_C_share_pct=100*(x.C/x.C.sum()).max()))
save(annual,'tableS31')
save(pd.DataFrame(omissions,columns=['FY','excluded','M','K','opposite']),'omissions212')
save(pd.DataFrame(targets,columns=['FY','target','M_met','K_met','disagree']),'targets')
h=read('panel/all285')
loans=read('panel/monthly_flows')
j=loans[loans.date.str.endswith('06-30')].copy()
assert (j.EUR>=0).all() and (j.USD>=0).all()
j['euro_v']=j.EUR*j.r
j['euro_a']=j.used*(j.euro_v/j.V).fillna(0)
q=j.groupby(['id','fy']).agg(ev=('euro_v','sum'),ea=('euro_a','sum'),v=('V','sum'),a=('used','sum'),usd=('USD','sum')).reset_index().rename(columns={'fy':'year'})
b=d[d.year>=2019].merge(h[['id','year','r0','r']],on=['id','year'],validate='1:1').merge(q,on=['id','year'],validate='1:1')
assert len(b)==177 and b[['r0','r']].min().min()>0
fx=[]
for y,x in b.groupby('year'):
    assert x.r0.nunique()==x.r.nunique()==1
    pure=(x.ev>0)&(x.usd==0)
    mixed=(x.ev>0)&(x.usd>0)
    assert mixed.sum()==1
    row=dict(FY=y,n=len(x),pure=int(pure.sum()),mixed=x[mixed].id.iloc[0],opening=x.r0.iloc[0],closing=x.r.iloc[0])
    for tag,sa,sc in [('proxy',x.ea/x.a,x.ev/x.v),('zero',0,0),('all',1,1),('Aonly',1,0),('Conly',0,1)]:
        da=np.where(mixed,sa,pure.astype(float))
        dc=np.where(mixed,sc,pure.astype(float))
        assert np.all((da>=0)&(da<=1.000001)&(dc>=0)&(dc<=1.000001))
        a=x.A*(1+da*(x.r0/x.r-1))
        c=x.C*(1+dc*(x.r0/x.r-1))
        row['M_'+tag],row['K_'+tag]=growth(x,a=a,c=c)
    fx.append(row)
save(fx,'tableS32')
print('Verified 10 annual comparisons, 212 omissions and 7 exchange-rate scenarios with four mixed-currency checks each.')
