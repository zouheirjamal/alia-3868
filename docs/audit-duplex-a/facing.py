"""Audit check: no sofa may face a wall at close range. For every sofa: seat direction (from its back cushion) and the clear
distance in front of the seat to the nearest wall or window. Fails under 0.9 m."""
import json
from shapely.geometry import Polygon, LineString
from shapely.ops import unary_union
inv=json.load(open('inventory.json')); R=inv['regions']; src=open('hooked_src.py').read().split('\n')
def geom(k): return unary_union([Polygon(q['outer'],q['holes']).buffer(0) for q in R[k]])
S={'G':unary_union([geom(k) for k in('wallsG','stdG','fullG')]),'M':unary_union([geom(k) for k in('wallsM','stdM','fullM')])}
by={}
for r in inv['rec']:
    if r['obj']=='IntFurn' and r['line'] and 'sofa(' in src[r['line']-1] and 'def ' not in src[r['line']-1]: by.setdefault(r['line'],[]).append(r)
bad=0
for ln,rs in by.items():
    pl=[r for r in rs if r['mat']=='Wood' and abs((r['z1']-r['z0'])-0.05)<1e-6]; backs=[r for r in rs if r['kind']=='cush' and abs((r['z1']-r['z0'])-0.56)<1e-6]
    for p in pl:
        c=Polygon(p['poly']).centroid; b=min(backs,key=lambda r:Polygon(r['poly']).centroid.distance(c)); bc=Polygon(b['poly']).centroid
        dx,dy=c.x-bc.x,c.y-bc.y; n=(dx*dx+dy*dy)**0.5; dx,dy=dx/n,dy/n
        front=(c.x+dx*0.5,c.y+dy*0.5); ray=LineString([front,(front[0]+dx*12,front[1]+dy*12)]); hit=ray.intersection(S['G' if p['z0']<3 else 'M'])
        d=12.0 if hit.is_empty else min(LineString([front,pt]).length for pt in ([hit.coords[0]] if hit.geom_type=='LineString' else [g.coords[0] for g in hit.geoms if g.geom_type=='LineString']) or [front])
        face='east' if dx>0.7 else 'west' if dx<-0.7 else 'north' if dy>0.7 else 'south'
        ok=d>=0.9; bad+=not ok
        print('sofa at (%6.2f,%6.2f) faces %-5s clear in front %5.2f m  %s'%(c.x,c.y,face,d,'ok' if ok else 'FACES A WALL'))
print('sofas facing a wall:',bad)
