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

def exact(rows):
    parts=[]; den=0
    for reg in sorted(set(r['reg'] for r in rows)):
        rr=[r for r in rows if r['reg']==reg]
        x=np.array([r['share'] for r in rr])
        x-=x.mean()
        den+=x@x
        y=np.array([r['metrics'] for r in rr])
        parts.append(x@np.array(list(itertools.permutations(y))))
    null=(parts[0][:,None,:]+parts[1][None,:,:]).reshape(-1,3)/den
    return dict(beta=null[0].tolist(),p=(np.abs(null)>=np.abs(null[0])-1e-12).mean(0).tolist(),n=len(null))
def analyze(tp,full=False,scale=True,omit=None,background=False):
    subs=m.index.drop('water') if full else m[m>.05].index
    z=d[(d.tp==tp)&d.substrate.isin(subs)]
    X=z.pivot(index='sample',columns='substrate',values='od_cor')
    assert X.notna().all().all()
    if scale:
        X=X.clip(lower=0)
        X=X.div(X.sum(axis=1),axis=0)
    anc=X.loc[X.index.str.startswith('anc')]
    assert len(anc)==5
    if omit:anc=anc.drop(omit)
    delta=X-anc.mean()
    rows=[]; direct=[]; perms=[]
    for (reg,p),v in z.groupby(['evolved','population']):
        ids=sorted(set(v['sample'])&set(G.index))
        if not ids: continue
        a=delta.loc[ids].values
        if background:
            other=z[(z.evolved==reg)&(z.population!=p)&z['sample'].isin(G.index)]
            a=a-np.mean([delta.loc[q['sample'].unique()].mean().values for _,q in other.groupby('population')],axis=0)
        _,i,c=np.unique(G.loc[ids].to_numpy(),axis=0,return_inverse=True,return_counts=True)
        f=c[i.flatten()]
        u,w=np.triu_indices(len(ids),1)
        h=a/np.linalg.norm(a,axis=1)[:,None]
        cos=(h@h.T)[u,w]
        prod=a[u]*a[w]
        opp=(prod<0).mean(1)
        metrics=[float(-cos.mean()),float(opp.mean()),float(np.mean(cos<0))]
        rows.append(dict(reg=reg,pop=p,ids=ids,counts=c.tolist(),share=float(1-max(c)/len(ids)),metrics=metrics))
        if len(set(f))>1:
            assert sorted(f)==[1,1,2,2]
            def cross(mask):
                pairs=mask[u]!=mask[w]
                return [-cos[pairs].mean(),opp[pairs].mean(),(cos[pairs]<0).mean()]
            direct.append([p,*cross(f==1)])
            perms.append([cross(np.isin(np.arange(4),ix)) for ix in itertools.combinations(range(4),2)])
    rr=[r for r in rows if len(r['ids'])==4]
    assert len(rows)==12 and len(rr)==8 and len(direct)==3
    stat=np.mean([q[1:] for q in direct],axis=0)
    dist=np.mean(list(itertools.product(*perms)),axis=1)
    return dict(rows=rows,gradient=exact(rr),loo={r['pop']:exact([q for q in rr if q!=r])['beta'] for r in rr},direct=direct,average=stat.tolist(),upper=(dist>=stat-1e-12).mean(0).tolist())
out={tp+label:analyze(tp,full,scale) for tp in ['T4','T5','T6'] for label,full,scale in [('',False,True),('_31',True,True),('_raw',False,False)]}
out['background']=analyze('T4',background=True)
out['ancestor_loo']={str(i):analyze('T4',omit='anc'+str(i))['gradient'] for i in range(1,6)}
Path('v18.json').write_text(json.dumps(out,allow_nan=False,indent=2)+'\n')
for k,v in list(out.items())[:-1]:print(k,np.round(v['gradient']['beta'],3),np.round(v['gradient']['p'],3),np.round(v['average'],3),np.round(v['upper'],3))
print(out['T4']['direct'],out['T4']['loo'])
print([(r['pop'],round(r['share'],2),np.round(r['metrics'],2)) for r in out['T4']['rows']])
