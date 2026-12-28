"""Read-only public Figshare retrieval. Validate DOI, size, MD5; no raw uploads."""
import hashlib, json, csv, io, urllib.request, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
OUT=Path("chapter2_source_intake_receipt.json")
MAX_BYTES=25_000_000
def fetch(url,limit=MAX_BYTES):
    req=urllib.request.Request(url,headers={"User-Agent":"BITA public source reproducibility audit/1.0"})
    with urllib.request.urlopen(req,timeout=35) as r:
        b=r.read(limit+1)
    if len(b)>limit: raise ValueError("file exceeds receipt limit")
    return b
def inspect_file(b,name):
    if name.lower().endswith(".xlsx"):
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            root=ET.fromstring(z.read("xl/workbook.xml"))
            ns={"m":"http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            sheets=[s.attrib["name"] for s in root.findall("m:sheets/m:sheet",ns)]
            return {"format":"xlsx","sheet_names":sheets,"sheet_count":len(sheets)}
    if name.lower().endswith((".csv",".tsv")):
        reader=csv.reader(io.StringIO(b.decode("utf-8-sig")),delimiter="\t" if name.lower().endswith(".tsv") else ",")
        return {"format":"delimited","headers":next(reader,[]),"row_count":sum(1 for _ in reader)}
    if zipfile.is_zipfile(io.BytesIO(b)):
        with zipfile.ZipFile(io.BytesIO(b)) as z: return {"format":"zip","members":z.namelist()[:100]}
    return {"format":"unparsed","reason":"binary schema requires source-specific parser"}
def audit(article_id):
    doi="10.6084/m9.figshare."+str(article_id)
    record=json.loads(fetch("https://api.figshare.com/v2/articles/"+str(article_id),1_000_000))
    if record.get("id")!=article_id or not (record.get("doi","")==doi or record.get("doi","").startswith(doi+".v")):
        raise ValueError("article identifier or DOI mismatch")
    out={"id":article_id,"doi":record["doi"],"title":record.get("title"),"version":record.get("version"),"files":[]}
    for f in record.get("files",[]):
        if not f.get("id") or f.get("size",0)>MAX_BYTES: raise ValueError("unsupported file size/id")
        b=fetch("https://api.figshare.com/v2/file/download/"+str(f["id"]))
        md5=hashlib.md5(b).hexdigest()
        expected=f.get("computed_md5") or f.get("supplied_md5")
        if not expected or md5.lower()!=expected.lower() or len(b)!=f["size"]:
            raise ValueError("source checksum or size mismatch")
        out["files"].append({"id":f["id"],"name":f["name"],"bytes":len(b),"md5":md5,"sha256":hashlib.sha256(b).hexdigest(),"schema":inspect_file(b,f["name"])})
    if not out["files"]: raise ValueError("no files")
    return out
if __name__=="__main__":
    rows=[]
    for i in (14471229,28340420):
        try: rows.append({"status":"verified_bytes_schema_only",**audit(i)})
        except Exception as e: rows.append({"id":i,"status":"not_retrieved_or_not_verified","error":str(e)})
    OUT.write_text(json.dumps(rows,indent=2)+"\n")
    print(OUT.read_text())
    if any(r["status"]!="verified_bytes_schema_only" for r in rows): raise SystemExit(1)
