"""Audit helper: run the duplex generator with recorders on the mesh helpers and dump every solid it creates
(footprint polygon, z range, material, source line) plus the plan regions it uses. Does not change the generator."""
import sys, json, re, os
SRC='/home/user/alia/web/pipeline/build_duplex_a.py'; s=open(SRC).read()
hook='''
REC=[]
def _line():
    f=sys._getframe(2)
    best=None
    while f is not None:
        if f.f_code.co_filename=='DUPLEX' and f.f_code.co_name=='<module>': best=f.f_lineno
        f=f.f_back
    return best
def _fp(cx,cy,w,d,rot):
    c,sn=math.cos(rot),math.sin(rot); return [(cx+c*a*w/2-sn*b*d/2, cy+sn*a*w/2+c*b*d/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
_box,_cush,_cyl,_ball,_ext=Mesh.box,Mesh.cushion,Mesh.cyl,Mesh.ball,Mesh.extrude
def _r_box(s,cx,cy,z0,w,d,h,mat,rot=0.0,**k): REC.append(dict(obj=s.name,kind='box',poly=_fp(cx,cy,w,d,rot),z0=z0,z1=z0+h,mat=mat,line=_line())); return _box(s,cx,cy,z0,w,d,h,mat,rot=rot,**k)
def _r_cushion(s,cx,cy,z0,w,d,h,mat,rot=0.0,**k): REC.append(dict(obj=s.name,kind='cush',poly=_fp(cx,cy,w,d,rot),z0=z0,z1=z0+h,mat=mat,line=_line())); return _cush(s,cx,cy,z0,w,d,h,mat,rot=rot,**k)
def _r_cyl(s,cx,cy,z0,r,h,mat,**k): REC.append(dict(obj=s.name,kind='cyl',poly=[(cx+r*math.cos(t*math.pi/8),cy+r*math.sin(t*math.pi/8)) for t in range(16)],z0=z0,z1=z0+h,mat=mat,line=_line())); return _cyl(s,cx,cy,z0,r,h,mat,**k)
def _r_ball(s,cx,cy,cz,r,mat,**k): REC.append(dict(obj=s.name,kind='ball',poly=[(cx+r*math.cos(t*math.pi/4),cy+r*math.sin(t*math.pi/4)) for t in range(8)],z0=cz-r,z1=cz+r,mat=mat,line=_line())); return _ball(s,cx,cy,cz,r,mat,**k)
def _r_extrude(s,geom,z0,z1,mat,keep='all'):
    for q in polys(geom):
        if q.area>1e-4: REC.append(dict(obj=s.name,kind='extrude',poly=[list(c) for c in q.exterior.coords],holes=[[list(c) for c in h.coords] for h in q.interiors],z0=z0,z1=z1,mat=mat,line=_line(),keep=keep))
    return _ext(s,geom,z0,z1,mat,keep)
Mesh.box,Mesh.cushion,Mesh.cyl,Mesh.ball,Mesh.extrude=_r_box,_r_cushion,_r_cyl,_r_ball,_r_extrude
'''
a='exec(seg("def shp(p)", "# ---------------- shell ----------------"))          # shp, polys, M, Mesh\n'
assert s.count(a)==1; s=s.replace(a,a+hook)
dump='''
def _g(g): return [dict(outer=[list(c) for c in q.exterior.coords],holes=[[list(c) for c in h.coords] for h in q.interiors]) for q in polys(g)]
_pl=[dict(aid=o_.name) for o_ in []]
json.dump(dict(rec=REC,regions=dict(wallsG=_g(wallsG),wallsM=_g(wallsM),footG=_g(footG),footM=_g(footM),hdrG=_g(hdrG),hdrM=_g(hdrM),stdG=_g(stdG),fullG=_g(fullG),stdM=_g(stdM),fullM=_g(fullM),void=_g(void),mfloor=_g(mfloor),GARDEN=_g(GARDEN),YARD=_g(YARD),STAIR=_g(STAIR),GAL=_g(GAL),VOIDF=_g(VOIDF)),
   props=PLACED_PROPS, const=dict(ZG=ZG,ZM=ZM,TOP=TOP,SLAB=SLAB,SILL=SILL,HEAD=HEAD,HEAD_DOOR=HEAD_DOOR,NR=NR,RISE=RISE,GO=GO)),open('/home/user/alia/out/audit/inventory.json','w'))
print('INVENTORY',len(REC)); sys.exit()
'''
a="# ---------------- lightmap UVs, lighting ----------------"; assert s.count(a)==1; s=s.replace(a,dump+a)
# record prop placements (asset id, position, rotation, scale)
a='exec(seg("PREP=", "place(\'coffee_table_round_01\'"))                                # desel, load, place\n'
assert s.count(a)==1
s=s.replace(a,a+"PLACED_PROPS=[]\n_place=place\ndef place(aid,x,y,rot=0,z=0.0,scale=1.0,dec=1.0):\n    PLACED_PROPS.append(dict(aid=aid,x=x,y=y,z=Z+z,rot=rot,scale=scale)); return _place(aid,x,y,rot,z,scale,dec)\n")
open('/home/user/alia/out/audit/hooked_src.py','w').write(s)
if os.environ.get('SRC_ONLY'): sys.exit()
sys.argv=['build_duplex_a.py']; __file__=SRC
exec(compile(s,'DUPLEX','exec'))
