"""Run python contrasts.py with SciPy. Uses the sibling V12 input."""
import json, itertools, math, hashlib
from pathlib import Path
from scipy.stats import t
b=(Path(__file__).resolve().parent.parent/'chapter2_v12/input.json').read_bytes()
assert hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()=='f1e99d7c5a5bd4ac049ef445338434ba19501414'
c=json.loads(b)['chu']
m=c['mono_mean']
cells={'':(m,c['variance_components'][0][0])}
key=lambda s: ''.join(sorted(s))
for row,(v,df) in zip(c['composition_contrasts'],c['variance_components'][1:],strict=True):
    assert df==5
    cells[key(row['group'][1:])]=(m+row['difference'],225*v)
assert len(cells)==16 and abs(sum(v/225 if k else v for k,(_,v) in cells.items())-c['variance'])<1e-12
def contrast(w):
    d=sum(cells[k][0]*a for k,a in w.items())
    vs=[cells[k][1]*a*a for k,a in w.items()]
    se=math.sqrt(sum(vs))
    df=sum(vs)**2/sum(v*v/5 for v in vs)
    h=t.ppf(.975,df)*se
    return dict(delta=d,CI=[d-h,d+h],df=df,p=2*t.sf(abs(d/se),df),weights=w)
def holm(group):
    prev=0
    for i,r in enumerate(sorted(group.values(),key=lambda x:x['p'])):
        prev=max(prev,min(1,(len(group)-i)*r['p']))
        r['holm']=prev
def balanced(a,b):
    w={k:1/len(a) for k in a}
    w.update({k:-1/len(b) for k in b})
    return contrast(w)
partitions=[['AO','SV'],['AS','OV'],['AV','OS']]
fixed={}
for a,b in itertools.combinations(partitions,2):
    assert sorted(''.join(a))==sorted(''.join(b))==list('AOSV')
    fixed['+'.join(a)+' vs '+'+'.join(b)]=balanced(a,b)
holm(fixed)
factorial={}
contexts={}
for i,j in itertools.combinations('AOSV',2):
    bg=[k for k in cells if i not in k and j not in k]
    weights={k:1 if (i in k)==(j in k) else -1 for k in cells}
    sub={s:contrast({k:v for k,v in weights.items() if key(k.replace(i,'').replace(j,''))==s}) for s in bg}
    factorial[i+j]=contrast({k:v/4 for k,v in weights.items()})
    assert abs(sum(r['delta'] for r in sub.values())/4-factorial[i+j]['delta'])<1e-10
    contexts[i+j]=dict(backgrounds=sub,omit={s:contrast({k:v/3 for k,v in weights.items() if k not in sub[s]['weights']}) for s in bg})
holm(factorial)
swaps={}
for s in 'AOSV':
    for n in [1,2,3]:
        layer=[k for k in cells if len(k)==n]
        swaps[s+str(n)]=balanced([k for k in layer if s in k],[k for k in layer if s not in k])
holm(swaps)
drop={}
pairs=[k for k in cells if len(k)==2]
for s in 'AOSV':
    drop[s]={}
    for excluded in pairs:
        keep=[k for k in pairs if k!=excluded]
        drop[s][excluded]=balanced([k for k in keep if s in k],[k for k in keep if s not in k])
mods={s:contrast({k:v*(2 if s in k else -2) for k,v in factorial['AO']['weights'].items()}) for s in 'SV'}
holm(mods)
changes={}
for s in 'AOSV':
    for j in [1,3]:
        changes[s+'2-'+str(j)]=contrast({**swaps[s+'2']['weights'],**{k:-v for k,v in swaps[s+str(j)]['weights'].items()}})
holm(changes)
print(json.dumps(dict(cells=cells,changes=changes,drop=drop,mods=mods,fixed=fixed,factorial=factorial,contexts=contexts,swaps=swaps),indent=2,allow_nan=False))
