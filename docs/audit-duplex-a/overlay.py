import json, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Polygon, MultiPoint
from shapely.ops import unary_union
inv=json.load(open('inventory.json')); R=inv['regions']; AL=json.load(open('align.json'))
src=open('/home/user/alia/web/pipeline/build_duplex_a.py').read().split('\n')
def geom(k): return unary_union([Polygon(q['outer'],q['holes']).buffer(0) for q in R[k]])
SKIP={'Light_Emit','Curtain','Frame','Relief','Metal','Rug','Rug_Pink','Rug_Burgundy','Art','Screen','Black','Panel_Oak','Bronze'}
def groups(level):
    zlo,zhi=(-0.1,3.0) if level=='ground' else (3.3,6.0)
    g={}
    for r in inv['rec']:
        if r['obj']!='IntFurn' or r['mat'] in SKIP or not(zlo<=r['z0']<zhi) or r['z1']-r['z0']>3.2 and r['mat']=='Wall': continue
        if r['kind']=='extrude' and r['mat']=='Wall' and r['line'] and 'edge' in src[r['line']-1]: continue
        g.setdefault(r['line'],[]).append(Polygon(r['poly']).buffer(0))
    return {k:unary_union(v) for k,v in g.items()}
def draw(level,marks=()):
    A=AL[level]; im=Image.open(A['img']).convert('L').convert('RGB'); im=Image.blend(im,Image.new('RGB',im.size,'white'),0.45); d=ImageDraw.Draw(im)
    T=lambda x,y:(A['ox']+A['s']*x, A['oy']-A['s']*y)
    def outline(g,col,w=2):
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type!='Polygon': continue
            d.line([T(*c) for c in q.exterior.coords],fill=col,width=w)
            for h in q.interiors: d.line([T(*c) for c in h.coords],fill=col,width=w)
    k='G' if level=='ground' else 'M'
    outline(geom('walls'+k),(220,0,0),2); outline(geom('hdr'+k),(230,120,0),2); outline(geom('std'+k),(200,0,200),3); outline(geom('full'+k),(200,0,200),3)
    if level=='ground': outline(geom('GARDEN'),(0,140,0),2); outline(geom('YARD'),(0,140,0),2); outline(geom('STAIR'),(0,160,160),2)
    else: outline(geom('void'),(0,160,160),3); outline(geom('STAIR'),(0,160,160),2)
    for ln,g in groups(level).items():
        hull=g if g.geom_type=='Polygon' else g.convex_hull if g.convex_hull.area<12 else g
        outline(hull,(0,60,230),2)
    for p in inv['props']:
        if (p['z']<3.0)==(level=='ground'):
            X,Y=T(p['x'],p['y']); d.ellipse([X-9,Y-9,X+9,Y+9],outline=(0,60,230),width=2)
    for gx in range(-23,-11):
        X,_=T(gx,0); d.line([(X,0),(X,14)],fill=(90,90,90)); d.text((X+2,1),str(gx),fill=(60,60,60))
    for gy in range(-15,15):
        _,Y=T(0,gy)
        if 0<Y<im.height: d.line([(0,Y),(14,Y)],fill=(90,90,90)); d.text((16,Y-6),str(gy),fill=(60,60,60))
    for n,x,y in marks:
        X,Y=T(x,y); d.ellipse([X-17,Y-17,X+17,Y+17],fill=(255,235,0),outline=(0,0,0)); d.text((X-9 if n>9 else X-5,Y-8),str(n),fill=(0,0,0))
    im.save(f'overlay_{level}.jpg',quality=90); print(level,im.size)
if __name__=='__main__':
    draw('ground'); draw('first')
