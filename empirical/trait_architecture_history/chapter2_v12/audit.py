"""Recompute from the archived V8 population summaries with Python 3 and scipy."""
from pathlib import Path
import json, math
from scipy.stats import t, norm
root=Path(__file__).resolve().parent
data=json.loads((root/'input.json').read_text())
c,h=data['chu'],data['howells']
m=c['mono_mean']
u=c['variance_components'][0][0]
cells={r['group']:(m+r['difference'],225*v[0]) for r,v in zip(c['composition_contrasts'],c['variance_components'][1:],strict=True)}
assert len(cells)==15 and abs(sum(v for _,v in cells.values())/225+u-c['variance'])<1e-12
def estimate(y,parts,log=False):
    v=sum(a for a,d in parts)
    df=v*v/sum(a*a/d for a,d in parts)
    se=math.sqrt(v)
    q=t.ppf(.975,df)*se
    z=[y,y-q,y+q]
    return dict(effect_CI95=z,df=df,p=2*t.sf(abs(y/se),df),normal_p=2*norm.sf(abs(y/se)),percent_CI95=[100*math.expm1(a) for a in z] if log else None)
def group(g):
    n=len(g)
    return sum(cells[k][0] for k in g)/n,[(cells[k][1]/n**2,5) for k in g]
def scaled(parts,a):
    return [(v/a**2,d) for v,d in parts]
single=[k for k in cells if len(k)==2]
multi=[k for k in cells if len(k)>2]
assert len(single)==4 and len(multi)==11
a,b=h['co_mean'],h['mono_mean']
hp=h['variance_components']
hl=scaled(hp[:1],a)+scaled(hp[1:],b)
out={}
for label,g in [('all',list(cells)),('one',single),('multiple',multi)]:
    x,p=group(g)
    raw=p+[(u,5)]
    log=scaled(p,x)+[(u/m**2,5)]
    out[label]=dict(cells=g,mean=x,delta=estimate(x-m,raw),lnRR=estimate(math.log(x/m),log,True),
        delta_vs_Howells=estimate(x-m-a+b,raw+hp),
        lnRR_vs_Howells=estimate(math.log(x*b/(m*a)),log+hl,True))
x,p=group(multi)
y,q=group(single)
out['multiple_minus_one']=estimate(x-y,p+q)
out['Howells']=estimate(math.log(a/b),hl,True)
assert abs(out['all']['delta_vs_Howells']['p']-.13144694)<1e-7
tests={}
for species in 'AOSV':
    contrasts=[]
    parts=[]
    for present in (True,False):
        subset=[k for k in cells if (species in k)==present]
        x,p=group([k for k in subset if len(k)>2])
        y,q=group([k for k in subset if len(k)==2])
        contrasts.append(estimate(x-y,p+q))
        parts+=p+q
    tests[species]=dict(present=contrasts[0],absent=contrasts[1],
        interaction=estimate(contrasts[0]['effect_CI95'][0]-contrasts[1]['effect_CI95'][0],parts))
adj=0
for i,r in enumerate(sorted(tests.values(),key=lambda r:r['interaction']['p'])):
    adj=max(adj,min(1,(4-i)*r['interaction']['p']))
    r['holm_four']=adj
out['partner_tests']=tests
x,p=group([k for k in cells if len(k)==3])
y,q=group(single)
out['two_minus_one']=estimate(x-y,p+q)
out['drop_one_multiple']={}
for omitted in multi:
    x,p=group([k for k in multi if k!=omitted])
    out['drop_one_multiple'][omitted]=estimate(x-y,p+q)
print(json.dumps(out,indent=2,allow_nan=False))
