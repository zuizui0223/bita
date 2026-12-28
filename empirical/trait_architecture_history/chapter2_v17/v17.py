import pandas as pd,numpy as np,io,json,urllib.request
from pathlib import Path
from scipy.stats import spearmanr
urls=["https://raw.githubusercontent.com/joaoascensao/genetic-drift-evolution/7c19b447b67e14e451552d0c8bba1825e299d09a/experiments.csv","https://raw.githubusercontent.com/joaoascensao/genetic-drift-evolution/7c19b447b67e14e451552d0c8bba1825e299d09a/E23/E3_cfus.csv","https://raw.githubusercontent.com/joaoascensao/genetic-drift-evolution/7c19b447b67e14e451552d0c8bba1825e299d09a/E4/E4_cfus.csv","https://raw.githubusercontent.com/joaoascensao/genetic-drift-evolution/7c19b447b67e14e451552d0c8bba1825e299d09a/E5/E5_cfus.csv","https://raw.githubusercontent.com/joaoascensao/genetic-drift-evolution/7c19b447b67e14e451552d0c8bba1825e299d09a/E6/E6_cfus.csv","https://raw.githubusercontent.com/benjaminhgood/LTEE-metagenomic/6eec13381ccdeaa89c7651a8196c7adb6a970d4a/data_files/m2_haplotype_timecourse.txt"]
def read(u):
    p=Path(u.split('/')[-1])
    return io.BytesIO(p.read_bytes() if p.exists() else urllib.request.urlopen(u,timeout=60).read())
m=pd.read_csv(read(urls[0]))
m=m[(m.Line=='Ara-2')&m.Clone.isin(['L','S'])]
d=pd.concat([pd.read_csv(read(u)).assign(Experiment='E'+str(i)) for i,u in enumerate(urls[1:5],3)]).dropna(subset=['Day'])
d=d.rename(columns={'Strain':'Name'}).merge(m,on=['Name','Replicate','Experiment'],validate='many_to_one')
d['level']=d[['CFU1','CFU2']].mean(axis=1)/d.Dilution/1e6
assert len(d)==112 and d.level.notna().all()
t,a,b=np.loadtxt(read(urls[-1]),delimiter=',',max_rows=3)
freq=pd.Series(np.minimum(a,b)/(a+b),index=t/1000)
def stats(x,y):
    dx,dy=np.diff(x),np.diff(y)
    def rho(x,y):return float(spearmanr(x,y).statistic)
    return dict(level=rho(x,y),change=rho(dx,dy),concordant=int(sum(dx*dy>0)),change_without_one_interval=[rho(np.delete(dx,i),np.delete(dy,i)) for i in range(len(dx))])
def analyze(z):
    r=z.groupby(['Time point','Clone','Replicate'])['level'].mean().groupby(level=[0,1]).mean().unstack()
    x=freq.loc[r.index].values
    r['min']=r.min(axis=1)
    r['gap']=abs(r.S-r.L)
    r['ratio']=r.L/r.S
    r['max']=np.maximum(r.S,r.L)
    r['minor']=x
    return dict(rows=r.reset_index().to_dict('records'),metrics={k:stats(x,r[k]) for k in ['L','S','min','gap','ratio','max']})
out={'pooled':analyze(d),'r1':analyze(d[d.Replicate==1]),'r2':analyze(d[d.Replicate==2]),'late':analyze(d[d.Day>0]),'common_batch':analyze(d[d.Experiment=='E6'])}
base=freq.copy()
for window in [3,5]:
    freq=base.rolling(window,center=True,min_periods=2).mean()
    out['moving'+str(window)]=analyze(d)
freq=base
for k,v in out.items():print(k,{i:round(j['change'],3) for i,j in v['metrics'].items()})
Path('v17.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
