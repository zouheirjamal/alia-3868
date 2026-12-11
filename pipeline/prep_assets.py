"""Slim the downloaded Poly Haven glTF assets for the web: 512 px JPG/PNG textures, base colour (+ normal for seating) only."""
import json, os, sys
from PIL import Image
SRC='/home/user/alia/assets/ph/'; DST='/home/user/alia/assets/prep/'
KEEP_NORMAL={'mid_century_lounge_chair','modern_arm_chair_01','dining_chair_02','Ottoman_01','bar_chair_round_01','modern_wooden_cabinet'}
ROUGH={'coffee_table_round_01':0.25,'mid_century_lounge_chair':0.45,'modern_arm_chair_01':0.45,'dining_chair_02':0.5,'Ottoman_01':0.45,'ceramic_vase_01':0.3,'ceramic_vase_03':0.3}
SIZE=512
for aid in sorted(os.listdir(SRC)):
    if not os.path.exists(SRC+aid+'/ok'): continue
    j=json.load(open(SRC+aid+'/'+aid+'.gltf')); os.makedirs(DST+aid,exist_ok=True)
    used=set()
    for m in j.get('materials',[]):
        pbr=m.setdefault('pbrMetallicRoughness',{})
        pbr.pop('metallicRoughnessTexture',None); m.pop('occlusionTexture',None); m.pop('extensions',None)
        pbr['roughnessFactor']=ROUGH.get(aid,0.65); pbr['metallicFactor']=0.0
        if aid not in KEEP_NORMAL: m.pop('normalTexture',None)
        for t in (pbr.get('baseColorTexture'),m.get('normalTexture')):
            if t: used.add(j['textures'][t['index']]['source'])
    for i,im in enumerate(j.get('images',[])):
        if i not in used: im['uri']='unused.png'; continue
        img=Image.open(SRC+aid+'/'+im['uri']); img.thumbnail((SIZE,SIZE),Image.LANCZOS)
        base=os.path.splitext(os.path.basename(im['uri']))[0]
        alpha=img.mode in('RGBA','LA') and img.getchannel('A').getextrema()[0]<250
        if alpha: name=base+'.png'; img.save(DST+aid+'/'+name,optimize=True); im['mimeType']='image/png'
        else: name=base+'.jpg'; img.convert('RGB').save(DST+aid+'/'+name,quality=82); im['mimeType']='image/jpeg'
        im['uri']=name
    Image.new('RGB',(2,2),(128,128,128)).save(DST+aid+'/unused.png')
    for b in j['buffers']:
        data=open(SRC+aid+'/'+b['uri'],'rb').read(); open(DST+aid+'/'+os.path.basename(b['uri']),'wb').write(data); b['uri']=os.path.basename(b['uri'])
    json.dump(j,open(DST+aid+'/'+aid+'.gltf','w'))
    print(aid,sum(os.path.getsize(DST+aid+'/'+f) for f in os.listdir(DST+aid) if f.endswith(('.jpg','.png')))//1024,'KB tex',[m.get('alphaMode') for m in j['materials']])
