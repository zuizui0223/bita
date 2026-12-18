"""V9: read-only, public Dryad intake; validate source identity before parsing.

Do not authenticate, bypass access restrictions, or execute downloaded content.
All reported statistics are derived or source schema; no original datasets are committed.
"""
import hashlib, io, json, re, zipfile
from pathlib import Path
from urllib.parse import quote,urljoin,urlparse
import requests
import pandas as pd

BASE="https://datadryad.org"
LIMIT=20_000_000
TARGETS=[
 {"id":"BAILEY2013","doi":"10.5061/dryad.bb2p8","article":"10.1098/rspb.2013.1253","title_anchor":"competition both drives and impedes diversification","expected_file":"fitness,density&diversity.xls"},
 {"id":"ZHANG2012","doi":"10.5061/dryad.577t4d00","article":"10.1111/j.1558-5646.2011.01559.x","title_anchor":"the effect of a competitor on a model adaptive radiation","expected_file":"Zhang_et_al_Evol_data.xls"},
 {"id":"TAN2016","doi":"10.5061/dryad.7nf43","article":"10.1098/rspb.2016.0241","title_anchor":"phylogenetic context determines the role of competition in adaptive radiation","expected_file":None},
]
OUT=Path("chapter2_dryad_v9_receipt.json")
S=requests.Session()
S.headers.update({"User-Agent":"BITA research source verification (public data read-only)"})
def get(url,log,kind):
    try:
        with S.get(url,timeout=(12,35),stream=True) as r:
            info={"kind":kind,"url":url,"status":r.status_code,"content_type":r.headers.get("content-type"),"final_host":urlparse(r.url).hostname}
            log.append(info)
            if r.status_code!=200: return None
            b=bytearray()
            for chunk in r.iter_content(65536):
                b.extend(chunk)
                if len(b)>LIMIT: raise ValueError("response exceeds bound")
            info["bytes"]=len(b)
            return bytes(b)
    except Exception as e:
        log.append({"kind":kind,"url":url,"error":str(e)[:350]})
        return None
def getj(url,log,kind):
    b=get(url,log,kind)
    if b is None:return None
    try:return json.loads(b)
    except (ValueError,UnicodeError):return None
def links(x,k):
    v=x.get("_links",{}).get(k,{})
    if isinstance(v,dict):return v.get("href")
    return None
def file_id(x):
    for k in ("fileId","id"):
        if str(x.get(k,"")).isdigit():return int(x[k])
    for k in ("self","stash:download"):
        s=links(x,k) or ""
        m=re.search(r"/files/(\d+)(?:/|$|\?)",s)
        if m:return int(m[1])
    return None
def check_bytes(b,f):
    size=f.get("size") or f.get("sizeInBytes")
    if size is None or int(size)!=len(b):raise ValueError("metadata size mismatch or missing")
    d=f.get("digest") or f.get("checksum")
    if isinstance(d,dict):d=d.get("value") or d.get("checksum")
    t=str(f.get("digestType") or f.get("checksumType") or "").lower().replace("-","")
    if not t and isinstance(d,str):
        t={32:"md5",40:"sha1",64:"sha256",128:"sha512"}.get(len(d),"")
    if not d or t not in ("md5","sha1","sha256","sha512"):raise ValueError("no comparable archive digest")
    if hashlib.new(t,b).hexdigest().lower()!=str(d).lower():raise ValueError("archive digest mismatch")
    return {"bytes":len(b),"archive_digest_type":t,"archive_digest":d,"sha256":hashlib.sha256(b).hexdigest()}
def describe(b,name):
    if name.lower().endswith((".xls",".xlsx")):
        if name.lower().endswith(".xls") and not b.startswith(bytes.fromhex("d0cf11e0a1b11ae1")):raise ValueError("not OLE XLS")
        if name.lower().endswith(".xlsx") and not zipfile.is_zipfile(io.BytesIO(b)):raise ValueError("not XLSX")
        xl=pd.ExcelFile(io.BytesIO(b),engine="xlrd" if name.lower().endswith(".xls") else "openpyxl")
        sheets=[]
        for s in xl.sheet_names:
            df=xl.parse(s,header=None)
            # Header/layout inspection, not whole data replication.
            top=[]
            for i,row in df.iloc[:12,:30].iterrows():
                cells=[]
                for j,v in row.items():
                    if pd.isna(v):continue
                    if hasattr(v,"item"):v=v.item()
                    if not isinstance(v,(str,float,int,bool)):v=str(v)
                    if isinstance(v,str):v=v[:300]
                    cells.append([int(j)+1,v])
                top.append({"row":int(i)+1,"cells":cells})
            sheets.append({"sheet":s,"rows":len(df),"cols":len(df.columns),"top":top})
        return {"format":"spreadsheet","sheets":sheets}
    if name.lower().endswith((".csv",".tsv",".txt")):
        text=b.decode("utf-8-sig",errors="replace")
        return {"format":"text","lines":len(text.splitlines()),"first_lines":[s[:500] for s in text.splitlines()[:10]]}
    return {"format":"not_parsed"}
def safe_link(href):
    u=urljoin(BASE,href)
    if urlparse(u).scheme!="https" or urlparse(u).hostname!="datadryad.org":
        raise ValueError("not a Dryad HTTPS source")
    return u
def audit(target):
    log=[]; out={"target":target,"requests":log,"files":[]}
    path="/api/v2/datasets/"+quote("doi:"+target["doi"],safe="")
    meta=getj(BASE+path,log,"dataset_metadata")
    if not isinstance(meta,dict):
        out["status"]="metadata_unavailable";return out
    title=str(meta.get("title",""))
    ident=str(meta.get("identifier","")).lower()
    if target["doi"].lower() not in ident or target["title_anchor"] not in title.lower():
        out.update(status="dataset_identity_mismatch",title=title,identifier=ident);return out
    out["dataset_title"]=title;out["identifier"]=ident
    out["version_number"]=meta.get("versionNumber")
    href=links(meta,"stash:version") or links(meta,"stash:versions")
    files_href=links(meta,"stash:files")
    if not files_href:
        if href:
            vm=getj(safe_link(href),log,"version_metadata")
            if isinstance(vm,dict):
                if "_embedded" in vm:
                    vs=vm["_embedded"].get("stash:versions",[])
                    if vs:vm=vs[0]
                files_href=links(vm,"stash:files")
                if not files_href:
                    vh=links(vm,"self")
                    if vh:files_href=vh.rstrip("/")+"/files"
        if not files_href:
            vh=links(meta,"stash:version")
            if vh:files_href=vh.rstrip("/")+"/files"
    if not files_href:
        out["status"]="file_list_link_unresolved";out["metadata_links"]=meta.get("_links",{});return out
    fm=getj(safe_link(files_href),log,"file_metadata")
    if not isinstance(fm,dict):
        out["status"]="file_list_unavailable";return out
    fs=fm.get("_embedded",{}).get("stash:files",[])
    if not fs:
        out["status"]="empty_file_list";out["file_listing_keys"]=list(fm);return out
    for f in fs:
        name=str(f.get("path") or f.get("name") or f.get("filename") or "")
        fid=file_id(f)
        row={"name":name,"id":fid,"metadata":{k:f.get(k) for k in ("size","sizeInBytes","digest","digestType","checksum","checksumType","path")}}
        out["files"].append(row)
        if target["expected_file"] and name.rsplit("/",1)[-1]!=target["expected_file"]:
            row["status"]="not_target_file";continue
        if not fid:row["status"]="file_id_unresolved";continue
        if not name.lower().endswith((".xls",".xlsx",".csv",".tsv",".txt")):
            row["status"]="not_tabular";continue
        # Official public dataset web page and file download endpoints only.
        # An authorization failure on the API is recorded; public web download
        # is a separate published access route, not an auth bypass.
        urls=[]
        h=links(f,"stash:download")
        if h:urls.append(("documented_api_file_download",safe_link(h)))
        else:urls.append(("documented_api_file_download",BASE+f"/api/v2/files/{fid}/download"))
        urls.append(("public_file_download",BASE+f"/stash/downloads/file_stream/{fid}"))
        b=None
        for kind,u in urls:
            raw=get(u,log,kind)
            if raw is None:continue
            try:
                check=check_bytes(raw,f)
                schema=describe(raw,name)
                row.update(status="verified_original_tabular_bytes",**check,schema=schema,route=kind)
                b=raw;break
            except Exception as ex:
                log.append({"kind":kind+"_validation","error":str(ex)})
        if b is None:row["status"]="not_retrieved_or_not_verified"
    verified=[f for f in out["files"] if f["status"]=="verified_original_tabular_bytes"]
    out["status"]="verified_original_tabular_bytes" if verified else "no_verified_original_file"
    return out
def main():
    rows=[]
    for target in TARGETS:
        try: rows.append(audit(target))
        except Exception as e:rows.append({"target":target,"status":"intake_error","error":str(e)[:500]})
    out={"scope":"public source access and schema only; no fitted model, effect estimate, or independent programme admitted","datasets":rows,
         "verified_datasets":sum(r["status"]=="verified_original_tabular_bytes" for r in rows)}
    OUT.write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(OUT.read_text())
    if not out["verified_datasets"]:raise SystemExit(1)
if __name__=="__main__":main()
