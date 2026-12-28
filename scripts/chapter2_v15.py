"""Exploratory linked panel analysis. Sample frequencies are not census abundance."""
import io, json, hashlib, urllib.request, itertools
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.spatial.distance import pdist
from chapter2_padfield_meta_v11 import SOURCE_REPO,SOURCE_COMMIT,padfield_bytes,calculate
b=urllib.request.urlopen(f'https://raw.githubusercontent.com/{SOURCE_REPO}/{SOURCE_COMMIT}/data/genetic_changes.csv',timeout=40).read()
g=pd.read_csv(io.BytesIO(b),dtype={'sample_name':str})
G=g.pivot(index='sample_name',columns='pos',values='af')
assert G.isin([0,1]).all().all()
d=pd.read_csv(io.BytesIO(padfield_bytes()),dtype={'sample':str})
_,subs=calculate(d,['33','45'])
rng=np.random.default_rng(15)
out={'sha256':hashlib.sha256(b).hexdigest(),'substrates':subs}
for tp in ['T4','T5','T6']:
 z=d[(d.od_wave==590)&(d.tp==tp)&(~d['sample'].isin(['33','45']))&d.substrate.isin(subs)]
 rows=[]; scores=[]; draws=[]; minor=[]
 for (reg,p),v in z.groupby(['evolved','population']):
    X=v.pivot(index='sample',columns='substrate',values='od_cor')
    ix=X.index.intersection(G.index)
    if not len(ix):continue
    x=X.loc[ix].to_numpy(float)
    assert len(ix)>=2 and np.isfinite(x).all()
    assert g[g.sample_name.isin(ix)].preadaptation_population.nunique()==1
    a=G.loc[ix].to_numpy()
    h=pdist(a,'hamming')*a.shape[1]
    _,i,c=np.unique(a,axis=0,return_inverse=True,return_counts=True)
    f=c[i.reshape(-1)]
    n=len(ix); u,w=np.triu_indices(n,1)
    M=np.stack([1-np.corrcoef(x),np.abs(x.mean(1)[:,None]-x.mean(1))])
    Y=M[:,u,w]
    r=dict(pop=str(p),reg=str(reg),ids=list(ix),counts=c.tolist(),mean=Y.mean(1).tolist())
    if (c==max(c)).sum()==1 and len(c)>1:
        between=(f[u]==max(c))^(f[w]==max(c))
        within=(f[u]==max(c))&(f[w]==max(c))
        r['cross']=Y[:,between].mean(1).tolist()
        r['same']=Y[:,within].mean(1).tolist()
        minor.append(np.array(r['cross'])-r['same'])
    if np.ptp(h)>0:
        perm=np.array(list(itertools.permutations(range(n))))
        H=h-h.mean()
        stats=M[:,perm[:,u],perm[:,w]]@H/(H@H)
        scores.append(stats[:,0])
        draws.append(stats[:,rng.integers(len(perm),size=99999)])
        r['slope']=scores[-1].tolist()
    rows.append(r)
 obs=np.mean(scores,axis=0)
 null=np.mean(draws,axis=0)
 loo=(np.sum(scores,axis=0)-scores)/(len(scores)-1)
 out[tp]=dict(rows=rows,informative=len(scores),slope=obs.tolist(),p=((1+(np.abs(null)>=np.abs(obs[:,None])-1e-12).sum(1))/100000).tolist(),loo=[loo.min(0).tolist(),loo.max(0).tolist()],minor_n=len(minor),minor=np.mean(minor,axis=0).tolist())
Path('v15.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
print('V15DATA '+json.dumps(out,allow_nan=False))
