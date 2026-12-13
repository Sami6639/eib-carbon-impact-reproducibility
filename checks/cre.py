import numpy as np,pandas as pd
from scipy.optimize import minimize_scalar
from scipy.stats import t as student
def unique_cols(X,names):
 cols=[];labels=[]
 for a,n in zip(X.T,names):
  if np.linalg.norm(a)>1e-8 and np.linalg.matrix_rank(np.stack(cols+[a]),tol=1e-8)>len(cols):
   cols.append(a);labels.append(n)
 return np.stack(cols,axis=1),labels
def fit(z,controls,tag,outcome='lnA',carbon='x0',cre=True,pooled=False,check=False):
 cols=([carbon] if carbon else [])+controls
 d=z.dropna(subset=[outcome]+cols).reset_index(drop=True)
 y=d[outcome].values.astype(float);N=len(y)
 ids,g=np.unique(d.id,return_inverse=True);J=len(ids);n=np.bincount(g)
 base=pd.concat([d[cols],pd.get_dummies(d.year,drop_first=True,dtype=float,prefix='yr')],axis=1)
 B=base.to_numpy(dtype=float)
 def means(M):
  sums=np.zeros((J,M.shape[1]));np.add.at(sums,g,M)
  return (sums/n[:,None])[g]
 Z=means(B)
 if cre:
  X,labels=unique_cols(np.column_stack((np.ones(N),B-Z,Z)),['constant']+['W_'+s for s in base]+['B_'+s for s in base])
 else:X,labels=unique_cols(np.column_stack((np.ones(N),B)),['constant']+list(base))
 F=np.column_stack((y,X))
 M=means(F)
 def trans(r):return F-(1-(1+n[g]*r)**(-.5))[:,None]*M
 def obj(u):
  r=np.expm1(u);a=trans(r)
  err=a[:,0]-a[:,1:]@np.linalg.lstsq(a[:,1:],a[:,0],rcond=None)[0]
  return N*np.log((err@err)/N)+np.log1p(n*r).sum()
 r=0.
 if cre and not pooled:
  opt=minimize_scalar(obj,method='bounded',bounds=(0,14))
  if opt.fun<obj(0)-1e-8:r=np.expm1(opt.x)
 f=trans(r);Y=f[:,0];X=f[:,1:];K=X.shape[1]
 pinv=np.linalg.pinv(X);beta=pinv@Y
 res=Y-X@beta
 scores=np.zeros((J,K));np.add.at(scores,g,res[:,None]*pinv.T)
 vc=scores.T@scores*J/(J-1)*(N-1)/(N-K)
 se=np.sqrt(np.diag(vc));crit=student.ppf(.975,J-1)
 if check:
  from statsmodels.api import OLS
  s=OLS(Y,X).fit(cov_type='cluster',cov_kwds={'groups':g},use_t=True)
  assert np.allclose(s.params,beta,atol=1e-7) and np.allclose(s.bse,se,atol=1e-7)
 if cre and carbon and 'W_'+carbon in labels:
  A=np.column_stack((B,np.eye(J)[g]))
  b=np.linalg.lstsq(A,y,rcond=None)[0]
  if np.linalg.matrix_rank(A)==A.shape[1]:
   assert abs(beta[labels.index('W_'+carbon)]-b[0])<1e-6
  else:
   widx=[i for i in range(len(labels)) if labels[i].startswith('W_')]
   bb=np.linalg.lstsq(np.column_stack((X[:,widx],np.eye(J)[g])),y,rcond=None)[0]
   assert np.allclose(bb[:len(widx)],beta[widx],atol=1e-6)
 out=[]
 def emit(term,be,st,high='',share=np.nan):
  out.append(dict(bank=d.bank.iloc[0],sample=tag,outcome=outcome,method=('CRE' if not pooled else 'hybrid_OLS') if cre else 'year_OLS',n=N,ids=J,repeats=(n>1).sum(),change=(d.groupby('id')[carbon].agg(lambda a:a.max()-a.min())>1e-9).sum() if carbon and not out else np.nan,term=term,coef=be,se=st,lo=be-st*crit,hi=be+st*crit,p=student.sf(abs(be/st),J-1)*2 if st>0 else np.nan,variance_ratio=r,max_id=high,max_share=share))
 for k,lab in enumerate(labels):
  if 'yr_' in lab or lab=='constant':continue
  v=np.bincount(g,weights=pinv[k]**2);v/=v.sum()
  emit(lab,beta[k],se[k],ids[v.argmax()],max(v))
 if cre and carbon and 'W_'+carbon in labels and 'B_'+carbon in labels:
  j=labels.index('W_'+carbon);k=labels.index('B_'+carbon)
  emit('W_minus_B',beta[j]-beta[k],np.sqrt(vc[j,j]+vc[k,k]-2*vc[j,k]))
 return out
