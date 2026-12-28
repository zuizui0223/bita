"""Endpoint contrasts in the six two-competitor cells. V6 checks the source SHA256."""
import io,json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from chapter2_original_data_v6 import fetch
from chapter2_original_data_v7 import holm

d=pd.read_csv(io.BytesIO(fetch("chu_data")),sep="\t")
d=d[(d.Transfer==3)&(d["comu.rich"]==3)].copy()
d["pair"]=d.Group.map(lambda g: ''.join(sorted(g.replace('P',''))))
assert len(d)==d.ID.nunique()==36 and set(d.pair)==set("AO AS AV OS OV SV".split())
assert (d.groupby("pair").size()==6).all()
s,w,f=d[["no.SM","no.WS","no.FZ"]].to_numpy(float).T
n=s+w+f
assert (n>=2).all()
total=d["no.P"].to_numpy(float)*1000/(d["comu.dil.fac"]*d["comu.vol.plated"]).to_numpy(float)
assert np.isfinite(total).all() and (total>=0).all()
z={"D":(n*n-s*s-w*w-f*f)/(n*(n-1)),"WS_other":2*w*(s+f)/(n*(n-1)),
   "SM_FZ":2*s*f/(n*(n-1)),"WS_share":w/n,"WS_top":((w>s)&(w>f)).astype(float)}
assert np.allclose(z["D"],z["WS_other"]+z["SM_FZ"])
for k,v in dict(total=total,WS=total*(w/n),other=total*((s+f)/n),SM=total*(s/n),FZ=total*(f/n)).items():
    z[k]=v
    z[k+"_zero"]=(v==0).astype(float)
    for a in (1,1000,1000000):
        z[k+"_log"+str(a)]=np.log10(v+a)
df=pd.DataFrame(z)
df["pair"]=d.pair.to_numpy()
by=df.groupby("pair")
means=by.mean()
var=by.var()/6
def compare(skip):
    groups=[k for k in means.index if k!=skip]
    pos=[k for k in groups if "O" in k]
    neg=[k for k in groups if "O" not in k]
    ans={}
    for k in z:
        a,b=[float(means.loc[g,k].mean()) for g in (pos,neg)]
        v=np.concatenate([var.loc[g,k].to_numpy()/len(g)**2 for g in (pos,neg)])
        r=dict(with_O=a,without_O=b,diff=a-b)
        if v.sum()>0:
            dfree=v.sum()**2/(v@v/5)
            se=np.sqrt(v.sum())
            h=t.ppf(.975,dfree)*se
            r.update(ci=[a-b-h,a-b+h],p=2*t.sf(abs(a-b)/se,dfree))
        ans[k]=r
    keys=["WS","other","total"]
    for k,p in zip(keys,holm([ans[k].get("p",1.) for k in keys])):
        ans[k]["holm3"]=float(p)
    assert np.isclose(ans["WS"]["diff"]+ans["other"]["diff"],ans["total"]["diff"])
    return ans
out={"cells":means.to_dict("index"),"all":compare(None),"omit":{k:compare(k) for k in means.index}}
assert np.isclose(out["all"]["D"]["diff"],.19843840705909674)
assert np.isclose(out["omit"]["AO"]["D"]["diff"],.14012906846240186)
Path("v14.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
print("V14DATA "+json.dumps(out,allow_nan=False))
