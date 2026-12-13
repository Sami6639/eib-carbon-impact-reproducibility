"""Full offline run from the frozen extracts. Run with Python 3.12."""
from pathlib import Path
import zipfile,sys,subprocess,tempfile,os
root=Path(__file__).resolve().parent
def run(folder,name):
 print('Running',name,'in',folder.name,flush=True)
 subprocess.run([sys.executable,name+'.py'],cwd=folder,check=True,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MPLBACKEND='Agg'))
with tempfile.TemporaryDirectory() as temp:
 for st,pattern,commands in [('matched','Green*','run_all'),('shares','*v3_0*','test verify')]+[('stage'+str(i),'*Asama'+str(i)+'_Rep*','run') for i in range(3,8)]:
  z=next((root/'archive').glob(pattern+'.zip'));p=Path(temp)/st
  with zipfile.ZipFile(z) as f:f.extractall(p)
  for com in commands.split():run(p,com)
  if st=='matched':paired=p
  elif st=='shares':prior=p
  else:pass
 import pandas as pd, numpy as np
 for directory,files in [(paired,['attribution']),(prior,['overview','ledger','deletions']),(Path(temp)/'stage3',['metrics','scenarios']),(Path(temp)/'stage4',['audit','model_data','shapley','indirect_check','mundlak','jackknife','counterfactuals']),(Path(temp)/'stage5',['main','summary','yearly']),(Path(temp)/'stage6',['records','scores']),(Path(temp)/'stage7',['test','PH_summary','Sava','carbon','extended'])]:
  for name in files:
   a=pd.read_csv(directory/'results'/(name+'.csv'));b=pd.read_csv(root/'checks/data'/(name+'.csv'))
   pd.testing.assert_frame_equal(a,b,check_dtype=False,atol=2e-7,rtol=1e-7)
   print('verified', name,len(a))
run(root/'checks','verify')
run(root,'exhibits')
run(root,'review')
run(root,'sensitivity')
print('v3.2 checks passed')
