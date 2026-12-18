"""Pinned original public data: structural inspection and fail-closed Chu model recovery.

Source data and author code are downloaded read-only; author code is never executed.
The output is derived schema/model results, not a redistributable raw data copy.
"""
import hashlib, io, itertools, json, re, urllib.request, warnings
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from openpyxl import load_workbook

SOURCES = {
    "chu_data": (27693381,24944,"25797df7f80c7d55dda6c727f8b445cee931ca3bd56c661399a45e103c87ff93"),
    "chu_code": (27693384,18066,"f82de1298e7b686f7359601e5b2c539db81e5afdeced1b50e93d5cff6d349e25"),
    "howells": (52114274,104373,"48f769eb2b49fb02e5a468a0c991d70557848fb79b99629cbd5683233bfbb328"),
}
OUT = Path("chapter2_original_data_v6.json")
def fetch(key):
    file_id,size,sha = SOURCES[key]
    req = urllib.request.Request(f"https://api.figshare.com/v2/file/download/{file_id}",headers={"User-Agent":"BITA original-data replication"})
    with urllib.request.urlopen(req,timeout=40) as r: b = r.read(size+1)
    if len(b)!=size or hashlib.sha256(b).hexdigest()!=sha:
        raise ValueError(f"source identity mismatch: {key}")
    return b
def native(v):
    if pd.isna(v): return None
    if isinstance(v,(np.integer,np.floating)): return v.item()
    if isinstance(v,(int,float,str,bool)) or v is None: return v
    return str(v)
def column_info(df):
    result=[]
    for c in df.columns:
        s=df[c].dropna()
        num=pd.to_numeric(s,errors="coerce")
        info={"name":str(c),"n_nonmissing":int(s.size),"n_unique":int(s.nunique())}
        if len(s) and num.notna().all():
            info.update({"min":float(num.min()),"max":float(num.max())})
        if s.nunique()<=20: info["levels"]=[native(v) for v in s.unique()]
        result.append(info)
    return result
def parse_chu(b):
    text=b.decode("utf-8-sig")
    errors=[]; candidates=[]
    for sep in ("\t",",",";",r"\s+"):
        try:
            df=pd.read_csv(io.StringIO(text),sep=sep,engine="python")
            if 4<=len(df.columns)<=150 and len(df)>=96:
                candidates.append((len(df.columns),sep,df))
        except Exception as e: errors.append(str(e)[:150])
    if not candidates: raise ValueError(f"unrecognized Chu table: {errors}")
    candidates.sort(key=lambda x:x[0],reverse=True)
    _,sep,df=candidates[0]
    if len(set(df.columns))!=len(df.columns): raise ValueError("duplicate headers")
    return sep,df
def ols(y,cols):
    X=np.column_stack([np.ones(len(y))]+[np.asarray(c,dtype=float) for c in cols])
    beta,_,rank,_=np.linalg.lstsq(X,y,rcond=None)
    if rank!=X.shape[1]: return None
    res=y-X@beta
    rss=float(res@res); tss=float((y-y.mean())@(y-y.mean()))
    if tss<=0 or rss<=0: return None
    df=len(y)-X.shape[1]
    sigma=rss/df
    se=np.sqrt(np.diag(np.linalg.inv(X.T@X))*sigma)
    return dict(rss=rss,tss=tss,r2=1-rss/tss,df=df,beta=beta.tolist(),se=se.tolist(),
                p=[float(2*stats.t.sf(abs(t),df)) for t in beta/se])
def f_add(small,big):
    return (small["rss"]-big["rss"])/(big["rss"]/big["df"])
def numeric(s): return pd.to_numeric(s,errors="coerce").to_numpy(float)
def slices(df):
    if len(df)==96: yield ("all_96_rows",df)
    # Restrict slices to a repeated-time variable named as such; no arbitrary outcome-based slicing.
    for c in df.columns:
        if re.search(r"(^t$|week|time|transfer|day|round|generation)",str(c),re.I):
            vals=df[c].dropna().unique()
            if len(vals)>20: continue
            for v in vals:
                s=df.loc[df[c]==v]
                if len(s)==96: yield (f"{c}={v}",s)
def vector_candidates(df):
    # Direct binary and richness columns; combination strings only if all values are valid A/O/S/V/P/N tokens.
    rich=[]; och=[]; ys=[]
    for c in df.columns:
        s=df[c]; a=numeric(s); name=str(c)
        if np.isfinite(a).all():
            u=np.unique(a)
            if len(u)>2 and len(u)<=5 and np.all(u==np.round(u)) and 0<=min(u)<=1 and max(u)<=5:
                rich.append((name,a))
            if len(u)==2 and set(u)=={0,1}: och.append((name,a))
            if len(u)>5 and np.min(a)>=0 and np.max(a)<=1.00001: ys.append((name,a))
        if s.notna().all() and s.dtype==object:
            u=s.astype(str).str.strip().str.upper()
            if u.str.fullmatch(r"[PAOSVN]+").all() and u.nunique()==16:
                strings=u.tolist()
                rich.append((name+":competitor_count",np.array([sum(k in v for k in "AOSV") for v in strings],float)))
                och.append((name+":O_presence",np.array(["O" in v for v in strings],float)))
    # Candidate Simpson index from three explicitly named nonnegative morph-count columns.
    norm={re.sub(r"[^a-z0-9]","",str(c).lower()):c for c in df.columns}
    for aliases in [("sm","ws","fs"),("smooth","wrinkly","fuzzy"),("nsm","nws","nfs"),("smcount","wscount","fscount")]:
        if all(k in norm for k in aliases):
            ar=np.column_stack([numeric(df[norm[k]]) for k in aliases])
            if np.isfinite(ar).all() and (ar>=0).all() and (ar.sum(axis=1)>0).all():
                p=ar/ar.sum(axis=1)[:,None]
                ys.append(("+".join(aliases)+":Gini-Simpson",1-(p*p).sum(axis=1)))
    return rich,och,ys
def fingerprint(a):
    a=np.asarray(a,float)
    return hashlib.sha256(np.round(a,10).tobytes()).hexdigest()
def recover_chu(df):
    # Reproduction is admitted only if all three published F anchors match,
    # and the full factorial sample size/count balance is verified.
    # Candidate discovery is an explicitly post-source replication, not a new hypothesis test.
    matches=[]; diagnostic=[]
    for label,s in slices(df):
        rich,och,ys=vector_candidates(s)
        diagnostic.append({"slice":label,"richness_candidates":[n for n,_ in rich],"binary_candidates":[n for n,_ in och],"outcome_candidates":[n for n,_ in ys]})
        for (rn,r),(on,o),(yn,y) in itertools.product(rich,och,ys):
            if len(np.unique(r))!=5 or np.sum(o)!=48: continue
            if sorted(np.unique(r,return_counts=True)[1].tolist())!=[6,6,24,24,36]: continue
            if np.std(y)==0: continue
            base=ols(y,[]); a=ols(y,[r]); b=ols(y,[o]); j=ols(y,[o,r])
            if any(v is None for v in (base,a,b,j)): continue
            Fs=[f_add(base,a), (base["rss"]-b["rss"])/(j["rss"]/j["df"]), f_add(b,j)]
            if max(abs(x-z) for x,z in zip(Fs,[10.204,31.898,.620]))>0.001: continue
            if a["beta"][1]<=0 or b["beta"][1]<=0: continue
            matches.append({"slice":label,"richness":rn,"identity":on,"response":yn,"anchors":Fs,
                            "r2_richness":a["r2"],"r2_identity":b["r2"],"r2_joint":j["r2"],
                            "unique_identity":j["r2"]-a["r2"],"unique_richness":j["r2"]-b["r2"],
                            "identity_after_richness_F":f_add(a,j),"joint_coefficients":j["beta"],
                            "joint_se":j["se"],"joint_p":j["p"],
                            "data_vector_fingerprints":[fingerprint(r-r.min()),fingerprint(o),fingerprint(y)],
                            "observed_n":len(y)})
    # Multiple aliases of identical vectors are fine; distinct candidate fits require human review.
    unique={tuple(m["data_vector_fingerprints"]):m for m in matches}
    return {"status":"numerical_anchor_reproduced_schema_adjudication_pending" if len(unique)==1 else "schema_or_anchor_unresolved",
            "candidate_diagnostics":diagnostic,"matched_aliases":matches[:20],"distinct_matching_vectors":len(unique),
            "effect_pool_eligible":False,
            "note":"Column identity, distinct founding-population IDs, and source R formula must still be adjudicated; F anchors alone do not establish them."}
def howells_schema(b):
    wb=load_workbook(io.BytesIO(b),read_only=True,data_only=True)
    result=[]
    for ws in wb:
        # Record header/layout only, not the whole spreadsheet.
        top=[]
        for i,row in enumerate(ws.iter_rows(min_row=1,max_row=min(ws.max_row,14),max_col=min(ws.max_column,32),values_only=True),1):
            top.append({"row":i,"cells":[[j+1,native(v)] for j,v in enumerate(row) if v is not None]})
        result.append({"sheet":ws.title,"rows":ws.max_row,"cols":ws.max_column,"top_rows":top})
    wb.close()
    return result
def main():
    out={"source_identity":SOURCES,"source_grade":"verified original public files", "no_meta_pool":True}
    b=fetch("chu_data"); code=fetch("chu_code"); h=fetch("howells")
    sep,df=parse_chu(b)
    out["chu_table"]={"separator":sep,"rows":len(df),"columns":column_info(df)}
    # Inspect relevant model formulas and column names, never execute author code.
    lines=code.decode("utf-8-sig",errors="replace").splitlines()
    idx=set()
    for i,line in enumerate(lines):
        if re.search(r"read[._](table|csv|delim)|diversity\s*\(|simpson|anova\s*\(|\blm\s*\(",line,re.I):
            idx.update(range(max(0,i-1),min(len(lines),i+2)))
    out["chu_author_model_lines"]=[{"line":i+1,"text":lines[i][:500]} for i in sorted(idx)[:110]]
    out["chu_recovery"]=recover_chu(df)
    out["howells_layout"]=howells_schema(h)
    OUT.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    # Print compact structured JSON so an independent reader can inspect the receipt.
    print(OUT.read_text())
if __name__=="__main__":
    main()
