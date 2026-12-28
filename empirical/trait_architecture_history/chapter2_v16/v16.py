"""Padfield secondary analysis. Run with numpy, pandas and scipy."""
from pathlib import Path
import hashlib,io,itertools,json,urllib.request
import numpy as np
import pandas as pd
from scipy.stats import entropy
def read(name,digest):
    path=Path(name+'.csv')
    url='https://raw.githubusercontent.com/padpadpadpad/Padfield_2020_ISME_preadaptation_diversity_effect/d66645c02e0b1b12ae9e8b7543a0070fe47a9d2f/data/'
    b=path.read_bytes() if path.exists() else urllib.request.urlopen(url+path.name,timeout=60).read()
    assert hashlib.sha256(b).hexdigest()==digest
    return pd.read_csv(io.BytesIO(b),dtype={'sample':str,'sample_name':str})
d=read('resource_use_data','646b6a0cdc3669d1a2794f0fb4c7e7bf20ff0740d0b830d7e524b484b4cf50e5')
G=read('genetic_changes','f68d24a3f6620a4f42cda45e48d41fee3c1933e42faf1714da007625476296d0').pivot(index='sample_name',columns='pos',values='af')
d=d[(d.od_wave==590)&~d['sample'].isin(['33','45'])]
m=d[d.tp=='T4'].groupby('substrate').od_cor.mean()
assert (m>.05).sum()==18
def test(tp,full):
    z=d[(d.tp==tp)&d.substrate.isin(m.index.drop('water') if full else m[m>.05].index)]
    rows=[]; diffs=[]; draws=[]
    for (reg,p),v in z.groupby(['evolved','population']):
        X=v.pivot(index='sample',columns='substrate',values='od_cor')
        ids=X.index.intersection(G.index)
        if len(ids)!=4:continue
        x=X.loc[ids].to_numpy()
        assert np.isfinite(x).all()
        _,i,c=np.unique(G.loc[ids].to_numpy(),axis=0,return_inverse=True,return_counts=True)
        f=c[i.flatten()]
        h=entropy(x.clip(min=0),axis=1)
        Y=np.c_[h,np.exp(h),x.mean(1)]
        rows.append([reg,p,1-max(c)/4,*Y.mean(0),Y[:,2].min(),Y[:,2].max()])
        if len(set(f))>1:
            assert sorted(f)==[1,1,2,2]
            diffs.append([p,*(Y[f==1].mean(0)-Y[f==2].mean(0))])
            draws.append([2*(Y[list(ix)].mean(0)-Y.mean(0)) for ix in itertools.combinations(range(4),2)])
    assert len(rows)==8 and len(diffs)==3
    def summarize(b,null):
        return [b.tolist(),(np.abs(null)>=abs(b)-1e-12).mean(0).tolist(),len(null)]
    within=summarize(np.array([r[1:] for r in diffs]).mean(0),np.mean(list(itertools.product(*draws)),1))
    def slope(rr):
        den=0; parts=[]
        for group in sorted(set(r[0] for r in rr)):
            a=np.array([r[2:] for r in rr if r[0]==group])
            x=a[:,0]-a[:,0].mean()
            den+=x@x
            parts.append([x@np.array(y) for y in itertools.permutations(a[:,1:])])
        null=np.sum(list(itertools.product(*parts)),1)/den
        return summarize(null[0],null)
    return dict(rows=rows,contrasts=diffs,within=within,between=slope(rows),omit={r[1]:slope([q for q in rows if q!=r])[0] for r in rows})
out={t+suffix:test(t,bool(suffix)) for t in ['T4','T5','T6'] for suffix in ['','_all']}
Path('v16.json').write_text(json.dumps(out,allow_nan=False,indent=2)+'\n')
for k,v in out.items():print(k,v['within'],v['between'])
print(out['T4']['contrasts'])
