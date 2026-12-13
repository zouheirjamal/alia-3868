"""Before/after furniture check: model piece centres and sizes vs the positions read off the deck's rendered plans."""
import json
from shapely.geometry import Polygon
from shapely.ops import unary_union
inv=json.load(open('inventory.json')); src=open('/home/user/alia/out/audit/hooked_src.py').read().split('\n')
CUR=(0,0)
def piece(tag_sub,level):
    global CUR
    zlo,zhi=(-0.1,3.0) if level=='G' else (3.3,6.0); g=[]
    for r in inv['rec']:
        if r['obj']=='IntFurn' and r['line'] and tag_sub in src[r['line']-1] and zlo<=r['z0']<zhi and r['mat'] not in('Light_Emit','Metal'): g.append(Polygon(r['poly']).buffer(0))
    if not g: return None
    u=unary_union(g).buffer(0.02); parts=list(u.geoms) if hasattr(u,'geoms') else [u]
    return min(parts,key=lambda q: q.centroid.distance(__import__('shapely.geometry',fromlist=['Point']).Point(CUR))).buffer(-0.02)
# name, level, text that identifies the generator line, source centre (x,y), source size (w along x, d along y) or None
S=[('Dining table','G',"'dining')",(-20.77,-0.89),(2.57,1.07)),('Bay sofa north','G',"tag='sofa_n'",(-15.55,-3.48),(2.9,0.95)),('Bay sofa south','G',"tag='sofa_s'",(-15.70,-6.30),(2.85,0.9)),
 ('Living sofa (L, whole)','G',"tag='sofa_l1'",(-21.33,5.72),(1.85,4.05)),('Living TV unit','G',"'console_l'",(-18.9,6.5),(0.45,2.45)),('Maid bed','G',"tag='bed_maid'",(-13.15,5.58),(0.9,1.95)),
 ('Backyard bar counter','G',"'bar')",(-15.08,11.72),(0.43,2.35)),('Backyard sofa (L, whole)','G',"tag='sofa_y2'",(-21.08,10.47),(2.45,3.95)),
 ('Garden sectional (whole)','G',"tag='sofa_g2'",(-21.27,-11.78),(2.55,6.45)),
 ('Master 1 bed','M',"tag='bed_m1'",(-15.95,11.78),(2.0,1.85)),('Master 1 wardrobe','M',"'wardrobe_m1'",(-18.55,10.52),(0.6,3.55)),
 ('Master 2 bed','M',"tag='bed_m2'",(-21.45,12.12),(2.0,1.85)),('Master 2 wardrobe','M',"'wardrobe_m2'",(-21.25,9.90),(2.5,0.6)),('Master 2 vanity','M',"'vanity_m2'",(-19.21,12.18),(0.38,1.45)),
 ('West twin bed 1','M',"tag='bed_t1'",(-21.85,4.62),(1.2,2.05)),('West twin bed 2','M',"tag='bed_t2'",(-20.00,4.62),(1.2,2.05)),('West twin wardrobe','M',"'wardrobe_t'",(-20.85,6.92),(3.3,0.4)),
 ('East twin bed 1','M',"tag='bed_e1'",(-14.60,4.62),(1.2,2.05)),('East twin bed 2','M',"tag='bed_e2'",(-12.98,4.62),(1.2,2.05)),('East wardrobe','M',"'wardrobe_e'",(-15.85,4.67),(0.6,2.15))]
print('%-26s %-16s %-16s %8s  %-12s %-12s'%('piece','source centre','model centre','offset','source size','model size'))
for n,lv,key,c,sz in S:
    globals()['CUR']=c; g=piece(key,lv)
    if g is None: print('%-26s %-16s %s'%(n,c,'NOT IN MODEL')); continue
    x0,y0,x1,y1=g.bounds; m=((x0+x1)/2,(y0+y1)/2); off=((m[0]-c[0])**2+(m[1]-c[1])**2)**0.5*100
    print('%-26s (%6.2f,%6.2f)  (%6.2f,%6.2f)  %5.0f cm  %4.2f x %4.2f  %4.2f x %4.2f'%(n,c[0],c[1],m[0],m[1],off,sz[0],sz[1],x1-x0,y1-y0))
