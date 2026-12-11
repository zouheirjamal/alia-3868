"""Download CC0 furniture models (glTF, 1k textures) from Poly Haven into assets/ph/<id>/. usage: fetch_assets.py id [id...]"""
import json, os, sys, urllib.request
ROOT='/home/user/alia/assets/ph/'
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'asset-fetch'}),timeout=60).read()
for aid in sys.argv[1:]:
    d=ROOT+aid+'/'
    if os.path.exists(d+'ok'): continue
    f=json.loads(get('https://api.polyhaven.com/files/'+aid))['gltf']['1k']['gltf']
    os.makedirs(d,exist_ok=True); open(d+aid+'.gltf','wb').write(get(f['url']))
    for rel,inc in f.get('include',{}).items():
        os.makedirs(os.path.dirname(d+rel),exist_ok=True); open(d+rel,'wb').write(get(inc['url']))
    open(d+'ok','w').write('1'); print(aid,'ok',sum(os.path.getsize(os.path.join(p,x)) for p,_,fs in os.walk(d) for x in fs)//1024,'KB')
