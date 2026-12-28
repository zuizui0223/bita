"""V8: harmonize within-focal-species diversity, with sample-size correction.
One contrast per independent P. fluorescens research programme.
No common pooled mean: source selection is targeted, competitor exposures differ.
"""
import io,json,math,itertools
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from chapter2_original_data_v7 import fetch,simpson,howells,diff,exact_permutation,contrasts_in_balanced_cells
OUT=Path("chapter2_harmonized_diversity_v8.json")
def unbiased(d,n):
    d=np.asarray(d,float);n=np.asarray(n,float)
    assert np.all(n>=2)
    return d*n/(n-1)
def combine_variance(components):
    # Each component is (variance contribution of a sample mean, residual df).
    v=sum(a for a,b in components)
    df=v*v/sum(a*a/b for a,b in components) if v>0 else None
    return v,df
def summarize(d,components):
    v,df=combine_variance(components)
    se=math.sqrt(v); h=float(stats.t.ppf(.975,df)*se) if df is not None else 0.
    return {"difference":float(d),"variance":v,"se":se,"df":df,"CI95":[d-h,d+h],
            "p":float(2*stats.t.sf(abs(d/se),df)) if se>0 else None,
            "variance_components":[[float(a),int(b)] for a,b in components]}
def chu_fixed(y,d):
    # 15 distinct co-culture compositions equally weighted; common monoculture
    # comparison counted ONCE. Fixed set of compositions, not random study contexts.
    mono=y[d.Group.to_numpy()=="P"]; assert len(mono)==6
    a=[]; components=[(float(mono.var(ddof=1)/6),5)]; means=[]
    for g in sorted(set(d.Group)-{"P"}):
        z=y[d.Group.to_numpy()==g]; assert len(z)==6
        a.append(z.mean());means.append({"group":g,"difference":float(z.mean()-mono.mean())})
        components.append((float(z.var(ddof=1)/6/225),5))
    assert len(a)==15
    return {"mono_mean":float(mono.mean()),"co_equal_composition_mean":float(np.mean(a)),
            **summarize(np.mean(a)-mono.mean(),components),"composition_contrasts":means}
def howells_contrast(rows,key,t):
    def val(z):
        a=z["within_species_simpson"];n=z["focal_colonies_sampled"]
        x=unbiased(a,n) if key=="unbiased" else np.asarray(a)
        return x[1]-x[0] if t=="change" else x[1]
    a=np.array([val(z) for z in rows if z["regime"]=="co"])
    b=np.array([val(z) for z in rows if z["regime"]=="mono"])
    assert len(a)==5 and len(b)==4
    components=[(float(a.var(ddof=1)/len(a)),len(a)-1),(float(b.var(ddof=1)/len(b)),len(b)-1)]
    return {"co_mean":float(a.mean()),"mono_mean":float(b.mean()),**summarize(a.mean()-b.mean(),components),
            "exact_permutation":exact_permutation(a,b)}
def main():
    d=pd.read_csv(io.BytesIO(fetch("chu_data")),sep="\t")
    d=d.loc[d.Transfer==3].copy()
    assert len(d)==96 and d.ID.nunique()==96 and d.Group.nunique()==16
    counts=d[["no.SM","no.WS","no.FZ"]].to_numpy(float)
    n=counts.sum(axis=1); y=simpson(counts); u=unbiased(y,n)
    x=np.column_stack([(d["Exis."+s]=="Y").to_numpy(int) for s in "AOSV"])
    h=howells(); rows=h["Pf_population_derived_metrics"]
    assert min(z["focal_colonies_sampled"][1] for z in rows)==5
    C={"plug_in":chu_fixed(y,d),"unbiased":chu_fixed(u,d),
       "unbiased_factorial_identity":contrasts_in_balanced_cells(u,x),
       "sample_n_range":[int(n.min()),int(n.max())]}
    H={k:{t:howells_contrast(rows,k,t) for t in ("endpoint","change")} for k in ("plug_in","unbiased")}
    # The unbiased diversity is probability of different types for two colonies
    # sampled without replacement; it is also the expected plug-in diversity
    # of an equal-sized m subsample times m/(m-1). No simulation needed.
    # A difference of two independent study contrasts is not a random-effects
    # meta estimate. Satterthwaite df uses fixed study-specific variance components.
    across={}
    for k in ("plug_in","unbiased"):
        a=C[k];b=H[k]["endpoint"]
        across[k]=summarize(a["difference"]-b["difference"],
                            a["variance_components"]+b["variance_components"])
    out={"source":"V6 SHA-pinned original files, V7 explicit schema","endpoint":"within-P. fluorescens Gini-Simpson; unbiased D=n/(n-1)*(1-sum(p_i^2))",
         "independent_programmes":2,"chu":C,"howells":H,"between_programme_contrast_difference":across,
         "scope":["fixed 15-composition mean in Chu vs E. coli partner in Howells; not identical treatments",
                  "unequal colony sampling in Howells; correction is for plug-in bias, not detection probability or representativeness",
                  "unbiased sample estimator can exceed 0.5 for two morphs at very small n",
                  "source-selected, same focal strain but different protocols; no representative cross-study moderator or common pooled mean",
                  "not direct evidence of historical ancestral two-task module splitting"],
         "meta_regression_performed":False,"common_mean_pooled":False}
    OUT.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(OUT.read_text())
if __name__=="__main__":main()
