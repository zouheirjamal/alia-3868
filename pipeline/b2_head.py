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
OUT=os.path.join(ROOT,'out')+'/'; INT=OUT+'interior/'      # ROOT is set by b2_build.py
plan=json.load(open(os.path.join(ROOT,'pipeline','plan.json'))); f=plan['floors']['typical']
Z,H,SLAB=9.80,3.20,0.30; CEIL=Z+H-SLAB   # Block B floor 2
SILL,HEAD,HEAD_DOOR,RAIL=0.90,2.40,2.20,1.10
BB=box(-9.8,-12,2.2,15)                    # Block B slice of the typical floor
LM_SIZE=2048; SAMPLES=64; PROP_SAMPLES=192; PROP_K=4.0
bpy.ops.wm.open_mainfile(filepath=OUT+'alia3868_grey.blend')
sc=bpy.context.scene
if 'Units' in bpy.data.collections:
    for ob in list(bpy.data.collections['Units'].objects): bpy.data.objects.remove(ob,do_unlink=True)
# Floor 2: cut out only Block B's apartment (it is rebuilt as the interior); Blocks A and C stay whole,
# so the views out of the windows show neighbouring floors with their slabs and ceilings.
import bmesh as _bm
for ob in list(bpy.data.collections['L2'].objects):
    if ob.type!='MESH': continue
    b=_bm.new(); b.from_mesh(ob.data)
    dead=[fc for fc in b.faces if -9.8<fc.calc_center_median().x<2.2 and -12<fc.calc_center_median().y<15]
    _bm.ops.delete(b,geom=dead,context='FACES'); b.to_mesh(ob.data); b.free()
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
sh.extrude(free.difference(BALC),Z-0.02,Z+0.002,'Floor',keep='top')   # 2 mm above the building slab's top face, which overlaps near x 2.2 and z-fought (dark patches)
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

