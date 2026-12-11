"""Alia 3868 grey model: plan.json -> Blender scene -> GLB (+ preview renders)."""
import bpy, bmesh, json, math, sys
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
from mathutils import Vector
plan=json.load(open('/home/user/alia/pipeline/plan.json'))
F=plan['floors']
# ---- assumptions (metres) ----
SLAB=0.30
LEVELS=[('G','ground',0.00,3.40),('M','mezzanine',3.40,3.20)]+[(f'L{i}','typical',6.60+3.20*(i-1),3.20) for i in range(1,5)]
ROOF=6.60+3.20*4   # 19.40
SILL,HEAD_STD,HEAD_FULL,HEAD_DOOR=0.90,2.40,2.70,2.20
PARAPET,RAIL,OVERRUN=1.10,1.10,3.00
# ---- ESTIMATED (not from drawings): stair positions, fins, roof trim ----
RISER,TREAD=0.175,0.28
WELLS={'A':(-14.6,1.15,-10.85,3.35,'x'),'BC':(1.05,-1.0,3.15,2.6,'y')}   # core stair wells (x0,y0,x1,y1,long axis)
FIN_X,FIN_Y,FIN_D,FIN_T=[0.75+0.53*i for i in range(6)],-7.75,0.40,0.08    # facade fins between B and C
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def mat(name,rgb,rough=0.6,alpha=1.0,metal=0.0,trans=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if alpha<1: b.inputs['Alpha'].default_value=alpha; m.blend_method='BLEND' if hasattr(m,'blend_method') else None
    if trans: b.inputs['Transmission Weight'].default_value=trans
    return m
M={'wall':mat('Wall_White',(0.86,0.85,0.82),0.8),'ext':mat('Facade_White',(0.93,0.92,0.89),0.7),
   'slab':mat('Slab_Edge',(0.95,0.94,0.92),0.6),'floor':mat('Floor_Stone',(0.78,0.75,0.70),0.5),
   'glass':mat('Glass',(0.55,0.68,0.75),0.05,alpha=0.35),'rail':mat('Rail_Glass',(0.7,0.8,0.85),0.05,alpha=0.25),
   'ground':mat('Site_Paving',(0.55,0.55,0.53),0.9),'grass':mat('Garden',(0.30,0.42,0.22),0.9),'frame':mat('Frame_Dark',(0.08,0.08,0.09),0.4,metal=0.6)}
cols={}
def coll(name):
    if name not in cols:
        c=bpy.data.collections.new(name); sc.collection.children.link(c); cols[name]=c
    return cols[name]
def shp(p): return Polygon(p['outer'],p['holes']).buffer(0)
def polys(g):
    if g.is_empty: return []
    return [g] if g.geom_type=='Polygon' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon']
def extrude(name, geom, z0, z1, material, collection):
    bm=bmesh.new()
    for p in polys(geom):
        if p.area<1e-3: continue
        # triangulate cap with holes via bmesh: build faces from shapely triangulation
        from shapely.ops import triangulate
        from shapely import constrained_delaunay_triangles
        tris=constrained_delaunay_triangles(p)
        vmap={}
        def V(x,y,z):
            k=(round(x,4),round(y,4),round(z,4))
            if k not in vmap: vmap[k]=bm.verts.new(k)
            return vmap[k]
        for t in tris.geoms:
            c=list(t.exterior.coords)[:3]
            for z,flip in ((z1,False),(z0,True)):
                vs=[V(x,y,z) for x,y in c]
                if flip: vs=vs[::-1]
                try: bm.faces.new(vs)
                except ValueError: pass
        rings=[p.exterior]+list(p.interiors)
        for r in rings:
            cs=list(r.coords)
            ccw=r.is_ccw
            for a,b in zip(cs,cs[1:]):
                vs=[V(a[0],a[1],z0),V(b[0],b[1],z0),V(b[0],b[1],z1),V(a[0],a[1],z1)]
                if (r is p.exterior)!=ccw: vs=vs[::-1]
                try: bm.faces.new(vs)
                except ValueError: pass
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(material)
    o=bpy.data.objects.new(name,me); collection.objects.link(o)
    for poly in me.polygons: poly.use_smooth=False
    return o
def fix_normals(o):
    bpy.context.view_layer.objects.active=o
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
def U(items): return unary_union([shp(p) for p in items]) if items else Polygon()
# void over double-height salons on the mezzanine
voids=unary_union([shp(r['poly'][0]) for r in F['mezzanine']['rooms'] if r['area']>60])
objs=[]
for code,key,z,h in LEVELS:
    f=F[key]; c=coll(code); ceil=z+h-SLAB
    walls=U(f['walls']); foot=U(f['footprint'])
    slab=foot.difference(voids) if key=='mezzanine' else foot
    if key!='ground': slab=slab.difference(unary_union([box(*w[:4]) for w in WELLS.values()]))
    objs.append('slab-pending')
    objs.append(extrude(f'{code}_walls',walls,z,ceil,M['wall'],c))
    hdr=U(f['headers']); objs.append(extrude(f'{code}_door_heads',hdr,z+HEAD_DOOR,ceil,M['wall'],c))
    std=[w for w in f['windows'] if w['type']=='std']; full=[w for w in f['windows'] if w['type']=='full']
    gs=unary_union([shp(p) for w in std for p in w['poly']]) if std else Polygon()
    gf=unary_union([shp(p) for w in full for p in w['poly']]) if full else Polygon()
    dbl=unary_union([q for q in polys(gf) if q.buffer(1.2).intersects(voids)]) if key in ('ground','mezzanine') else Polygon()
    if key=='mezzanine':
        gf=gf.difference(dbl.buffer(0.05))   # mezz front glass replaced by full-height ground glass
        slab=slab.difference(dbl.buffer(1.5)).buffer(-0.01).buffer(0.01)
    if key=='ground': gf=gf.difference(dbl.buffer(0.05))
    objs.append(extrude(f'{code}_win_sills',gs,z,z+SILL,M['wall'],c))
    objs.append(extrude(f'{code}_win_heads',unary_union([gs,gf]),z+HEAD_STD,ceil,M['wall'],c))
    # glazing as thin panes on the window centreline
    for nm,g,lo,hi in ((f'{code}_glass_std',gs,z+SILL,z+HEAD_STD),(f'{code}_glass_full',gf,z,z+HEAD_STD)):
        panes=unary_union([q.buffer(-0.08) if q.buffer(-0.08).area>0.01 else q for q in polys(g)])
        objs.append(extrude(nm,panes,lo,hi,M['glass'],c))
    objs[objs.index('slab-pending')]=extrude(f'{code}_slab',slab,z-SLAB,z,M['slab'],c)
    if key=='ground' and not dbl.is_empty:
        panes=unary_union([q.buffer(-0.08) if q.buffer(-0.08).area>0.01 else q for q in polys(dbl)])
        objs.append(extrude('G_glass_double_height',panes,z,LEVELS[2][2]-SLAB-0.25,M['glass'],c))
        objs.append(extrude('G_double_height_head',dbl,LEVELS[2][2]-SLAB-0.25,LEVELS[2][2]-SLAB,M['wall'],c))
    # balcony glass railing on free slab edges (above ground)
    if key not in ('ground','mezzanine'):
        solid=unary_union([walls.buffer(0.5),gs.buffer(0.5),gf.buffer(0.5),hdr.buffer(0.5)])
        edge=unary_union([q.exterior for q in polys(slab)]).difference(solid)
        rail=edge.buffer(0.03,cap_style=2)
        objs.append(extrude(f'{code}_rail',rail,z,z+RAIL,M['rail'],c))
        objs.append(extrude(f'{code}_rail_cap',edge.buffer(0.035,cap_style=2),z+RAIL,z+RAIL+0.04,M['frame'],c))
# roof
c=coll('Roof'); rf=U(F['typical']['footprint'])
objs.append(extrude('Roof_slab',rf,ROOF-SLAB,ROOF,M['slab'],c))
ring=unary_union([q.exterior for q in polys(rf)]).buffer(0.12,cap_style=2).intersection(rf.buffer(0.0))
objs.append(extrude('Roof_parapet',ring,ROOF,ROOF+PARAPET,M['ext'],c))
for nm,b in (('Core_A',box(-14.9,-1.2,-10.8,4.2)),('Core_BC',box(-1.2,-1.6,5.3,3.2))):
    objs.append(extrude(nm+'_overrun',b,ROOF,ROOF+OVERRUN,M['ext'],c))
# site
c=coll('Site'); gfoot=U(F['ground']['footprint'])
site=box(-32,-16,24,22)
objs.append(extrude('Site_paving',site.difference(gfoot),-0.20,-0.15,M['ground'],c))
gardens=box(-23.5,-12.5,14.5,-8.6).difference(gfoot.buffer(0.3))
objs.append(extrude('Front_gardens',gardens,-0.15,-0.10,M['grass'],c))
fw=box(-30,-13.0,22,-12.8).difference(unary_union([box(-12.6,-14,-10.6,-12),box(-1.0,-14,1.4,-12)]))
objs.append(extrude('Front_boundary_wall',fw,-0.15,1.20,M['ext'],c))

SPLIT_BC_X=2.08

# ---- ESTIMATED: stairs ----
M['stair']=mat('Stair_Stone',(0.70,0.68,0.64),0.5); M['fin']=mat('Fin_Bronze',(0.23,0.17,0.12),0.45,metal=0.4)
def steps(name,pts,z0,rise,n,width_vec,c,first=0):
    """n solid steps; pts=(start xy, unit dir); each step is a block from floor z0 up to its tread height."""
    (sx,sy),(dx,dy)=pts; wx,wy=width_vec; out=[]
    for i in range(n):
        a=(sx+dx*TREAD*i,sy+dy*TREAD*i); b=(a[0]+dx*TREAD,a[1]+dy*TREAD)
        p=Polygon([a,b,(b[0]+wx,b[1]+wy),(a[0]+wx,a[1]+wy)]).buffer(0)
        top=z0+rise*(first+i+1)
        out.append((p,max(z0,top-0.9) if first else z0,top))
    return out
def build(name,blocks,c):
    bm_objs=[]
    for i,(p,za,zb) in enumerate(blocks):
        bm_objs.append(extrude(f'{name}_{i}',p,za,zb,M['stair'],c))
    # join into one object to keep the scene light
    ctx=bpy.context.copy() if False else None
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in bm_objs: o.select_set(True)
    bpy.context.view_layer.objects.active=bm_objs[0]
    bpy.ops.object.join(); bm_objs[0].name=name
    return bm_objs[0]
def dogleg(code,tag,well,z,h,c):
    x0,y0,x1,y1,ax=well; n=round(h/RISER); r=h/n; n1=n//2; n2=n-n1; blocks=[]
    if ax=='y':
        w=(x1-x0)/2; run=TREAD*(n1-1)
        blocks+=steps('',((x0,y0),(0,1)),z,r,n1-1,(w-0.05,0),c)
        blocks.append((box(x0,y0+run,x1,y1),z+r*n1-0.2,z+r*n1))                 # half landing
        blocks+=[(p,max(za,z+r*n1-0.2) if True else za,zb) for p,za,zb in steps('',((x1,y0+run),(0,-1)),z,r,n2-1,(-(w-0.05),0),c,first=n1)]
    else:
        w=(y1-y0)/2; run=TREAD*(n1-1)
        blocks+=steps('',((x0,y0),(1,0)),z,r,n1-1,(0,w-0.05),c)
        blocks.append((box(x0+run,y0,x1,y1),z+r*n1-0.2,z+r*n1))
        blocks+=steps('',((x0+run,y1),(-1,0)),z,r,n2-1,(0,-(w-0.05)),c,first=n1)
    return build(f'{code}_core_stair_{tag}',blocks,c)
for code,key,z,h in LEVELS:
    for tag,well in WELLS.items(): objs.append(dogleg(code,tag,well,z,h,cols[code]))
# duplex internal stairs: one straight flight along the party wall far from the core, top at the mezzanine edge
zM=LEVELS[1][2]; nD=round(zM/RISER); wallsG=U(F['ground']['walls'])
for v in polys(voids):
    cx=v.centroid.x; minx,miny,maxx,maxy=v.bounds
    side=-1 if cx<SPLIT_BC_X else 1
    xw=(minx+0.25) if side<0 else (maxx-0.25-1.0)
    strip=box(xw,miny,xw+1.0,maxy).intersection(v)
    ytop=strip.bounds[3]-0.05
    blocks=steps('',((xw,ytop-TREAD*(nD-1)),(0,1)),0.0,zM/nD,nD-1,(1.0,0),None,first=0)
    blocks=[(p,max(0.0,zb-0.45),zb) for p,za,zb in blocks]   # sloped soffit instead of a solid mass
    nm='A' if cx<-9.8 else 'B' if cx<SPLIT_BC_X else 'C'
    o=build(f'G_duplex_stair_{nm}',blocks,cols['G']); objs.append(o)
    print('duplex stair',nm,'x',round(xw,2),'y',round(ytop-TREAD*(nD-1),2),'->',round(ytop,2),'wall clash m2',round(unary_union([b[0] for b in blocks]).intersection(wallsG).area,2))
    # glass balustrade along the open mezzanine edge
    mz=U(F['mezzanine']['footprint']).difference(voids)
    edge=v.exterior.intersection(mz.buffer(0.05)).difference(U(F['mezzanine']['walls']).buffer(0.15)).difference(box(xw-0.1,ytop-0.3,xw+1.1,ytop+0.5))
    if not edge.is_empty: objs.append(extrude(f'M_void_rail_{nm}',edge.buffer(0.02,cap_style=2),zM,zM+RAIL,M['rail'],cols['M']))
# ---- ESTIMATED: facade fins between blocks B and C, roof trim ----
c=coll('Roof')
fl=[]
for i in range(-10,60):   # fins stand just in front of the slab edge, only inside the notch where B and C meet
    x=SPLIT_BC_X+0.42*(i-25)*0+(-2.4+0.4*i) if False else SPLIT_BC_X-2.4+0.4*i
    if abs(x-SPLIT_BC_X)>2.5: continue
    hit=LineString([(x,-20),(x,20)]).intersection(rf)
    if hit.is_empty: continue
    y=hit.bounds[1]
    if y>-8.45: fl.append(box(x-FIN_T/2,y-0.02-FIN_D,x+FIN_T/2,y-0.02))
print('fins',len(fl),[ (round(b.bounds[0],2),round(b.bounds[3],2)) for b in fl])
fins=unary_union(fl)
objs.append(extrude('Roof_fins_BC',fins,LEVELS[1][2],ROOF+PARAPET+0.4,M['fin'],c))
objs.append(extrude('Roof_parapet_coping',ring.buffer(0.04),ROOF+PARAPET,ROOF+PARAPET+0.06,M['slab'],c))
for nm,b in (('Core_A',box(-14.9,-1.2,-10.8,4.2)),('Core_BC',box(-1.2,-1.6,5.3,3.2))):
    objs.append(extrude(nm+'_overrun_cap',b.buffer(0.25,join_style=2),ROOF+OVERRUN,ROOF+OVERRUN+0.15,M['slab'],c))

# ---- unit volumes (selector highlights; approximate split by block, hidden by default in the viewer) ----
SPLIT_AB,SPLIT_BC=-9.8,2.08
CORES=unary_union([box(-14.9,-1.2,-10.8,4.2),box(-1.2,-1.6,5.3,3.2)]).buffer(0.15)
BLOCKS={'A':box(-40,-40,SPLIT_AB,40),'B':box(SPLIT_AB,-40,SPLIT_BC,40),'C':box(SPLIT_BC,-40,40,40)}
M['unit']=mat('Unit_Highlight',(0.72,0.57,0.23),0.5,alpha=0.4)
c=coll('Units'); units=[]; wallsT=U(F['typical']['walls']); wallsG=U(F['ground']['walls'])
def start(key,region,walls,fallback):
    rs=[r for r in F[key]['rooms'] if region.contains(shp(r['poly'][0]).representative_point())]
    rs.sort(key=lambda r:-r['area'])
    if rs and rs[0]['area']>40:
        p=shp(rs[0]['poly'][0]).buffer(-1.0); p=p if not p.is_empty else shp(rs[0]['poly'][0])
        q=p.representative_point(); return [round(q.x,2),round(q.y,2)]
    return fallback
for blk,reg in BLOCKS.items():
    g=U(F['ground']['footprint']).intersection(reg).difference(CORES).buffer(-0.05)
    objs.append(extrude(f'Unit_{blk}_G',g,0.03,LEVELS[2][2]-SLAB-0.03,M['unit'],c))
    units.append({'id':f'{blk}-D','block':blk,'type':'duplex','level':'G','levels':['G','M'],'z':0.0,'start':start('ground',reg,wallsG,None)})
    t=U(F['typical']['footprint']).intersection(reg).difference(CORES).buffer(-0.05)
    st=start('typical',reg,wallsT,[-18.5,-3.5])
    for code,key,z,h in LEVELS[2:]:
        objs.append(extrude(f'Unit_{blk}_{code}',t,z+0.03,z+h-SLAB-0.03,M['unit'],c))
        units.append({'id':f'{blk}-{code[1]}','block':blk,'type':'simplex','level':code,'levels':[code],'z':z,'start':st})
json.dump({'levels':[[c_,k_,z_,h_] for c_,k_,z_,h_ in LEVELS],'roof':ROOF,'units':units},open('/home/user/alia/out/units.json','w'),indent=1)
objs=[o for o in objs if o and o!='slab-pending']
for o in objs:
    if o and len(o.data.polygons): fix_normals(o)
bpy.ops.wm.save_as_mainfile(filepath='/home/user/alia/out/alia3868_grey.blend')
bpy.ops.export_scene.gltf(filepath='/home/user/alia/out/alia3868_grey.glb',export_format='GLB',export_draco_mesh_compression_enable=False,export_apply=True)
print('objects',len(objs),'tris',sum(len(o.data.polygons) for o in objs))
