"""Alia 3868 realism pass: Block B simplex (level L1) -> textured shell + furniture + baked lightmaps.
Everything here is ESTIMATED: room uses and furniture layout follow the ADIBUILD sales-sheet plan thumbnails,
heights come from the same assumed constants as build_blender.py. Run after build_blender.py.
usage: python build_interior.py [--preview] [--nobake]"""
import bpy, bmesh, json, math, sys, os
import numpy as np
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
from mathutils import Vector, Matrix
OUT='/home/user/alia/out/'; INT=OUT+'interior/'
plan=json.load(open('/home/user/alia/pipeline/plan.json')); f=plan['floors']['typical']
Z,H,SLAB=6.60,3.20,0.30; CEIL=Z+H-SLAB
SILL,HEAD,HEAD_DOOR,RAIL=0.90,2.40,2.20,1.10
BB=box(-9.8,-12,2.2,15)                    # Block B slice of the typical floor
LM_SIZE=2048; SAMPLES=64; PROP_SAMPLES=192; PROP_K=4.0
bpy.ops.wm.open_mainfile(filepath=OUT+'alia3868_grey.blend')
sc=bpy.context.scene
for n in ('L1','Units'):       # the grey shell of this level would coincide with the interior surfaces and shadow them
    if n in bpy.data.collections:
        for ob in list(bpy.data.collections[n].objects): bpy.data.objects.remove(ob,do_unlink=True)
C=bpy.data.collections.new('Interior'); sc.collection.children.link(C)
def shp(p): return Polygon(p['outer'],p['holes']).buffer(0)
def polys(g):
    if g.is_empty: return []
    return [g] if g.geom_type=='Polygon' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon']
def U(items): return unary_union([shp(p) for p in items]).intersection(BB) if items else Polygon()
MATS={}
def M(name,rgb=(0.7,0.7,0.7),emit=0.0,alpha=1.0):
    if name not in MATS:
        m=bpy.data.materials.new(name); m.use_nodes=True; m.use_backface_culling=True
        b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=0.6
        if emit: b.inputs['Emission Color'].default_value=(1,0.86,0.68,1); b.inputs['Emission Strength'].default_value=emit
        if alpha<1: b.inputs['Alpha'].default_value=alpha
        MATS[name]=m
    return MATS[name]
class Mesh:
    """Accumulates geometry with per-face material slots into one object."""
    def __init__(s,name): s.name=name; s.bm=bmesh.new(); s.slots=[]
    def slot(s,mat):
        if mat not in s.slots: s.slots.append(mat)
        return s.slots.index(mat)
    def _merge(s,tmp,mat,smooth):
        k=s.slot(mat)
        for fc in tmp.faces: fc.material_index=k; fc.smooth=smooth
        me=bpy.data.meshes.new('tmp'); tmp.to_mesh(me); tmp.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)
    def extrude(s,geom,z0,z1,mat,keep='all'):
        tmp=bmesh.new()
        for p in polys(geom):
            if p.area<1e-4: continue
            vm={}
            def V(x,y,z):
                k=(round(x,4),round(y,4),round(z,4))
                if k not in vm: vm[k]=tmp.verts.new(k)
                return vm[k]
            for t in constrained_delaunay_triangles(p).geoms:
                c=list(t.exterior.coords)[:3]
                if Polygon(c).exterior.is_ccw is False: c=c[::-1]
                for z,flip,tag in ((z1,False,'top'),(z0,True,'bottom')):
                    if keep in ('all',tag) or (keep=='notbottom' and tag=='top') or (keep=='nottop' and tag=='bottom'):
                        try: tmp.faces.new([V(x,y,z) for x,y in (c[::-1] if flip else c)])
                        except ValueError: pass
            if keep in ('all','sides','notbottom','nottop'):
                for ri,r in enumerate([p.exterior]+list(p.interiors)):
                    cs=list(r.coords)
                    if (ri==0)!=r.is_ccw: cs=cs[::-1]     # exterior ccw, holes cw -> outward normals
                    for a,b in zip(cs,cs[1:]):
                        try: tmp.faces.new([V(a[0],a[1],z0),V(b[0],b[1],z0),V(b[0],b[1],z1),V(a[0],a[1],z1)])
                        except ValueError: pass
        s._merge(tmp,mat,False)
    def box(s,cx,cy,z0,w,d,h,mat,rot=0.0,bev=0.012,smooth=False,seg=2):
        tmp=bmesh.new(); bmesh.ops.create_cube(tmp,size=1.0)
        bmesh.ops.scale(tmp,vec=(w,d,h),verts=tmp.verts)
        b=min(bev,w*0.45,d*0.45,h*0.45)
        if b>0.001: bmesh.ops.bevel(tmp,geom=tmp.edges[:],offset=b,segments=seg,affect='EDGES',profile=0.5)
        bmesh.ops.rotate(tmp,cent=(0,0,0),matrix=Matrix.Rotation(rot,3,'Z'),verts=tmp.verts)
        bmesh.ops.translate(tmp,vec=(cx,cy,z0+h/2),verts=tmp.verts)
        s._merge(tmp,mat,smooth)
    def cushion(s,cx,cy,z0,w,d,h,mat,rot=0.0,puff=0.035,r=0.05,seed=0):
        """Upholstered cushion: rounded, crowned on its large faces, with a faint seam line and slight irregularity."""
        import random as _r; rnd=_r.Random(int(cx*1000)+int(cy*77)+seed)
        tmp=bmesh.new(); bmesh.ops.create_cube(tmp,size=1.0)
        bmesh.ops.scale(tmp,vec=(w,d,h),verts=tmp.verts)
        b=min(r,w*0.4,d*0.4,h*0.4)
        bmesh.ops.bevel(tmp,geom=tmp.edges[:],offset=b,segments=4,affect='EDGES',profile=0.5)
        bmesh.ops.subdivide_edges(tmp,edges=[e for e in tmp.edges if e.calc_length()>0.12],cuts=5,use_grid_fill=True)
        dims=sorted([(w,0),(d,1),(h,2)]); thin=dims[0][1]; a1,a2=[i for i in range(3) if i!=thin]; half=(w/2,d/2,h/2)
        for v in tmp.verts:
            c=[v.co.x,v.co.y,v.co.z]; u=c[a1]/half[a1]; t=c[a2]/half[a2]
            crown=max(0.0,1-u*u)*max(0.0,1-t*t)
            c[thin]+=math.copysign(puff*crown,c[thin]) if abs(c[thin])>half[thin]*0.6 else 0
            if abs(c[thin])<half[thin]*0.12: c[a1]*=0.985; c[a2]*=0.985          # seam pinch round the middle
            v.co=(c[0]+rnd.uniform(-1,1)*0.002,c[1]+rnd.uniform(-1,1)*0.002,c[2]+rnd.uniform(-1,1)*0.002)
        bmesh.ops.rotate(tmp,cent=(0,0,0),matrix=Matrix.Rotation(rot,3,'Z'),verts=tmp.verts)
        bmesh.ops.translate(tmp,vec=(cx,cy,z0+h/2),verts=tmp.verts)
        s._merge(tmp,mat,True)
    def cyl(s,cx,cy,z0,r,h,mat,seg=24,r2=None):
        tmp=bmesh.new(); bmesh.ops.create_cone(tmp,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
        bmesh.ops.translate(tmp,vec=(cx,cy,z0+h/2),verts=tmp.verts)
        k=s.slot(mat)
        for fc in tmp.faces: fc.material_index=k; fc.smooth=abs(fc.normal.z)<0.9
        me=bpy.data.meshes.new('tmp'); tmp.to_mesh(me); tmp.free(); s.bm.from_mesh(me); bpy.data.meshes.remove(me)
    def ball(s,cx,cy,cz,r,mat,sq=1.0):
        tmp=bmesh.new(); bmesh.ops.create_icosphere(tmp,subdivisions=2,radius=r)
        bmesh.ops.scale(tmp,vec=(1,1,sq),verts=tmp.verts); bmesh.ops.translate(tmp,vec=(cx,cy,cz),verts=tmp.verts)
        s._merge(tmp,mat,True)
    def finish(s):
        me=bpy.data.meshes.new(s.name); s.bm.normal_update(); s.bm.to_mesh(me); s.bm.free()
        for m in s.slots: me.materials.append(M(m))
        o=bpy.data.objects.new(s.name,me); C.objects.link(o)
        # UV0: box projection in metres (tiling textures)
        uv=me.uv_layers.new(name='UV0'); n=np.zeros(len(me.loops)*3); 
        for p in me.polygons:
            nx,ny,nz=p.normal
            for li in p.loop_indices:
                x,y,z=me.vertices[me.loops[li].vertex_index].co
                uv.data[li].uv=(x,y) if abs(nz)>0.7 else ((y,z) if abs(nx)>abs(ny) else (x,z))
        me.uv_layers.new(name='LM')
        return o

# ---------------- shell ----------------
walls=U(f['walls']); foot=U(f['footprint']); hdr=U(f['headers'])
std=unary_union([shp(p) for w in f['windows'] if w['type']=='std' for p in w['poly']]).intersection(BB)
full=unary_union([shp(p) for w in f['windows'] if w['type']=='full' for p in w['poly']]).intersection(BB)
BALC=box(-20,-20,20,-7.32)
sh=Mesh('IntShell')
sh.extrude(walls,Z,CEIL,'Wall',keep='sides')
sh.extrude(hdr,Z+HEAD_DOOR,CEIL,'Wall',keep='nottop')
sh.extrude(std,Z,Z+SILL,'Wall',keep='notbottom')
sh.extrude(unary_union([std,full]),Z+HEAD,CEIL,'Wall',keep='nottop')
free=foot.difference(walls)
sh.extrude(free.difference(BALC),Z-0.02,Z,'Floor',keep='top')
sh.extrude(foot.intersection(BALC),Z-SLAB,Z,'Floor_Balcony',keep='all')
sh.extrude(free,CEIL-0.01,CEIL,'Ceiling',keep='bottom')
shell=sh.finish()

# ---------------- glass, frames, balcony rail ----------------
gl=Mesh('IntGlass'); fu=Mesh('IntFurn')
def pane(g): return unary_union([q.buffer(-0.08) if q.buffer(-0.08).area>0.01 else q for q in polys(g)])
gl.extrude(pane(std),Z+SILL,Z+HEAD,'Glass'); gl.extrude(pane(full),Z,Z+HEAD,'Glass')
for g,lo in ((std,Z+SILL),(full,Z)):
    for q in polys(g):
        r=q.minimum_rotated_rectangle; cs=list(r.exterior.coords)[:4]
        e=[(Vector(cs[i]),Vector(cs[(i+1)%4])) for i in range(4)]; e.sort(key=lambda ab:-(ab[1]-ab[0]).length)
        a,b=e[0]; c,d=e[1]; p0=(a+d)/2; p1=(b+c)/2; L=(p1-p0).length
        if L<0.3: continue
        ang=math.atan2((p1-p0).y,(p1-p0).x); n=max(1,round(L/1.5))
        for i in range(n+1):
            p=p0.lerp(p1,i/n); fu.box(p.x,p.y,lo,0.06,0.07,Z+HEAD-lo,'Frame',rot=ang,bev=0.004,seg=1)
        m=(p0+p1)/2
        for zz in (lo,Z+HEAD-0.05): fu.box(m.x,m.y,zz,L,0.07,0.05,'Frame',rot=ang,bev=0.004,seg=1)
solid=unary_union([walls.buffer(0.5),std.buffer(0.5),full.buffer(0.5),hdr.buffer(0.5)])
edge=unary_union([q.exterior for q in polys(foot)]).difference(solid).intersection(box(-9.75,-12,2.0,-7.0))
gl.extrude(edge.buffer(0.012,cap_style=2),Z,Z+RAIL,'Glass')
fu.extrude(edge.buffer(0.02,cap_style=2),Z+RAIL,Z+RAIL+0.035,'Frame')

# ---------------- furniture (layout estimated from the sales-sheet thumbnails) ----------------
placed=[]
class At:
    def __init__(s,ox,oy,rot=0.0,tag=''): s.o=(ox,oy); s.r=math.radians(rot); s.tag=tag
    def w(s,lx,ly): c,sn=math.cos(s.r),math.sin(s.r); return s.o[0]+c*lx-sn*ly, s.o[1]+sn*lx+c*ly
    def box(s,lx,ly,z0,w,d,h,mat,**k):
        x,y=s.w(lx,ly); fu.box(x,y,Z+z0,w,d,h,mat,rot=s.r,**k)
        if z0<2.0 and mat not in('Rug',): placed.append((s.tag,Polygon([s.w(lx+a*w/2,ly+b*d/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))])))
    def cush(s,lx,ly,z0,w,d,h,mat,**k): x,y=s.w(lx,ly); fu.cushion(x,y,Z+z0,w,d,h,mat,rot=s.r,**k)
    def cyl(s,lx,ly,z0,r,h,mat,**k): x,y=s.w(lx,ly); fu.cyl(x,y,Z+z0,r,h,mat,**k)
    def ball(s,lx,ly,z,r,mat,**k): x,y=s.w(lx,ly); fu.ball(x,y,Z+z,r,mat,**k)
def sofa(ox,oy,rot,L=2.4,fab='Fabric_Main',tag='sofa',pillows=True):
    """Low modern sofa: slim plinth on recessed legs, wrapped arms and back, loose crowned cushions."""
    a=At(ox,oy,rot+180,tag); D=0.98      # seat faces local +y
    a.box(0,0,0.13,L,D,0.05,'Wood',bev=0.01)
    a.cush(0,0.02,0.18,L-0.02,D-0.04,0.20,fab,puff=0.004,r=0.04)
    a.cush(0,D/2-0.10,0.18,L,0.20,0.56,fab,puff=0.012,r=0.07)
    for sx in(-1,1): a.cush(sx*(L/2-0.10),-0.02,0.18,0.20,D-0.04,0.44,fab,puff=0.012,r=0.07)
    n=max(1,round((L-0.4)/0.85)); w=(L-0.42)/n
    for i in range(n):
        x=-(L-0.42)/2+w*(i+0.5)
        a.cush(x,-0.10,0.37,w-0.012,0.74,0.17,fab,puff=0.028,r=0.06,seed=i)
        a.cush(x,0.24,0.50,w-0.03,0.20,0.40,fab,puff=0.045,r=0.08,seed=i+9)
    if pillows:
        a.cush(-(L/2-0.44),0.06,0.54,0.44,0.15,0.42,'Fabric_Accent',puff=0.06,r=0.07,seed=3)
        if L>2.0: a.cush((L/2-0.46),0.07,0.54,0.40,0.14,0.38,'Bedding',puff=0.06,r=0.07,seed=5)
    for sx in(-1,1):
        for sy in(-1,1): a.box(sx*(L/2-0.14),sy*(D/2-0.14),0,0.035,0.035,0.13,'Metal',bev=0.006,seg=1)
def chair(ox,oy,rot):
    a=At(ox,oy,rot,'chair')
    a.box(0,0,0.42,0.46,0.46,0.07,'Fabric_Accent',bev=0.03,smooth=True,seg=3)
    a.box(0,0.21,0.46,0.44,0.06,0.42,'Fabric_Accent',bev=0.025,smooth=True,seg=3)
    for sx in(-1,1):
        for sy in(-1,1): a.box(sx*0.19,sy*0.19,0,0.03,0.03,0.43,'Metal',bev=0.004,seg=1)
def bed(ox,oy,rot,w=1.8,tag='bed'):
    a=At(ox,oy,rot,tag)
    a.box(0,0,0.06,w+0.08,2.08,0.06,'Wood',bev=0.01)
    a.cush(0,0,0.12,w+0.06,2.06,0.20,'Fabric_Accent',puff=0.004,r=0.04)
    a.cush(0,-0.02,0.32,w,1.98,0.22,'Bedding',puff=0.012,r=0.07)
    a.cush(0,1.08,0.12,w+0.20,0.11,1.05,'Fabric_Accent',puff=0.02,r=0.05)
    a.cush(0,-0.30,0.515,w+0.05,1.42,0.065,'Bedding',puff=0.02,r=0.03,seed=1)
    a.cush(0,-0.78,0.56,w+0.07,0.52,0.045,'Fabric_Main',puff=0.012,r=0.02,seed=2)
    for sx in((-1,1) if w>1.2 else (0,)):
        a.cush(sx*w/4,0.74,0.535,min(0.66,w-0.2),0.42,0.15,'Bedding',puff=0.05,r=0.07,seed=4)
        a.cush(sx*w/4,0.50,0.56,min(0.52,w-0.3),0.16,0.34,'Fabric_Main' if w>1.2 else 'Bedding',puff=0.05,r=0.07,seed=6)
def nightstand(ox,oy,rot):
    a=At(ox,oy,rot,'nightstand'); a.box(0,0,0.06,0.45,0.40,0.42,'Wood',bev=0.01)
    a.cyl(0,0,0.48,0.07,0.02,'Metal'); a.cyl(0,0,0.50,0.012,0.22,'Metal',seg=8); a.cyl(0,0,0.70,0.11,0.17,'Light_Emit',r2=0.08)
def downlight(x,y): fu.cyl(x,y,CEIL-0.016,0.055,0.006,'Light_Emit',seg=16); lights.append((x,y))
lights=[]
# -- salon: lounge by the front glazing, second seating + TV wall, dining at the back-left
fu.box(-6.35,-4.75,Z,3.6,2.6,0.012,'Rug',bev=0.004,seg=1)
sofa(-6.35,-3.35,180,L=2.6); sofa(-8.15,-4.9,-90,L=2.0,tag='sofa2')   # on the west wall, facing east into the room (rot 90 faced the wall)
fu.box(-1.75,-5.0,Z,2.4,3.0,0.012,'Rug',bev=0.004,seg=1)
sofa(-2.75,-5.0,-90,L=2.2,tag='sofa3')
a=At(0.02,-5.0,0,'tv'); a.box(0.16,0,0.95,0.04,1.55,0.88,'Screen',bev=0.006,seg=1)
a=At(-6.9,0.45,0,'dining'); a.box(0,0,0.71,2.4,1.05,0.05,'Wood',bev=0.012)
for sx in(-1,1): a.box(sx*0.85,0,0,0.09,0.75,0.71,'Wood',bev=0.01)
for dx in(-0.6,0.6):
    fu.cyl(-6.9+dx,0.45,Z+1.75,0.004,CEIL-Z-1.75,'Metal',seg=6); fu.cyl(-6.9+dx,0.45,Z+1.55,0.20,0.22,'Metal',r2=0.06); fu.cyl(-6.9+dx,0.45,Z+1.545,0.17,0.006,'Light_Emit')
    lights.append((-6.9+dx,0.45,1.45,60))
a=At(-4.2,-1.12,0,'sideboard'); a.box(0,0,0.12,1.5,0.42,0.62,'Wood',bev=0.01)
fu.box(-8.84,-4.2,Z+1.05,0.03,1.7,1.1,'Art',bev=0.004,seg=1); fu.box(-8.855,-4.2,Z+1.02,0.03,1.78,1.16,'Frame',bev=0.004,seg=1)
for x0 in(-8.72,-1.95):                                   # sheer curtain stacks at the ends of the front glazing
    for i in range(9): fu.box(x0+i*0.085,-7.0+(0.03 if i%2 else -0.03),Z+0.02,0.10,0.07,HEAD+0.25,'Curtain',bev=0.03,smooth=True,seg=3)
# -- master bedroom (13.6 m2), bedroom 2 (12.2 m2), twin bedroom (12.9 m2)
bed(-5.3,3.45,180,w=1.8); nightstand(-6.5,2.52,180); nightstand(-4.1,2.52,180)
fu.box(-5.3,4.1,Z,2.6,2.0,0.012,'Rug',bev=0.004,seg=1)
bed(-5.75,10.25,90,w=1.6,tag='bed2'); nightstand(-6.6,11.4,90); nightstand(-6.6,9.1,90)
bed(-0.95,11.25,-90,w=1.0,tag='bed3a'); bed(-0.95,12.95,-90,w=1.0,tag='bed3b'); nightstand(-0.1,12.1,-90)
# -- kitchen (13.7 m2)
a=At(0,0,0,'kitchen')
a.box(-0.05,5.93,0.10,3.5,0.60,0.78,'Cabinet',bev=0.006,seg=1); a.box(-0.05,5.92,0.88,3.54,0.64,0.04,'Stone',bev=0.006,seg=1)
a.box(-1.62,5.93,0.0,0.62,0.62,2.2,'Cabinet',bev=0.006,seg=1)
a.box(0.1,4.25,0.10,1.9,0.85,0.78,'Cabinet',bev=0.006,seg=1); a.box(0.1,4.25,0.88,2.0,0.95,0.04,'Stone',bev=0.006,seg=1)
# -- bathroom vanity (4.6 m2 room)
a=At(-5.4,7.85,0,'vanity'); a.box(0,0,0.35,1.2,0.48,0.45,'Wood',bev=0.008); a.box(0,0,0.80,1.24,0.5,0.03,'Stone',bev=0.006,seg=1)
# -- downlights (also the bake's interior light sources)
for x,y in [(-2.8,y) for y in (2.6,4.4,6.2,8.0,9.6)]+[(-5.3,3.2),(-5.3,5.2),(-5.2,9.2),(-5.2,11.2),(-1.8,11.2),(-1.8,12.9),(-0.9,3.7),(1.0,3.7),(-0.9,5.3),(1.0,5.3),
            (-5.4,7.3),(-1.0,7.2),(-1.0,9.2),(-4.1,0.8),(-3.0,-4.0),(-1.2,-3.6),(-1.2,-6.4),(-4.6,-2.4),(-7.6,-2.2),(-0.1,-1.4)]: downlight(x,y)
furn=fu.finish(); glass=gl.finish()
wallsbuf=walls.buffer(-0.01)
for tag,p in placed:
    a=p.intersection(wallsbuf).area
    if a>0.003: print('CLASH with wall:',tag,round(a,3),[round(v,2) for v in p.bounds])

# ---------------- scanned props (Poly Haven, CC0) : keep their own textures, lighting baked per vertex ----------------
PREP='/home/user/alia/assets/prep/'; SRC={}; parts=[]
def desel():
    for x in bpy.context.view_layer.objects: x.select_set(False)
def load(aid,dec):
    if aid in SRC: return SRC[aid]
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PREP}{aid}/{aid}.gltf')
    new=[o for o in bpy.data.objects if o not in before]; ms=[o for o in new if o.type=='MESH']
    for o in ms:
        mw=o.matrix_world.copy(); o.parent=None; o.matrix_world=Matrix(); o.data.transform(mw)
        if mw.determinant()<0: o.data.flip_normals()
    for o in new:
        if o.type!='MESH': bpy.data.objects.remove(o,do_unlink=True)
    desel()
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active=ms[0]
    if len(ms)>1: bpy.ops.object.join()
    o=ms[0]; o.name='src_'+aid
    for m in o.data.materials:
        if not m.name.startswith('P_'): m.name='P_'+m.name
    if dec<1:
        md=o.modifiers.new('d','DECIMATE'); md.ratio=dec; md.delimit={'UV'}; bpy.ops.object.modifier_apply(modifier='d')
    v=np.array([p.co[:] for p in o.data.vertices]); print('asset',aid,'size',np.round(v.max(0)-v.min(0),2),'zmin',round(v[:,2].min(),3),'tris',sum(len(p.vertices)-2 for p in o.data.polygons))
    SRC[aid]=o; return o
def place(aid,x,y,rot=0,z=0.0,scale=1.0,dec=1.0):
    s0=load(aid,dec); o=s0.copy(); o.data=s0.data.copy(); C.objects.link(o)
    o.location=(x,y,Z+z); o.rotation_mode='XYZ'; o.rotation_euler=(0,0,math.radians(rot)); o.scale=(scale,)*3; parts.append(o)
    bpy.context.view_layer.update(); bb=[o.matrix_world@Vector(c) for c in o.bound_box]; print('placed',aid,[round(min(v[i] for v in bb),2) for i in(0,1)],[round(max(v[i] for v in bb),2) for i in(0,1)])
place('coffee_table_round_01',-6.2,-4.9,scale=0.85)
place('mid_century_lounge_chair',-4.5,-5.8,-115)
place('side_table_tall_01',-3.55,-6.45); place('ceramic_vase_03',-3.55,-6.45,z=0.76,dec=0.4)
place('modern_coffee_table_01',-1.55,-5.0,0)
place('modern_arm_chair_01',-1.5,-3.15,0)
place('modern_wooden_cabinet',-0.03,-5.0,-90,dec=0.6)
for i in(-1,0,1): place('dining_chair_02',-6.9+i*0.72,0.45-0.72,180,dec=0.22); place('dining_chair_02',-6.9+i*0.72,0.45+0.72,0,dec=0.22)
place('dining_chair_02',-6.9-1.42,0.45,-90,dec=0.22); place('dining_chair_02',-6.9+1.42,0.45,90,dec=0.22)
place('potted_plant_01',-8.35,-6.5,20,scale=1.25,dec=0.2)
place('potted_plant_02',-0.35,-6.5,0,dec=0.3)
place('potted_plant_04',-4.65,-1.12,0,z=0.74,dec=0.5)
place('ceramic_vase_01',-3.8,-1.12,0,z=0.74,dec=0.4)
place('book_encyclopedia_set_01',-1.55,-4.7,100,z=0.39,scale=0.8,dec=0.06)
place('Ottoman_01',-5.3,4.9,0,scale=0.85)
for sx in(-0.45,0.35): place('bar_chair_round_01',0.1+sx,3.5,180,dec=0.6)
desel()
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); props=parts[0]; props.name='IntProps'
bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
for o in SRC.values(): bpy.data.objects.remove(o,do_unlink=True)
print('tris shell',len(shell.data.polygons),'furn',len(furn.data.polygons),'props',sum(len(p.vertices)-2 for p in props.data.polygons),'verts',len(props.data.vertices))

# ---------------- lightmap UVs ----------------
def unwrap(o,margin):
    for x in bpy.context.view_layer.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active=o
    o.data.uv_layers.active=o.data.uv_layers['LM']
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(50),island_margin=margin,area_weight=0.0,correct_aspect=True,scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
unwrap(shell,0.006); unwrap(furn,0.004)

# ---------------- lighting for bake / preview ----------------
w=bpy.data.worlds.new('Sky'); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.55,0.70,1.0,1); bg.inputs[1].default_value=2.2
sun=bpy.data.objects.new('BakeSun',bpy.data.lights.new('BakeSun','SUN')); sc.collection.objects.link(sun)
sun.data.energy=3.5; sun.data.angle=math.radians(1.5); sun.data.color=(1.0,0.93,0.82)
d=Vector((0.42,1.0,-0.50)).normalized(); sun.rotation_euler=d.to_track_quat('-Z','Y').to_euler()   # low sun from the front, slightly west (front taken as south)
for i,l in enumerate(lights):
    x,y=l[0],l[1]; zz=Z+l[2] if len(l)>2 else CEIL-0.12; pw=l[3] if len(l)>3 else 45
    L=bpy.data.lights.new(f'DL{i}','SPOT' if len(l)==2 else 'POINT'); L.energy=pw*(4 if len(l)==2 else 1); L.color=(1.0,0.84,0.66); L.shadow_soft_size=0.05
    if len(l)==2: L.spot_size=math.radians(110); L.spot_blend=0.6
    o=bpy.data.objects.new(L.name,L); o.location=(x,y,zz); sc.collection.objects.link(o)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=True
sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=4; sc.cycles.sample_clamp_indirect=8.0

if '--preview' in sys.argv:
    b=M('Glass').node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value=0.1
    for n,c in {'Wall':(.85,.83,.8),'Floor':(.55,.42,.3),'Fabric_Main':(.6,.58,.55),'Fabric_Accent':(.35,.25,.2),'Wood':(.3,.2,.13),'Metal':(.1,.1,.1),'Stone':(.8,.8,.78),'Rug':(.7,.66,.6),'Plant_Leaf':(.1,.3,.1),'Frame':(.05,.05,.05),'Screen':(.02,.02,.02),'Cabinet':(.8,.8,.78),'Curtain':(.9,.9,.88),'Bedding':(.9,.9,.9)}.items():
        M(n).node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
    cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera=cam
    sc.cycles.samples=32; sc.render.resolution_x,sc.render.resolution_y=960,600; sc.view_settings.exposure=1.2
    for n,(loc,tg,lens) in {'salon':((-3.4,-1.9,Z+1.55),(-7.2,-5.6,Z+0.6),17),'tv':((-7.6,-2.6,Z+1.55),(-0.8,-5.4,Z+0.6),17),'dining':((-4.3,-3.2,Z+1.5),(-7.2,0.8,Z+0.7),18),'bed':((-3.9,5.6,Z+1.55),(-5.6,3.2,Z+0.5),15),'kitchen':((-1.4,2.9,Z+1.55),(0.6,5.0,Z+0.7),15),'plan':((-4.2,-4.6,Z+16),(-4.2,-4.6,Z),62)}.items():
        if '--planonly' in sys.argv and n!='plan': continue
        if n=='plan':
            for nm in ('L2','L3','L4','Roof'): bpy.data.collections[nm].hide_render=True
            sh_c=shell.data; # hide ceiling for the plan view
            for p in sh_c.polygons:
                if sh_c.materials[p.material_index].name=='Ceiling': p.hide=True
            bm=bmesh.new(); bm.from_mesh(sh_c); bmesh.ops.delete(bm,geom=[fc for fc in bm.faces if fc.hide],context='FACES'); bm.to_mesh(sh_c); bm.free()
        cam.location=loc; dd=Vector(tg)-Vector(loc); cam.rotation_euler=dd.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
        sc.render.filepath=INT+f'prev_{n}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()

# ---------------- bake lighting (irradiance only, neutral albedo) ----------------
def bake(o,name):
    img=bpy.data.images.new(name,LM_SIZE,LM_SIZE,float_buffer=True,alpha=False)
    for m in o.data.materials:
        nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0.42,0.36,0.30,1) if m.name.startswith('Floor') else (0.72,0.71,0.69,1)
        nd=nt.nodes.new('ShaderNodeTexImage'); nd.image=img; nt.nodes.active=nd
    for x in bpy.context.view_layer.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active=o; o.data.uv_layers.active=o.data.uv_layers['LM']
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},margin=4,use_clear=True)
    a=np.array(img.pixels[:],dtype=np.float32).reshape(LM_SIZE,LM_SIZE,4)[::-1,:,:3]
    np.save(INT+name+'.npy',a); print('baked',name,'mean',a.mean(),'p99',np.percentile(a,99))
if '--nobake' not in sys.argv:
    glass.hide_render=True; sc.cycles.samples=SAMPLES
    if '--furn-only' not in sys.argv and '--props-only' not in sys.argv: bake(shell,'lm_shell')
    if '--props-only' not in sys.argv: bake(furn,'lm_furn')
    me=props.data; ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); me.color_attributes.active_color=ca; me.color_attributes.render_color_index=0
    desel(); props.select_set(True); bpy.context.view_layer.objects.active=props
    sc.render.bake.target='VERTEX_COLORS'; sc.cycles.samples=PROP_SAMPLES
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'})
    a=np.zeros(len(me.vertices)*4,dtype=np.float32); ca.data.foreach_get('color',a); a=a.reshape(-1,4)
    print('baked props mean',a[:,:3].mean(),'p99',np.percentile(a[:,:3],99))
    a[:,:3]=np.clip(a[:,:3]/PROP_K,0,1); a[:,3]=1; ca.data.foreach_set('color',a.ravel())
    json.dump({'scale':PROP_K},open(INT+'props_scale.json','w'))
# ---------------- export ----------------
for o in (shell,furn,glass):
    o.data.uv_layers['UV0'].active_render=True; o.data.uv_layers.active=o.data.uv_layers['UV0']
desel()
for o in (shell,furn,glass): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=INT+'interior.glb',export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT',export_image_format='NONE')
desel(); props.select_set(True)
bpy.ops.export_scene.gltf(filepath=INT+'props.glb',export_format='GLB',use_selection=True,export_apply=True,export_materials='EXPORT',export_image_format='AUTO',
                          export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_tangents=False)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'alia3868_interior.blend')
print('done')
