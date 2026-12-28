from v17 import *
from PIL import Image
from itertools import product
im=np.array(Image.open('page.png').convert('RGB'),float)
assert im.shape==(681,953,3)
time=[6.5,11,18,20,30,40,50]
def curve(col,base,method):
    x=[83,303,524,744][col]
    a=im[base-46:base+3,x:x+184]
    w=np.maximum(0,a[:,:,0 if col%2==0 else 2]-a[:,:,1]-20)
    y=np.arange(46,-3,-1)
    ok=w.max(0)>0
    assert sum(ok)>160
    if method=='peak': v=y[w.argmax(0)]
    else:v=y@(w**2)/np.maximum((w**2).sum(0),1)
    return np.maximum(0,np.interp(np.arange(184),np.where(ok)[0],v[ok]))*([.4,.4,.1,.1][col]/44)
res={}
for method,resource,metric in product(['weighted','peak'],['glucose','acetate'],['mean','end']):
    mat=np.array([[curve(j,bb,method) for j in ([0,1] if resource=='glucose' else [2,3])] for bb in [171,225,279,333,387,441,495]])
    r=pd.DataFrame((mat if metric=='mean' else mat[:,:,-8:]).mean(2),index=time,columns=['S','L'])
    r['min']=r.min(axis=1)
    r['gap']=abs(r.S-r.L)
    low=r.iloc[0,:2].idxmin()
    r['minor']=freq.loc[time]
    key='_'.join([method,resource,metric])
    res[key]=dict(low=low,rows=r.reset_index().to_dict('records'),metrics={k:stats(r.minor,r[k]) for k in ['S','L','min','gap']})
    res[key]['checks']={k:[stats(freq.rolling(3,center=True,min_periods=2).mean().loc[time],r[k])['change'],float(spearmanr(np.diff(r.minor)/np.diff(time),np.diff(r[k])/np.diff(time)).statistic)] for k in ['S','L','min','gap']}
    print(key,low,[round(q['change'],3) for q in res[key]['metrics'].values()])
    if method=='weighted' and metric=='mean':print(r.round(4))
Path('curves.json').write_text(json.dumps(res,indent=2,allow_nan=False)+'\n')
