import json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
inv=json.load(open('inventory.json')); R=inv['regions']
def geom(k): return unary_union([Polygon(q['outer'],q['holes']).buffer(0) for q in R[k]])
W={'G':unary_union([geom(k) for k in('wallsG','stdG','fullG','hdrG')]),'M':unary_union([geom(k) for k in('wallsM','stdM','fullM','hdrM')])}
def span(lv,x,y,ax):
    """clear distance between wall faces through (x,y) along axis"""
    L=LineString([(x-30,y),(x+30,y)]) if ax=='x' else LineString([(x,y-30),(x,y+30)])
    free=L.difference(W[lv]); segs=[free] if free.geom_type=='LineString' else list(free.geoms)
    for s in segs:
        if s.distance(Point(x,y))<1e-6:
            c=list(s.coords); a,b=c[0],c[-1]; return (abs(b[0]-a[0]) if ax=='x' else abs(b[1]-a[1])), a, b
    return None
rows=[ # label, level, point, axis, source value (m), source
 ('Living width','G',(-20.5,6.0),'x',3.76,'deck plan dim 376 / text 3.76'),
 ('Living depth','G',(-21.5,6.0),'y',4.56,'deck plan dim 456 / text 4.56'),
 ('Kitchen width','G',(-16.5,6.5),'x',4.04,'deck plan dim 404 / text 4.05'),
 ('Kitchen depth','G',(-16.5,6.0),'y',4.40,'deck plan dim 440 / text 4.40'),
 ('Maid width','G',(-13.6,5.8),'x',1.78,'deck plan dim 178 / text 1.80'),
 ('Maid depth (room+WC)','G',(-13.6,5.8),'y',3.15,'deck plan dim 315 / text 3.15'),
 ('Hall width','G',(-18.5,2.9),'x',1.06,'deck plan dim 106'),
 ('Guest WC width','G',(-17.1,1.75),'x',1.46,'deck plan dim 146'),
 ('Guest WC depth','G',(-16.6,1.75),'y',1.02,'deck plan dim 102'),
 ('Basin lobby width','G',(-17.0,0.45),'x',1.60,'deck plan dim 160'),
 ('Basin lobby depth','G',(-16.6,0.6),'y',1.00,'deck plan dim 100'),
 ('Salon overall width (west wall to bay east wall)','G',(-18.0,-6.0),'x',8.74,'deck plan dim 874 / text 8.25'),
 ('Salon depth in the bay','G',(-15.0,-5.0),'y',4.30,'deck text 4.30'),
 ('Dining zone width (west wall to WC block)','G',(-20.0,0.15),'x',3.80,'deck text 3.80'),
 ('Living wall to front glazing wall','G',(-20.0,-2.0),'y',None,'-'),
 ('Master 2 (NW) width','M',(-20.7,11.5),'x',3.48,'deck plan dim 348 / text 3.65'),
 ('Master 2 (NW) depth','M',(-20.7,11.5),'y',3.96,'deck plan dim 396 / text 3.50'),
 ('Master 1 (NE) width','M',(-16.6,11.0),'x',3.93,'deck plan dim 393 / text 3.95'),
 ('Master 1 (NE) depth','M',(-17.5,11.0),'y',4.81,'deck plan dim 481 / text 4.80'),
 ('NW bath width','M',(-21.0,7.9),'x',2.38,'deck plan dim 238'),
 ('NW bath depth','M',(-21.0,8.4),'y',1.71,'deck plan dim 171'),
 ('NE bath width','M',(-15.6,9.6),'x',1.52,'deck plan dim 152'),
 ('Twin W width','M',(-21.0,5.2),'x',3.46,'deck plan dim 346 / text 3.45'),
 ('Twin W depth','M',(-21.0,5.2),'y',3.76,'deck plan dim 376 / text 3.75'),
 ('Corridor width','M',(-18.15,5.0),'x',1.06,'deck plan dim 106'),
 ('Twin E width','M',(-14.0,4.2),'x',3.64,'deck plan dim 364 / text 3.95'),
 ('Twin E depth','M',(-14.0,5.0),'y',3.47,'deck plan dim 347 / text 3.50'),
 ('E bath width','M',(-16.8,4.8),'x',1.47,'deck plan dim 147'),
 ('First-floor WC width','M',(-16.9,1.5),'x',1.28,'deck plan dim 128'),
 ('First-floor WC depth','M',(-16.9,1.5),'y',1.59,'deck plan dim 159'),
]
print('%-46s %7s %7s %7s  %s'%('item','source','model','diff cm','from..to'))
for lab,lv,pt,ax,src,ref in rows:
    r=span(lv,pt[0],pt[1],ax)
    if not r: print(lab,'point in wall'); continue
    d,a,b=r; print('%-46s %7s %7.2f %7s  %s -> %s | %s'%(lab,'%.2f'%src if src else '-',d,'%+.0f'%((d-src)*100) if src else '',tuple(round(v,2) for v in a),tuple(round(v,2) for v in b),ref))
# areas
foot=geom('footG'); mfl=geom('mfloor'); void=geom('void')
print('ground footprint used by the model (incl. walls) %.1f m2 | first-floor slab %.1f m2 | sum %.1f m2 | void %.1f m2'%(foot.area,mfl.area,foot.area+mfl.area,void.area))
print('garden %.1f m2 (%.2f x %.2f) | backyard %.1f m2 (%.2f x %.2f)'%(geom('GARDEN').area,9.5,6.9,geom('YARD').area,7.5,5.0))
