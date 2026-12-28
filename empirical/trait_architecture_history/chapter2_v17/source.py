import fitz, requests, hashlib,collections,base64,zlib,json
u='https://media.springernature.com/original/springer-static/esm/art%3A10.1186%2Fs12862-016-0733-x/MediaObjects/12862_2016_733_MOESM3_ESM.pdf'
r=requests.get(u,timeout=35)
if not r.content.startswith(b'%PDF'):
    print(r.status_code)
    a=requests.get('https://api.figshare.com/v2/articles?resource_doi=10.1186/s12862-016-0733-x').json()
    print([(x['id'],x['title'][:35]) for x in a])
    b=next(x for x in a if 'file 3' in x['title'].lower())
    r=requests.get(requests.get(b['url']).json()['files'][0]['download_url'])
assert hashlib.sha256(r.content).hexdigest()=='09a2dd4f830fb457dde5decbf41ae1eef3560b22a5b61f06e637887e43767c2d'
doc=fitz.open(stream=r.content,filetype='pdf')
doc[0].get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save('page.png')
