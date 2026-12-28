import fitz, requests, hashlib,collections,base64,zlib,json
u='https://media.springernature.com/original/springer-static/esm/art%3A10.1186%2Fs12862-016-0733-x/MediaObjects/12862_2016_733_MOESM3_ESM.pdf'
r=requests.get(u,timeout=35)
if not r.content.startswith(b'%PDF'):
    print(r.status_code)
    a=requests.get('https://api.figshare.com/v2/articles?resource_doi=10.1186/s12862-016-0733-x').json()
    print([(x['id'],x['title'][:35]) for x in a])
    b=next(x for x in a if 'file 3' in x['title'].lower())
    r=requests.get(requests.get(b['url']).json()['files'][0]['download_url'])
print(hashlib.sha256(r.content).hexdigest())
doc=fitz.open(stream=r.content,filetype='pdf')
for p in doc:
    d=p.get_drawings()
    print(p.rect,len(d),p.get_images()[:2],p.get_text()[:450],collections.Counter(str(x['color']) for x in d).most_common(6))
    print([(str(x['rect']),len(x['items'])) for x in d if len(x['items'])>40][:5])
    pix=p.get_pixmap(matrix=fitz.Matrix(1.6,1.6))
    s=base64.b64encode(pix.tobytes('png')).decode()
    for i in range(0,len(s),7000):print('PAGE',p.number,s[i:i+7000])
