"""Run from the extracted v4.0 archive root after python run.py. First loop: S9 signed portfolio errors in percentage points. Second loop: S7 M and K growth in percent after removing one sector."""
import pandas as pd
d = pd.read_csv('panel/panel177.csv').merge(
    pd.read_csv('panel/carbon_pairs.csv')[['id','year','G0','G']])
def m(a,c,g): return (a*g/c).sum()/a.sum()
for y,b in d[d.year>2021].groupby('year'):
    a = b.A0 + b.s0*b.dD + b.revFX
    z = m(b.A0,b.C0,b.G0)
    print(y,*[100*(m(x,b.Chat,b.G)-m(b.A,b.C,b.G))/z for x in (a,b.Ahat)])
p = pd.read_csv('scope/composition.csv')
for s in sorted(p.sector.unique()):
    b = p[p.sector != s]
    M = m(b.A,b.C,b.G)/m(b.A0,b.C0,b.G0)
    K = (b.G.sum()/b.C.sum())/(b.G0.sum()/b.C0.sum())
    print(s,100*(M-1),100*(K-1))
