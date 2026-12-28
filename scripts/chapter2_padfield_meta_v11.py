"""V11: independent Padfield source-cell replication, and a bounded pilot synthesis.

The authors' R code is inspected, not executed. Primary source-specific metric
is mean clone-pair Euclidean OD distance (VP). Source I/R and pair-mean variants
are retained side by side; no claim that the latter repairs the authors'
theoretical normalization. Population is the experimental unit.
"""
import hashlib,io,itertools,json,math,urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats,optimize
from scipy.spatial.distance import pdist
from chapter2_original_data_v7 import fetch,simpson,howells
from chapter2_harmonized_diversity_v8 import unbiased,chu_fixed,howells_contrast

OUT=Path("chapter2_padfield_meta_v11.json")
SOURCE_REPO="padpadpadpad/Padfield_2020_ISME_preadaptation_diversity_effect"
SOURCE_COMMIT="d66645c02e0b1b12ae9e8b7543a0070fe47a9d2f"
SOURCE_PATH="data/resource_use_data.csv"
SOURCE_SIZE=1864406
SOURCE_BLOB="aa339a5c7fd2e4fccf721d800ec3d487ee7fa1c9"

def padfield_bytes():
    url=f"https://raw.githubusercontent.com/{SOURCE_REPO}/{SOURCE_COMMIT}/{SOURCE_PATH}"
    req=urllib.request.Request(url,headers={"User-Agent":"BITA original data research verification"})
    with urllib.request.urlopen(req,timeout=40) as f:
        b=f.read(SOURCE_SIZE+1)
    assert len(b)==SOURCE_SIZE
    blob=hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()
    assert blob==SOURCE_BLOB,(blob,SOURCE_BLOB)
    return b

def calculate(df,exclude,substrates=None):
    z=df[(df.od_wave==590)&(df.tp=="T4")&(~df["sample"].isin(exclude))].copy()
    if substrates is None:
        a=z.groupby("substrate").od_cor.mean()
        substrates=sorted(a[a>.05].index.tolist())
    assert len(substrates)==18
    z=z[z.substrate.isin(substrates)]
    assert z.od_cor.notna().all()
    records=[]
    for (regime,pop),v in z.groupby(["evolved","population"],sort=True):
        assert not v.duplicated(["sample","substrate"]).any()
        X=v.pivot(index="sample",columns="substrate",values="od_cor").reindex(columns=substrates)
        assert X.notna().all().all()
        x=X.to_numpy(float); n=len(x)
        assert n>=3
        sd=x.std(axis=1,ddof=1); corr=np.corrcoef(x)
        p,q=np.triu_indices(n,1); m=len(p)
        ii=sd[p]*sd[q]*(1-corr[p,q]); rr=(sd[p]-sd[q])**2
        profile_means=x.mean(axis=1)
        relvp=float(pdist(x/profile_means[:,None]).mean()) if np.all(profile_means>0) else None
        records.append({"regime":regime,"population":pop,"n_clones":n,
            "sample_ids":X.index.astype(str).tolist(),"VP":float(pdist(x).mean()),
            "VG":float(x.var(axis=0,ddof=1).mean()),
            "I_author":float(ii.mean()/(m-1)),"R_author":float(rr.mean()*(m-1)/2),
            "I_pairmean":float(ii.mean()),"R_pairmean":float(rr.mean()),
            "one_minus_mean_Pearson":float(np.mean(1-corr[p,q])),
            "relative_profile_VP":relvp,"mean_OD":float(x.mean())})
    return records,substrates

def exact_permutation(a,b):
    a=np.asarray(a); b=np.asarray(b); x=np.r_[a,b]
    obs=float(a.mean()-b.mean()); hits=0; n=0
    for ids in itertools.combinations(range(len(x)),len(a)):
        t=np.zeros(len(x),bool); t[list(ids)]=True
        d=float(x[t].mean()-x[~t].mean())
        hits+=abs(d)>=abs(obs)-1e-12
        n+=1
    return {"p":hits/n,"allocations":n}

def contrast(rows,key):
    a=np.array([v[key] for v in rows if v["regime"]=="with_community"],float)
    b=np.array([v[key] for v in rows if v["regime"]=="without_community"],float)
    assert len(a)==len(b)==6 and np.isfinite(a).all() and np.isfinite(b).all()
    v1=float(a.var(ddof=1)/6); v2=float(b.var(ddof=1)/6); va=v1+v2
    d=float(a.mean()-b.mean()); se=math.sqrt(va)
    df=va**2/(v1**2/5+v2**2/5)
    m=stats.t.ppf(.975,df)*se
    pooled=math.sqrt((a.var(ddof=1)+b.var(ddof=1))/2)
    J=math.exp(math.lgamma(5)-.5*math.log(5)-math.lgamma(4.5))
    anc=[v[key] for v in rows if v["regime"]=="ancestor"]
    assert len(anc)==1
    return {"co_mean":float(a.mean()),"mono_mean":float(b.mean()),
        "co_sd":float(a.std(ddof=1)),"mono_sd":float(b.std(ddof=1)),
        "difference":d,"variance":va,"variance_co_mean":v1,"variance_mono_mean":v2,
        "welch_df":df,"CI95":[float(d-m),float(d+m)],
        "F_equal_variance":float(d*d/va),"p_equal_variance":float(stats.f.sf(d*d/va,1,10)),
        "hedges_g":float(J*d/pooled),"permutation":exact_permutation(a,b),
        "ancestor_descriptive":anc[0],"evolved_above_ancestor_count":int(np.sum(np.r_[a,b]>anc[0])),
        "n_evolved_populations":12}

def padfield():
    raw=padfield_bytes()
    d=pd.read_csv(io.BytesIO(raw),dtype={"sample":str})
    assert len(d)==14912
    z=d[(d.od_wave==590)&(d.tp=="T4")]
    assert len(z)==1664
    all_ids=set(d.loc[d.evolved!="ancestor","sample"])
    endpoint_ids=set(z.loc[z.evolved!="ancestor","sample"])
    primary,subs=calculate(d,["33","45"])
    extra,_=calculate(d,[],subs)
    keys=["VP","VG","I_author","I_pairmean","R_author","R_pairmean","one_minus_mean_Pearson","relative_profile_VP","mean_OD"]
    p={k:contrast(primary,k) for k in keys}
    q={k:contrast(extra,k) for k in keys}
    assert abs(p["I_author"]["F_equal_variance"]-.80)<.01
    assert math.isclose(p["VP"]["co_mean"],.4048130557842988,abs_tol=1e-9)
    assert math.isclose(p["VP"]["mono_mean"],.4798378290340426,abs_tol=1e-9)
    return {"source":{"doi":"10.1038/s41396-020-00755-3","repository":SOURCE_REPO,
            "commit":SOURCE_COMMIT,"path":SOURCE_PATH,"git_blob_sha1":SOURCE_BLOB,
            "bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()},
        "n_rows":len(d),"endpoint_rows":len(z),"substrates":subs,
        "source_expected_48_evolved_clone_ids":48,
        "all_source_evolved_clone_ids":sorted(all_ids),
        "endpoint_evolved_clone_ids":sorted(endpoint_ids),
        "expected_evolved_ids_absent_at_endpoint":sorted(set(map(str,range(1,49)))-endpoint_ids),
        "author_removed_clone_ids":["33","45"],
        "population_values":primary,"primary":p,
        "including_author_excluded_clones_fixed_substrates":q,
        "notes":["Source authors' actual R code uses m=number of unordered clone pairs in I and R denominators.",
            "I_author=mean(sd_i*sd_j*(1-r_ij))/(m-1), R_author=mean((sd_i-sd_j)^2)*(m-1)/2.",
            "Pair-mean quantities are sample-size weighting sensitivity, not an assertion of the unique theoretically correct decomposition.",
            "One ancestral stock (five assay clones) is descriptive, not replicated ancestral populations.",
            "OD on Biolog plates is not fitness or growth in soil. Average OD can change while relative resource preferences remain similar.",
            "Endpoint and author exclusions inspected before code re-execution; not a preregistered discovery analysis."]}

def rom(name,kind,co,mono,vc,vm,n_co,n_mono):
    assert min(co,mono)>0 and min(vc,vm)>=0
    y=math.log(co/mono); v=vc/co**2+vm/mono**2
    assert v>0
    return {"programme":name,"outcome_family":kind,"co_mean":co,"mono_mean":mono,
            "co_units":n_co,"mono_units":n_mono,"lnRR":y,"variance_delta":v,
            "lnRR_second_order_bias_sensitivity":y+.5*(vc/co**2-vm/mono**2),
            "CI95_normal":[y-1.96*math.sqrt(v),y+1.96*math.sqrt(v)],
            "percent_change":100*math.expm1(y)}

def pool(rows,key="lnRR"):
    # Descriptive inverse-variance synthesis of this purposive finite set;
    # restricted-likelihood tau2 and modified HK small-k interval.
    y=np.array([r[key] for r in rows]); v=np.array([r["variance_delta"] for r in rows])
    k=len(y); assert k>=2
    def fit(tau):
        w=1/(v+tau); mu=float(np.dot(w,y)/sum(w)); Q=float(np.dot(w,(y-mu)**2))
        nll=float(.5*(np.log(v+tau).sum()+math.log(sum(w))+Q))
        return mu,Q,float(sum(w)),nll
    mx=max(1.,100*(float(np.var(y,ddof=1))+float(max(v))))
    opt=optimize.minimize_scalar(lambda t:fit(t)[3],bounds=(0,mx),method="bounded",options={"xatol":1e-12})
    assert opt.success
    tau=float(opt.x) if fit(float(opt.x))[3]<fit(0)[3]-1e-10 else 0.
    mu,Q,w,_=fit(tau)
    se=math.sqrt(1/w); hk_se=se*math.sqrt(max(1.,Q/(k-1)))
    a=float(stats.t.ppf(.975,k-1))*hk_se
    common,q,w0,_=fit(0); z=1.96/math.sqrt(w0)
    return {"k":k,"tau2_REML":tau,"mean_REML":mu,"CI95_normal":[mu-1.96*se,mu+1.96*se],
        "CI95_modified_Hartung_Knapp":[mu-a,mu+a],"mKH_se":hk_se,
        "common_effect_mean_assumption_only":common,"common_effect_CI95_normal":[common-z,common+z],
        "Q_common_effect":q,"Q_p_descriptive":float(stats.chi2.sf(q,k-1)),
        "I2_descriptive":max(0.,(q-(k-1))/q) if q>0 else 0.,
        "equal_programme_mean":float(y.mean()),"percent_change_REML":100*math.expm1(mu)}

def synth(p):
    d=pd.read_csv(io.BytesIO(fetch("chu_data")),sep="\t")
    d=d.loc[d.Transfer==3].copy()
    assert len(d)==96 and d.ID.nunique()==96 and d.Group.nunique()==16
    counts=d[["no.SM","no.WS","no.FZ"]].to_numpy(float)
    c=chu_fixed(unbiased(simpson(counts),counts.sum(axis=1)),d)
    h=howells_contrast(howells()["Pf_population_derived_metrics"],"unbiased","endpoint")
    a=c["variance_components"]; b=h["variance_components"]
    assert len(a)==16 and len(b)==2
    p0=p["primary"]["VP"]
    rows=[rom("Chu2021","morphotype_Gini_Simpson_corrected",c["co_equal_composition_mean"],c["mono_mean"],sum(x[0] for x in a[1:]),a[0][0],90,6),
        rom("Howells2025_Pf","morphotype_Gini_Simpson_corrected",h["co_mean"],h["mono_mean"],b[0][0],b[1][0],5,4),
        rom("Padfield2020","resource_profile_mean_pairwise_Euclidean",p0["co_mean"],p0["mono_mean"],p0["variance_co_mean"],p0["variance_mono_mean"],6,6)]
    return {"study_effects":rows,
        "morphology_only_targeted_k2":pool(rows[:2]),
        "broad_operational_divergence_k3_exploratory":pool(rows),
        "second_order_bias_sensitivity_k3":pool(rows,"lnRR_second_order_bias_sensitivity"),
        "leave_one_programme_out_broad_sensitivity":{r["programme"]:pool([z for z in rows if z is not r]) for r in rows},
        "scope":["Study-specific relative change in within-population phenotypic divergence, not one identical measurement.",
            "Same focal strain context; partner exposure, time, and morphological category resolution differ.",
            "Padfield VP is functional-profile distance, not morphological Simpson and not proof of specialist architecture.",
            "Morphology-only k=2 is the directly matched outcome family; k=3 is a separately labelled cross-metric sensitivity.",
            "These three studies were purposively identified after some outcomes were known. Neither systematic search nor population-of-studies inference.",
            "Sampling variances are first-order delta approximations; small n (4–6 control populations), low k and nonidentical treatments limit both common- and random-effects interpretations.",
            "No claim of mean ecological effect, meta-regression, causal ancestral trade-off release, or proof of specialization."]}

if __name__=="__main__":
    p=padfield()
    s=synth(p)
    out={"analysis":"V11 original cell Padfield and pilot log-ratio synthesis","padfield":p,"pilot_synthesis":s}
    OUT.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(OUT.read_text())
