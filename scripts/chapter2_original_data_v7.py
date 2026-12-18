"""Chapter 2 V7: explicit, source-adjudicated original-data reconstruction.

Use only the SHA-pinned public data files from V6. Never execute author R.
Chu: one endpoint per evolution microcosm; all 16 x 6 factorial cells.
Howells: each founding culture once per time; no pooling of species or weeks.
The new density contrast is exploratory and conditional on plate-count recovery.
"""
import io, itertools, json, math, re
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from openpyxl import load_workbook
from chapter2_original_data_v6 import fetch, ols, f_add

OUT=Path("chapter2_original_data_v7.json")
SPECIES=list("AOSV")
def scalar(x): return float(x)
def diff(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float)
    d=float(a.mean()-b.mean())
    v1=a.var(ddof=1)/len(a); v2=b.var(ddof=1)/len(b)
    v=v1+v2
    if v==0: return {"difference":d,"se":0.0,"welch95":[d,d],"df":None}
    df=float(v*v/(v1*v1/(len(a)-1)+v2*v2/(len(b)-1)))
    h=float(stats.t.ppf(.975,df)*math.sqrt(v))
    return {"difference":d,"se":float(math.sqrt(v)),"welch95":[d-h,d+h],"df":df}
def simpson(a):
    a=np.asarray(a,float)
    if np.any(a<0) or np.any(a.sum(axis=-1)<=0): raise ValueError("invalid morph counts")
    p=a/a.sum(axis=-1,keepdims=True)
    return 1-(p*p).sum(axis=-1)
def fit_report(y,cols):
    m=ols(y,cols)
    if m is None: raise ValueError("nonidentifiable OLS")
    return m
def holm(p):
    p=np.asarray(p,float); order=np.argsort(p)
    z=np.minimum(1,np.maximum.accumulate(p[order]*(len(p)-np.arange(len(p)))))
    out=np.empty(len(p)); out[order]=z
    return out.tolist()
def contrasts_in_balanced_cells(y,x):
    # Each competitor's presence effect averaged across all 2^3 matched
    # competitor combinations, not treating the eight contrasts as studies.
    y=np.asarray(y,float); effects={}
    for j,s in enumerate(SPECIES):
        ix=[i for i in range(4) if i!=j]; ds=[]; vs=[]
        for combo in itertools.product((0,1),repeat=3):
            mask=(x[:,ix]==np.asarray(combo)).all(axis=1)
            a=y[mask&(x[:,j]==1)]; b=y[mask&(x[:,j]==0)]
            assert len(a)==len(b)==6
            d=float(a.mean()-b.mean())
            v1=float(a.var(ddof=1)/6); v2=float(b.var(ddof=1)/6)
            ds.append(d); vs.extend([v1,v2])
        est=float(np.mean(ds)); var=sum(vs)/64
        if var>0:
            df=sum(vs)**2/sum(v*v/5 for v in vs)
            h=float(stats.t.ppf(.975,df)*math.sqrt(var))
            p=float(2*stats.t.sf(abs(est/math.sqrt(var)),df))
        else: df=None; h=0.; p=1. if est==0 else 0.
        effects[s]={"difference":est,"CI95":[est-h,est+h],"se":math.sqrt(var),"df":df,
                    "p_exploratory":p,"eight_background_contrasts":ds,
                    "positive_backgrounds":sum(d>0 for d in ds),"negative_backgrounds":sum(d<0 for d in ds)}
    adj=holm([effects[s]["p_exploratory"] for s in SPECIES])
    for s,p in zip(SPECIES,adj): effects[s]["p_holm_four_competitors"]=p
    return effects
def loco(y,x,g):
    n=len(y); r=x.sum(axis=1)
    designs={"intercept":np.empty((n,0)),"richness":r[:,None],
             "O_identity":x[:,1:2],"all_four_additive":x,
             "A_O_interaction":np.column_stack([x[:,0],x[:,1],x[:,0]*x[:,1]])}
    for j,s in enumerate(SPECIES):
        if s!="O": designs[s+"_identity"]=x[:,j:j+1]
    output={}
    for name,z in designs.items():
        pred=np.full(n,np.nan)
        for group in np.unique(g):
            test=g==group; train=~test
            assert test.sum()==6
            X=np.column_stack([np.ones(n),z])
            b,_,rank,_=np.linalg.lstsq(X[train],y[train],rcond=None)
            assert rank==X.shape[1]
            pred[test]=X[test]@b
        output[name]={"rmse":float(np.sqrt(np.mean((y-pred)**2))),"mae":float(np.mean(np.abs(y-pred)))}
    base=output["richness"]["rmse"]
    for v in output.values(): v["rmse_relative_to_richness"]=v["rmse"]/base
    return output
def chu():
    df=pd.read_csv(io.BytesIO(fetch("chu_data")),sep="\t")
    assert len(df)==384 and df.ID.nunique()==96
    assert set(df.Transfer)=={0,1,2,3}
    assert (df.groupby("ID").Transfer.nunique()==4).all()
    d=df.loc[df.Transfer==3].copy()
    assert len(d)==96 and d.ID.nunique()==96
    assert set(d.Group.value_counts())=={6} and d.Group.nunique()==16
    count=d[["no.SM","no.WS","no.FZ"]].to_numpy(float)
    assert np.isfinite(count).all() and (count>=0).all()
    if not (count.sum(axis=1)==100).all():
        # Source says 100 colonies; report rather than silently changing rows.
        totals=count.sum(axis=1)
        total_info={"min":float(totals.min()),"max":float(totals.max()),"n_not_100":int(np.sum(totals!=100))}
    else: total_info={"min":100,"max":100,"n_not_100":0}
    x=np.column_stack([(d["Exis."+s]=="Y").to_numpy(int) for s in SPECIES])
    for j,s in enumerate(SPECIES):
        assert set(d["Exis."+s])=={"N","Y"}
        assert np.array_equal(x[:,j],d.Group.str.contains(s,regex=False).to_numpy(int))
    assert len(np.unique(x,axis=0))==16
    r=d["comu.rich"].to_numpy(float)
    assert np.array_equal(r,1+x.sum(axis=1))
    y=simpson(count); ws=count[:,1]/count.sum(axis=1)
    base=fit_report(y,[]); mr=fit_report(y,[r]); mo=fit_report(y,[x[:,1]])
    jo=fit_report(y,[x[:,1],r]); ww=fit_report(y,[ws]); anyc=fit_report(y,[r>1])
    anchors={"richness":f_add(base,mr),"O_first":(base["rss"]-mo["rss"])/(jo["rss"]/jo["df"]),
             "richness_after_O":f_add(mo,jo),"WS_proportion":f_add(base,ww),
             "any_competitor":f_add(base,anyc)}
    expected={"richness":10.204,"O_first":31.898,"richness_after_O":.620,"WS_proportion":369.820,"any_competitor":3.606}
    # The source rounded F to three decimals, except WS 369.82.
    assert all(abs(anchors[k]-v)<.015 for k,v in expected.items()),(anchors,expected)
    rows={}
    for j,s in enumerate(SPECIES):
        a=fit_report(y,[x[:,j]]); joint=fit_report(y,[x[:,j],r])
        rows[s]={"presence_only_R2":a["r2"],"joint_R2":joint["r2"],"identity_delta_after_richness":joint["r2"]-mr["r2"],
                 "identity_after_richness_F":f_add(mr,joint),"identity_after_richness_p":float(stats.f.sf(f_add(mr,joint),1,93)),
                 "conditional_identity_coefficient":joint["beta"][1],
                 "identity_first_F":(base["rss"]-a["rss"])/(joint["rss"]/joint["df"]),
                 "richness_after_identity_F":f_add(a,joint)}
    for s,p in zip(SPECIES,holm([rows[s]["identity_after_richness_p"] for s in SPECIES])):
        rows[s]["identity_after_richness_p_holm"]=p
    addon=fit_report(y,[x[:,j] for j in range(4)])
    aoint=fit_report(y,[x[:,0],x[:,1],x[:,0]*x[:,1]])
    pr={"n":96,"rows_long":384,"count_totals":total_info,"published_F_reproduced":anchors,
        "R2":{"richness":mr["r2"],"O":mo["r2"],"O_plus_richness":jo["r2"],
              "all_four_additive":addon["r2"],"A_O_interaction":aoint["r2"]},
        "identity_models":rows,
        "factorial_simpson_contrasts":contrasts_in_balanced_cells(y,x),
        "factorial_WS_fraction_contrasts":contrasts_in_balanced_cells(ws,x),
        "heldout_community_combination_prediction":loco(y,x,d.Group.to_numpy()),
        "any_competitor_raw_simpson":diff(y[r>1],y[r==1]),
        "any_competitor_means":{"presence":float(y[r>1].mean()),"absence":float(y[r==1].mean()),"n_presence":int((r>1).sum()),"n_absence":int((r==1).sum())}}
    # The dilution factor is the plated fraction of the original sample.
    # Volume is in microlitres as described in the primary article.
    # Validate that all needed plate-count quantities are finite before use.
    dilution=d["comu.dil.fac"].to_numpy(float); volume=d["comu.vol.plated"].to_numpy(float); n=d["no.P"].to_numpy(float)
    assert (dilution>0).all() and (volume>0).all() and (n>=0).all()
    density=n/(dilution*volume/1000)
    wsd=density*ws; non=density*(1-ws)
    pr["density_sanity"]={"focal_zero_plates":int((n==0).sum()),"WS_zero_estimates":int((wsd==0).sum()),
        "other_zero_estimates":int((non==0).sum()),"total_CFU_mL_range":[float(density.min()),float(density.max())],
        "caveat":"absolute morphotype density estimated from total focal plate counts times separate colony sample shares; plate zeros not extinctions"}
    pr["density_contrasts"]={}
    for pc in (1,100,10000):
        lws=np.log10(wsd+pc); lnon=np.log10(non+pc); ltot=np.log10(density+pc)
        pr["density_contrasts"][str(pc)]={"WS":contrasts_in_balanced_cells(lws,x),
             "non_WS":contrasts_in_balanced_cells(lnon,x),"total":contrasts_in_balanced_cells(ltot,x),
             "within_population_log_WS_minus_other":contrasts_in_balanced_cells(lws-lnon,x)}
    pr["interpretation"]="factorial competitor contrasts at endpoint; within-study only; no direct measurement of mutation-origin rates, ancestral task trade-offs, or species-general moderator"
    return pr

def parse_colonies(ws,col,prefix,labels):
    out={}; active=None
    for i in range(1,ws.max_row+1):
        v=ws.cell(i,col).value
        if not isinstance(v,str): continue
        key=v.strip().lower()
        if re.fullmatch(prefix+r"\d+",key):
            active=key
            if active in out: raise ValueError("duplicate culture "+active)
            out[active]={}
        elif active is not None and key in labels:
            if key in out[active]: raise ValueError("duplicate morph label")
            a,b=ws.cell(i,col+1).value,ws.cell(i,col+2).value
            for value in (a,b):
                if value is not None and (not isinstance(value,(int,float)) or not math.isfinite(value) or value<0 or int(value)!=value):
                    raise ValueError(f"noncount {active} {key} {value}")
            out[active][key]=[a,b]
    assert all(set(v)==set(labels) for v in out.values()),out
    return out
def exact_permutation(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float); x=np.concatenate([a,b]); n=len(a)
    obs=float(a.mean()-b.mean()); ds=[]
    for ix in itertools.combinations(range(len(x)),n):
        m=np.zeros(len(x),bool); m[list(ix)]=True
        ds.append(float(x[m].mean()-x[~m].mean()))
    return {"difference":obs,"two_sided_p":sum(abs(d)>=abs(obs)-1e-12 for d in ds)/len(ds),"n_allocations":len(ds),
            "assumption":"exchangeable independent founding microcosms; post-source exploratory"}
def howells():
    wb=load_workbook(io.BytesIO(fetch("howells")),data_only=True)
    ws=wb["Colony counts"]
    c=parse_colonies(ws,1,"c",["wrinkly","smooth","e.coli"])
    p=parse_colonies(ws,6,"p",["wrinkly","smooth"])
    e=parse_colonies(ws,11,"e",["small","big"])
    assert set(c)=={f"c{i}" for i in range(1,6)}
    assert set(p)=={"p1","p3","p4","p5"}
    assert set(e)=={f"e{i}" for i in range(1,6)}
    def pf_rows(group,regime):
        rows=[]
        for k,v in sorted(group.items()):
            a=np.asarray([v["wrinkly"],v["smooth"]],float).T
            if not np.isfinite(a).all(): raise ValueError("Pf missing counts; no imputation")
            s=simpson(a); f=a[:,0]/a.sum(axis=1)
            rows.append({"culture":k,"regime":regime,"within_species_simpson":s.tolist(),"WS_share_within_Pf":f.tolist(),
                "morphotypes_detected_week8":int(np.sum(a[1]>0)),"focal_colonies_sampled":[int(z) for z in a.sum(axis=1)]})
        return rows
    rows=pf_rows(c,"co")+pf_rows(p,"mono")
    co=[z for z in rows if z["regime"]=="co"]; mono=[z for z in rows if z["regime"]=="mono"]
    def test(key,change=False):
        def get(z): return z[key][1]-z[key][0] if change else z[key][1]
        a=[get(z) for z in co]; b=[get(z) for z in mono]
        return {"co_mean":float(np.mean(a)),"mono_mean":float(np.mean(b)),
                **diff(a,b),"permutation":exact_permutation(a,b)}
    # E. coli SCV blank at week1 is NOT converted to zero. Week8 numeric
    # small counts are required; co-culture sheet aggregates E. coli.
    eco=[]
    for k,v in sorted(e.items()):
        a=np.array([v["small"][1],v["big"][1]],float)
        assert np.isfinite(a).all() and a.sum()>0
        eco.append({"culture":k,"small_share_week8":float(a[0]/a.sum()),
             "simpson_week8":float(simpson(a[None,:])[0]),"morphotypes_detected_week8":int(np.sum(a>0)),
             "week1_small_cell_blank":v["small"][0] is None})
    return {"n_cocultures":5,"n_Pf_mono":4,"n_Ecoli_mono":5,
        "Pf_population_derived_metrics":rows,"Pf_week8_binary_endpoint":{"co":sum(z["morphotypes_detected_week8"]>=2 for z in co),"mono":sum(z["morphotypes_detected_week8"]>=2 for z in mono)},
        "Pf_week8_simpson":test("within_species_simpson"),"Pf_change_simpson":test("within_species_simpson",True),
        "Pf_week8_WS_share":test("WS_share_within_Pf"),"Pf_change_WS_share":test("WS_share_within_Pf",True),
        "Ecoli_mono_endpoint":eco,"Ecoli_mono_with_both_morphotypes":sum(z["morphotypes_detected_week8"]>=2 for z in eco),
        "Ecoli_co_morphotype_status":"not separate SCV and LCV columns; original paper reports no observed SCV; counts alone do not independently verify SCV absence",
        "scope":"one experiment, two species sharing five co-cultures; no independent extra study or repeated-week replication"}
def main():
    out={"source":"V6 SHA-pinned original files","chu":chu(),"howells":howells(),
         "meta_pool_performed":False,"meta_regression_performed":False,
         "notes":"Exploratory source reanalysis. No cross-study mean; species, partner and outcome dependence remain."}
    OUT.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    # Full artifact plus focused log for verification; no raw source files.
    c=out["chu"]; h=out["howells"]
    print(json.dumps({"source":"V7 original-cell reanalysis","chu":{k:v for k,v in c.items() if k!="density_contrasts"},
         "chu_density_O":{pc:{k:v["O"] for k,v in z.items()} for pc,z in c["density_contrasts"].items()},
         "howells":h,"meta_pool_performed":False},indent=2,allow_nan=False))
if __name__=="__main__": main()
