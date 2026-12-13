from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd, numpy as np,json
R=Path(__file__).resolve().parent
D=R/'checks/data';O=R/'checks/results';F=R/'figures';F.mkdir(exist_ok=True)
def read(n,p=D):return pd.read_csv(p/(n+'.csv'))
def f(x,k=2):
 if abs(x)<.5*10**(-k):x=0
 return f'{x:,.{k}f}'.replace('-','−')
def period(x):return 'FY'+str(int(x)-1)[2:]+'–'+str(int(x))[2:]
def ci(l,h,k=5):return '['+f(l,k)+', '+f(h,k)+']'
navy='#173852';teal='#007568';orange='#B74C1D';grey='#596775'
mpl.rcParams.update({'font.size':10,'text.color':navy,'axes.labelcolor':navy,'xtick.color':grey,'ytick.color':navy,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'font.family':'DejaVu Sans','pdf.fonttype':42})
def save(fig,n):
 for s in ['.png','.pdf']:fig.savefig(F/('Fig'+str(n)+s),dpi=330,bbox_inches='tight',pad_inches=.08)
 plt.close(fig)
def frame(a):
 a.grid(axis='x',color='#DEE6EB',lw=.7);a.set_axisbelow(True);a.axvline(0,c='#8796A0',lw=.95);a.tick_params(length=0,pad=5)
a=read('attribution')
e=a[a.scope=='EIB']
fig,ax=plt.subplots(figsize=(7.2,2.75))
frame(ax);y=np.arange(6)
for j,r in enumerate(e.itertuples()):
 ax.plot([r.actual,r.initial_weights],[j,j],c='#AFBFC7',lw=2,zorder=2)
 ax.text(r.actual+(-1.5 if r.actual<0 else 1.5),j,f(r.actual),ha='right' if r.actual<0 else 'left',va='center',fontsize=9,color=navy)
ax.scatter(e.actual,y,color=navy,label='Annual weights',s=34,zorder=3)
ax.scatter(e.initial_weights,y,marker='D',color=orange,label='Initial weights',s=29,zorder=4)
ax.set_yticks(y,[str(int(t)-1)+'–'+str(t)[2:]+'   (n = '+str(n)+')' for t,n in zip(e.year,e.n)]);ax.invert_yaxis();ax.set_xlim(-81,43);ax.set_xlabel('Change in expected savings per million euros (%)');ax.legend(loc='lower center',bbox_to_anchor=(.5,1.0),ncol=2,frameon=False)
save(fig,1)
w=read('weights',O);pair=w[w['sample']=='29'];p=read('overview').query("group=='29'")
if len(p)==0:p=read('overview').query("n==29")
fx=read('checks',O).query("check=='constant FX'")
fig,axs=plt.subplots(1,2,figsize=(7.1,2.65),sharey=True)
for j,ax in enumerate(axs):
 frame(ax);r=pair.iloc[j];v=[r.M_pct,r.K_pct,p.iloc[j].proportional,fx.iloc[j].M,fx.iloc[j].K]
 for k,(val,cl) in enumerate(zip(v,[navy,teal,orange,navy,teal])):
  ax.barh(k,val,height=.52,color=cl if k<3 else 'white',edgecolor=cl,lw=1.25)
  ax.text(val+(.50 if val>=0 else -.50),k,f(val),ha='left' if val>=0 else 'right',va='center',fontsize=9,color=cl)
 ax.set_yticks(range(5),['Allocation (M)','Commitment (K)','Proportional (P)','M at initial rates','K at initial rates']);ax.set_xlim(-11,21);ax.set_xticks([-10,0,10,20]);ax.set_title(period(r.end),color=navy,fontsize=10.5)
 ax.axhline(2.5,color='#C1CBD0',lw=.8)
axs[0].invert_yaxis();fig.supxlabel('Annual change (%)',y=-.075,fontsize=10)
save(fig,2)
hist=read('yearly').query("sample=='active'");b=read('indirect_check').query("method=='month_avg' and elig=='C_lag'")
errors=list(hist.gap)+list(b.gap_pp)
fig,ax=plt.subplots(figsize=(7.1,2.7));frame(ax)
for k,x in enumerate(errors):
 c=teal if k<4 else navy
 ax.plot([0,x],[k,k],lw=2,c=c)
 ax.scatter(x,k,s=30,color=c,marker='o' if k<4 else 's',zorder=4)
 ax.text(x+(.55 if x>0 else -.55),k,f(x,3),color=c,fontsize=9,ha='left' if x>0 else 'right',va='center')
ax.axhline(3.5,color='#C1CBD0',lw=.8);ax.set_yticks(range(6),[period(i) for i in range(2020,2026)]);ax.invert_yaxis();ax.set_xlim(-22,22);ax.set_xticks([-20,-10,0,10,20]);ax.set_xlabel('Reconstructed minus observed change (percentage points)')
ax.legend([mpl.lines.Line2D([],[],marker=m,color=c,linestyle='None') for m,c in [('o',teal),('s',navy)]],['Earlier periods','Development sample'],loc='lower center',bbox_to_anchor=(.5,1.01),ncol=2,frameon=False)
save(fig,3)
T={}
T['1']=[['Sample','Years','Projects','Pairs'],['EIB financial matches','2019–25','208','317'],['EIB carbon matches','2019–25','139','214'],['IBRD financial matches','FY18–25','142','727'],['IBRD carbon matches','FY18–25','70','234'],['IBRD balanced cohort','FY23–25','29','58'],['IBRD historical test','FY19–23','18','49'],['IBRD financing test','FY19–23','40','100']]
T['2']=[['Projects','Period','Current M','Fixed w','Fixed w, C','K']]
for n in ['29','26','21']:
 for r in w[w['sample']==n].itertuples():T['2'].append([n,period(r.end)]+[f(x,3) for x in (r.M_pct,r.W_pct,r.F_pct,r.K_pct)])
sh=read('shapley').query("sample=='all' and mode=='stock' and score=='M'")
T['3']=[['Contribution','FY23–24','FY24–25']]
for x,s in [('used','Amounts drawn'),('new','Additional principal'),('cancel','Cancellations'),('fx','Exchange rates'),('G','Carbon estimates'),('bridge','Reconciliation difference'),('observed','Observed change (%)')]:T['3'].append([s]+[f(z,3) for z in sh[x]])
T['4']=[['Movement','Slope','Clustered 95% CI','Jackknife 95% CI']]
r=read('reestimated',O);j=read('jackknife')
for term,label in [('W_month_avg','Monthly, within'),('B_month_avg','Monthly, between'),('W_netD','Draws, within'),('B_netD','Draws, between'),('W_reval','FX, within'),('B_reval','FX, between')]:
 t=r[r.term.eq(term)].iloc[0];u=j[(j.term==term)&(j.model==t['sample'])].iloc[0];T['4'].append([label,f(t.coef,5),ci(t.lo,t.hi),ci(u.jack_lo,u.jack_hi)])
T['5']=[['Sample','Pairs','Raw A','Adjusted A','Adjusted C']]
for i,l in enumerate(['FY23–24','FY24–25','FY19–23','New countries']):
 z=read('H2',O).iloc[i];T['5'].append([l,str(z.n),f(z.raw,3),f(z.monthly,3),f(b.MAE_C.iloc[i],3) if i<2 else f(read('summary').query("sample=='active'").MAE_C.iloc[0] if i==2 else abs(read('main').query('new_country').gap_C).mean(),3)])
T['S10']=[['Period','M (%)','P (%)','q at start','q at end','q threshold']]
for z in p.itertuples():T['S10'].append([period(z.end),f(z.original),f(z.proportional),f(z.q0,3),f(z.q1,3),f(z.critical_q1,3)])
T['S11']=[['Period','Pairs','Observed','Rebuilt','Fixed G','Error']]
for z in hist.itertuples():T['S11'].append([period(z.year),str(z.n)]+[f(x,3) for x in [z.actual,z.M_mid,z.frozen_actual,z.gap]])
T['S12']=[['Project','FY','Eligible','Commitment','Allocation','Single rate']]
for k,v in [('P132317',read('PH_summary').tail(2)),('P168862',read('Sava'))]:
 for z in v.itertuples():
  ph=k=='P132317'
  T['S12'].append([k,str(z.year),(['100%','84%'][z.year-2024] if ph else f(z.published*100,0)+'%'),f(z.C,3),f(z.A,3),f(z.C*z.disbursed_amount/z.V if ph else z.single,3)])
T['S13']=[['Projects','Observed (%)','Single rate (%)','Difference (pp)']]
q=read('carbon').query("sample=='common'")
m=100*(q.M.iloc[1]/q.M.iloc[0]-1);u=100*(q.U.iloc[1]/q.U.iloc[0]-1)
T['S13'].append(['7']+[f(x,4) for x in (m,u,m-u)])
for z in read('extended').query("year==2025 and measure=='current'").itertuples():T['S13'].append([str(z.n)]+[f(x,4) for x in (z.reported_growth,z.uniform_growth,z.reported_growth-z.uniform_growth)])
(R/'tables.json').write_text(json.dumps(T,indent=1,ensure_ascii=False))
