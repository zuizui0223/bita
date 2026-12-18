"""V10: test measured initial competitor density vs nominal identity in Chu.

No new independent study. Predeclare comparisons before executing this script.
The qualitative A/O biofilm class is taken from the original Discussion, not a
quantitative niche-distance assay; results are post-source exploratory.
"""
import io,json,math
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from chapter2_original_data_v7 import fetch,simpson
OUT=Path("chapter2_chu_density_transfer_v10.json")
SPECIES=list("AOSV")
def design(df):
    d0=df[df.Transfer==0].set_index("ID").sort_index()
    d3=df[df.Transfer==3].set_index("ID").sort_index()
    assert len(df)==384 and len(d0)==len(d3)==96 and d0.index.equals(d3.index)
    assert d0.index.is_unique and d0.Group.equals(d3.Group)
    g=d0.Group.to_numpy()
    assert len(set(g))==16 and set(pd.Series(g).value_counts())=={6}
    x=np.column_stack([(d0["Exis."+s]=="Y").to_numpy(int) for s in SPECIES])
    for j,s in enumerate(SPECIES):
        assert set(d0["Exis."+s])=={"Y","N"}
        assert np.array_equal(x[:,j],d0.Group.str.contains(s,regex=False).to_numpy(int))
    assert len(np.unique(x,axis=0))==16
    dil=d0["comu.dil.fac"].to_numpy(float)
    vol=d0["comu.vol.plated"].to_numpy(float)
    assert np.all(np.isfinite(dil)&(dil>0)) and np.all(np.isfinite(vol)&(vol>0))
    counts=[]
    for j,s in enumerate(SPECIES):
        z=d0["no."+s].to_numpy(float)
        assert np.isfinite(z[x[:,j]==1]).all() and (z[x[:,j]==1]>=0).all()
        assert np.all(np.isnan(z[x[:,j]==0])|(z[x[:,j]==0]==0))
        counts.append(np.where(x[:,j]==1,z,0.0))
    density=np.column_stack(counts)/(dil*vol/1000)[:,None]
    focal=d0["no.P"].to_numpy(float)/(dil*vol/1000)
    assert np.all(np.isfinite(focal)&(focal>=0))
    m=d3[["no.SM","no.WS","no.FZ"]].to_numpy(float)
    assert np.isfinite(m).all() and (m>=0).all()
    n=m.sum(axis=1); assert (n>=2).all()
    y=simpson(m)*n/(n-1)
    return y,g,x,density,focal
def cv(y,g,z):
    p=np.full(len(y),np.nan)
    ranks=[]
    for k in sorted(set(g)):
        t=g==k; a=~t
        X=np.column_stack([np.ones(len(y)),z])
        b,_,rank,_=np.linalg.lstsq(X[a],y[a],rcond=None)
        if rank!=X.shape[1]:raise ValueError("rank deficient held-out model")
        p[t]=X[t]@b
        ranks.append(int(rank))
    assert np.isfinite(p).all()
    mse=float(np.mean((y-p)**2))
    ge=[float(np.mean((y-p)[g==k])) for k in sorted(set(g))]
    return {"replicate_rmse":math.sqrt(mse),"composition_mean_rmse":float(np.sqrt(np.mean(np.square(ge)))),
        "replicate_mae":float(np.mean(np.abs(y-p))),"prediction_range":[float(p.min()),float(p.max())],
        "heldout_compositions":len(ge),"model_columns_including_intercept":ranks[0]}
def center(z,g):
    z=np.asarray(z,float).copy()
    for k in set(g):z[g==k]-=z[g==k].mean(axis=0)
    return z
def within_test(y,g,z,seed=20261210,B=4999):
    # Group-specific intercepts are eliminated; test only variation across
    # founding cultures with the same nominal competitor composition.
    yc=center(y,g); Z=center(z,g)
    beta,_,rank,_=np.linalg.lstsq(Z,yc,rcond=None)
    if rank!=Z.shape[1]:raise ValueError("rank deficient within-group model")
    ss=float(yc@yc); fitted=Z@beta; rss=float((yc-fitted)@(yc-fitted))
    r2=1-rss/ss
    df=len(y)-len(set(g))-Z.shape[1]
    se=np.sqrt(np.diag(np.linalg.inv(Z.T@Z))*(rss/df))
    rng=np.random.default_rng(seed)
    Q,_=np.linalg.qr(Z,mode="reduced")
    stat=float(np.sum((Q.T@yc)**2))
    ge=[np.flatnonzero(g==k) for k in sorted(set(g))]
    n_ge=0
    for _ in range(B):
        yp=yc.copy()
        for a in ge:yp[a]=rng.permutation(yc[a])
        n_ge+=float(np.sum((Q.T@yp)**2))>=stat-1e-12
    h=stats.t.ppf(.975,df)*se
    return {"n":len(y),"groups":len(ge),"within_R2":r2,"beta":beta.tolist(),"ordinary_OLS_CI95":np.column_stack([beta-h,beta+h]).tolist(),
            "permutation_p":(n_ge+1)/(B+1),"permutations":B,
            "interpretation":"conditional observational association; permutation exchangeability within composition assumed"}
def run():
    df=pd.read_csv(io.BytesIO(fetch("chu_data")),sep="\t")
    y,g,x,d,f=design(df); rich=x.sum(axis=1); bio=d[:,:2].sum(axis=1); other=d[:,2:].sum(axis=1)
    # Confirm A/O mapping exactly. The source described qualitatively visible
    # biofilms for these taxa; it did not directly measure niche overlap.
    base={"intercept":np.empty((len(y),0)),"richness":rich[:,None],"O_identity":x[:,1:2],
          "all_four_additive":x,"AO_presence_count":x[:,:2].sum(axis=1)[:,None],
          "AO_interaction":np.column_stack([x[:,0],x[:,1],x[:,0]*x[:,1]])}
    out={"n":len(y),"composition_n":len(set(g)),"source":"Chu 2021 SHA-pinned original data, V6 receipt",
         "outcome":"sample-size-corrected focal Gini-Simpson at Transfer 3",
         "predictors":"Transfer 0 estimated CFU/mL, qualitative biofilm-forming A/O vs S/V",
         "density_ranges":{s:[float(d[:,j].min()),float(d[:,j].max())] for j,s in enumerate(SPECIES)},
         "focal_density_range":[float(f.min()),float(f.max())],"comparisons":{},"within_composition":{},
         "meta_regression_performed":False,"independent_new_programmes":0}
    for scale in (1e5,1e6,1e7):
        L=lambda a:np.log10(1+a/scale)
        total=L(d.sum(axis=1)); b=L(bio); o=L(other); fl=L(f)
        designs={**base,"initial_focal_only":fl[:,None],"initial_total_competitor_density":total[:,None],
            "initial_total_density_plus_richness":np.column_stack([total,rich]),
            "initial_biofilm_other_density":np.column_stack([b,o]),
            "initial_biofilm_other_plus_focal":np.column_stack([b,o,fl]),
            "AO_interaction_plus_density":np.column_stack([base["AO_interaction"],total]),
            "AO_presence_count_plus_density":np.column_stack([base["AO_presence_count"],total])}
        results={k:cv(y,g,z) for k,z in designs.items()}
        for v in results.values():v["rmse_ratio_to_richness"]=v["replicate_rmse"]/results["richness"]["replicate_rmse"]
        out["comparisons"][str(int(scale))]=results
        out["within_composition"][str(int(scale))]={
            "total_density":within_test(y,g,total[:,None]),
            "biofilm_other_density":within_test(y,g,np.column_stack([b,o])),
            "total_and_focal":within_test(y,g,np.column_stack([total,fl]))}
    out["limitations"]=["density is estimated from starting plate counts and plated volume, not direct competition fitness",
      "A/O class is qualitative and source-selected, not a cross-study validated measured niche overlap",
      "within-composition density variation is not separately randomized",
      "leave-one-composition-out holds out combinations, not species or laboratories",
      "three prespecified transform scales are sensitivity checks, not an optimization; 1e6 primary",
      "no general claim about shape differentiation or historical two-task splitting"]
    OUT.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(OUT.read_text())
if __name__=="__main__":run()
