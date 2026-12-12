"""Alia 3868 realism pass: Block A duplex (ground + mezzanine) -> textured shell + furniture + baked lightmaps.
Everything here is ESTIMATED:
  - heights are the assumed constants of build_blender.py (ground 3.40 m, mezzanine 3.20 m, slab 0.30 m);
  - room uses are guessed from the plan shapes and from ADIBUILD's Duplex B sheet (no Duplex A sheet exists);
  - the internal stair (straight flight on the west wall) and the gallery that links it to the bedroom corridor are invented:
    the plan data has no stair and no floor edge inside the double-height room;
  - garden 65 m2 and backyard 40 m2 are drawn as plain rectangles of those areas.
Helpers (Mesh, furniture, props loader, bake) are taken from build_interior.py so both interiors stay in step.
usage: python build_duplex_a.py [--preview] [--nobake]      (run after build_blender.py)"""
import bpy, bmesh, json, math, sys, os
import numpy as np
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('ALIA_ROOT') or os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'out') + '/'; INT = OUT + 'duplex_a/'; os.makedirs(INT, exist_ok=True)
plan = json.load(open(os.path.join(HERE, 'plan.json'))); fg = plan['floors']['ground']; fm = plan['floors']['mezzanine']
ZG, ZM, TOP, SLAB = 0.0, 3.40, 6.60, 0.30
CEIL_G, CEIL_T = ZM - SLAB, TOP - SLAB
SILL, HEAD, HEAD_DOOR, RAIL = 0.90, 2.40, 2.20, 1.10
LM_SIZE = 2048; SAMPLES = 64; PROP_SAMPLES = 192; PROP_K = 4.0
Z = ZG; CEIL = CEIL_G; BB = box(-23, -15, -12.5, 14.5); f = fg          # globals the shared helpers expect

SRC_ = open(os.path.join(HERE, 'build_interior.py')).read()
def seg(a, b):
    assert SRC_.count(a) == 1 and SRC_.count(b) == 1, (a, b)
    return SRC_[SRC_.index(a):SRC_.index(b)]

bpy.ops.wm.open_mainfile(filepath=OUT + 'alia3868_grey.blend')
sc = bpy.context.scene
for n in ('G', 'M', 'Units', 'Site'):          # the grey shell of these levels would coincide with the interior surfaces
    if n in bpy.data.collections:
        for ob in list(bpy.data.collections[n].objects): bpy.data.objects.remove(ob, do_unlink=True)
C = bpy.data.collections.new('Interior'); sc.collection.children.link(C)
exec(seg("def shp(p)", "# ---------------- shell ----------------"))          # shp, polys, M, Mesh

# ---------------- plan regions ----------------
SAL = unary_union([box(-22.9, -7.7, -16.22, 3.5), box(-16.5, -7.7, -13.25, -2.75)])        # double-height room incl. its east bay
DG = unary_union([SAL, box(-22.9, 3.2, -12.55, 8.4)])                                       # ground: + rooms at the back
DM = unary_union([SAL, box(-22.9, 3.2, -12.55, 14.3)])                                      # mezzanine: + bedrooms (overhang the backyard)
YARD = box(-22.65, 8.35, -13.3, 12.7); GARDEN = box(-22.65, -14.6, -13.3, -7.5)            # 40 m2 and 65 m2 (areas from the sales sheet)
def UU(items, clip): return unary_union([shp(p) for p in items]).intersection(clip) if items else Polygon()
def wins(fl, kind, clip): return unary_union([shp(p) for w in fl['windows'] if w['type'] == kind for p in w['poly']]).intersection(clip)
wallsG = UU(fg['walls'], unary_union([DG, YARD.buffer(0.6)])); footG = UU(fg['footprint'], DG); hdrG = UU(fg['headers'], DG)
wallsM = UU(fm['walls'], DM); footM = UU(fm['footprint'], DM); hdrM = UU(fm['headers'], DM)
stdG, fullG, stdM, fullM = wins(fg, 'std', DG), wins(fg, 'full', DG), wins(fm, 'std', DM), wins(fm, 'full', DM)
VOIDF = [shp(r['poly'][0]) for r in fm['rooms'] if r['area'] > 60 and r['c'][0] < -9.8][0]   # open region of the mezzanine plan
GAL = unary_union([box(-22.4, 2.05, -17.55, 3.5), box(-18.75, 0.45, -17.55, 8.0)]).intersection(VOIDF)   # ESTIMATED gallery
void = VOIDF.difference(GAL).buffer(0)
mfloor = footM.difference(void).buffer(0)                                                    # mezzanine slab (walls included)
print('ground free %.1f m2, mezzanine floor %.1f m2, void %.1f m2' % (footG.difference(wallsG).area, mfloor.difference(wallsM).area, void.area))

# ---------------- shell ----------------
sh = Mesh('IntShell')
under = mfloor.buffer(0.005)
def up(g, z0, mat='Wall', keep='sides'):                 # ground element: stops under the mezzanine slab, else runs to the mezzanine level
    sh.extrude(g.intersection(under), z0, CEIL_G, mat, keep=keep if keep != 'notbottom' else 'sides')
    sh.extrude(g.difference(under), z0, ZM, mat, keep=keep)
up(wallsG, ZG, keep='notbottom')
up(hdrG, ZG + HEAD_DOOR, keep='nottop'); sh.extrude(stdG, ZG, ZG + SILL, 'Wall', keep='notbottom'); up(unary_union([stdG, fullG]), ZG + HEAD, keep='nottop')
sh.extrude(wallsM, ZM, CEIL_T, 'Wall', keep='sides')
sh.extrude(hdrM, ZM + HEAD_DOOR, CEIL_T, 'Wall', keep='nottop'); sh.extrude(stdM, ZM, ZM + SILL, 'Wall', keep='notbottom')
sh.extrude(unary_union([stdM, fullM]), ZM + HEAD, CEIL_T, 'Wall', keep='nottop')
sh.extrude(footG.difference(wallsG), ZG - 0.02, ZG, 'Floor', keep='top')
sh.extrude(mfloor, CEIL_G, ZM - 0.02, 'Ceiling', keep='nottop')                               # slab: soffit + edge towards the void
sh.extrude(mfloor.difference(wallsM), ZM - 0.02, ZM, 'Floor', keep='top')
sh.extrude(footM.difference(wallsM), CEIL_T - 0.01, CEIL_T, 'Ceiling', keep='bottom')
# garden and backyard (ESTIMATED rectangles), boundary walls and hedges so the windows look onto something
for area, pav in ((GARDEN, box(-22.65, -10.2, -13.3, -7.5)), (YARD, YARD)):
    sh.extrude(area.difference(pav), -0.04, -0.02, 'Grass', keep='top'); sh.extrude(pav.difference(footG), -0.04, -0.015, 'Floor_Balcony', keep='top')
    ring = area.buffer(0.2, join_style=2).difference(area).difference(footG.buffer(0.3))
    sh.extrude(ring.difference(box(-30, -7.6, 0, 8.4)), -0.04, 2.0, 'Wall', keep='notbottom')
    hedge = area.difference(area.buffer(-0.55, join_style=2)).difference(box(-30, -8.6, 0, 9.3)).buffer(-0.04)
    sh.extrude(hedge, -0.02, 1.7, 'Plant_Leaf', keep='notbottom')
shell = sh.finish()

# ---------------- glass, frames, void balustrade ----------------
gl = Mesh('IntGlass'); fu = Mesh('IntFurn')
def pane(g): return unary_union([q.buffer(-0.08) if q.buffer(-0.08).area > 0.01 else q for q in polys(g)])
def glazing(std, full, z):
    gl.extrude(pane(std), z + SILL, z + HEAD, 'Glass'); gl.extrude(pane(full), z, z + HEAD, 'Glass')
    for g, lo in ((std, z + SILL), (full, z)):
        for q in polys(g):
            r = q.minimum_rotated_rectangle; cs = list(r.exterior.coords)[:4]
            e = [(Vector(cs[i]), Vector(cs[(i + 1) % 4])) for i in range(4)]; e.sort(key=lambda ab: -(ab[1] - ab[0]).length)
            a, b = e[0]; c, d = e[1]; p0 = (a + d) / 2; p1 = (b + c) / 2; L = (p1 - p0).length
            if L < 0.3: continue
            ang = math.atan2((p1 - p0).y, (p1 - p0).x); n = max(1, round(L / 1.5))
            for i in range(n + 1):
                p = p0.lerp(p1, i / n); fu.box(p.x, p.y, lo, 0.06, 0.07, z + HEAD - lo, 'Frame', rot=ang, bev=0.004, seg=1)
            m = (p0 + p1) / 2
            for zz in (lo, z + HEAD - 0.05): fu.box(m.x, m.y, zz, L, 0.07, 0.05, 'Frame', rot=ang, bev=0.004, seg=1)
glazing(stdG, fullG, ZG); glazing(stdM, fullM, ZM)
# ---- ESTIMATED internal stair: one straight flight up the west wall, landing on the gallery at y = 2.05 ----
NR = 19; RISE = ZM / NR; GO = 0.28; SX0, SX1 = -22.28, -21.22; SY1 = 2.05; SY0 = SY1 - GO * (NR - 1)
for i in range(NR - 1):
    y = SY0 + i * GO; zt = RISE * (i + 1)
    fu.box((SX0 + SX1) / 2, y + GO / 2, zt - 0.045, SX1 - SX0, GO + 0.02, 0.045, 'Stone', bev=0.006, seg=1)
    fu.extrude(box(SX0, y, SX1 - 0.02, y + GO), max(0.0, zt - 0.32), zt - 0.045, 'Wall', keep='all')
def ribbon(mesh, a, b, w, mat):                      # sloped strip between two 3D points, w high, both sides
    k = mesh.slot(mat); vs = [mesh.bm.verts.new(p) for p in (a, b, (b[0], b[1], b[2] + w), (a[0], a[1], a[2] + w))]
    for order in (vs, vs[::-1]):
        try: mesh.bm.faces.new(order).material_index = k
        except ValueError: pass
ribbon(gl, (SX1, SY0, RISE), (SX1, SY1, ZM), 1.0, 'Glass_Rail')
fu.extrude(LineString([(SX1, SY0), (SX1, SY0 + 0.05)]).buffer(0.02, cap_style=2), 0, RISE + 1.0, 'Frame', keep='all')
# glass balustrade along the open edge of the gallery
edge = void.exterior.intersection(mfloor.buffer(0.05)).difference(wallsM.buffer(0.12)).difference(box(SX0 - 0.1, SY1 - 0.2, SX1 + 0.06, SY1 + 0.2))
gl.extrude(edge.buffer(0.012, cap_style=2), ZM, ZM + RAIL, 'Glass_Rail'); fu.extrude(edge.buffer(0.02, cap_style=2), ZM + RAIL, ZM + RAIL + 0.035, 'Frame')
# closed entrance door (from the building lobby, east wall of the salon)
for q in polys(hdrG):
    if q.intersects(box(-16.6, -2.7, -16.0, -1.0)):
        x0, y0, x1, y1 = q.bounds; fu.box((x0 + x1) / 2, (y0 + y1) / 2, ZG, 0.05, (y1 - y0) - 0.02, HEAD_DOOR - 0.01, 'Wood', bev=0.004, seg=1)

# ---------------- furniture (layout ESTIMATED; pattern follows ADIBUILD's Duplex B sheet) ----------------
exec(seg("placed=[]\nclass At", "def downlight"))                                 # At, sofa, chair, bed, nightstand
lights = []
def downlight(x, y, ceil): fu.cyl(x, y, ceil - 0.016, 0.055, 0.006, 'Light_Emit', seg=16); lights.append((x, y, ceil - 0.12, 180, 'SPOT'))
def rug(x, y, w, d): fu.box(x, y, Z, w, d, 0.012, 'Rug', bev=0.004, seg=1)
def art(x, y, z, w, h, axis):
    if axis == 'x': fu.box(x, y, Z + z, 0.03, w, h, 'Art', bev=0.004, seg=1); fu.box(x + (0.012 if x > -18 else -0.012), y, Z + z - 0.03, 0.03, w + 0.08, h + 0.06, 'Frame', bev=0.004, seg=1)
    else: fu.box(x, y, Z + z, w, 0.03, h, 'Art', bev=0.004, seg=1); fu.box(x, y + 0.012, Z + z - 0.03, w + 0.08, 0.03, h + 0.06, 'Frame', bev=0.004, seg=1)
# ===== ground =====
Z = ZG
# salon (double height): lounge by the front glazing
rug(-19.55, -4.95, 3.9, 3.2)
sofa(-21.72, -5.0, 90, L=2.6); sofa(-19.45, -3.15, 180, L=2.6, tag='sofa2')
art(-22.275, -5.0, 1.3, 2.2, 1.4, 'x')
# TV corner in the east bay
rug(-15.2, -5.1, 2.4, 3.0)
sofa(-16.35, -5.1, 90, L=2.2, tag='sofa3')
a = At(-13.62, -5.1, 0, 'tv'); a.box(-0.02, 0, 0.95, 0.04, 1.55, 0.88, 'Screen', bev=0.006, seg=1)
# dining for 8 under the pendants
a = At(-19.8, -0.35, 0, 'dining'); a.box(0, 0, 0.71, 1.05, 2.4, 0.05, 'Wood', bev=0.012)
for sy in (-1, 1): a.box(0, sy * 0.85, 0, 0.75, 0.09, 0.71, 'Wood', bev=0.01)
for dy in (-0.6, 0.6):
    fu.cyl(-19.8, -0.35 + dy, Z + 1.78, 0.004, CEIL_T - 1.78, 'Metal', seg=6); fu.cyl(-19.8, -0.35 + dy, Z + 1.56, 0.22, 0.24, 'Metal', r2=0.06)
    fu.cyl(-19.8, -0.35 + dy, Z + 1.555, 0.19, 0.006, 'Light_Emit'); lights.append((-19.8, -0.35 + dy, 1.46, 70, 'POINT'))
a = At(-17.35, -0.42, 0, 'console'); a.box(0, 0, 0.12, 1.5, 0.38, 0.66, 'Wood', bev=0.01)      # entrance console on the WC block
for x0 in (-21.25, -15.9):                                                                      # sheer curtain stacks, two storeys
    for i in range(9): fu.box(x0 + i * 0.085, -6.98 + (0.03 if i % 2 else -0.03), Z + 0.02, 0.10, 0.07, ZM + HEAD + 0.2, 'Curtain', bev=0.03, smooth=True, seg=3)
# living room (back left, onto the backyard)
rug(-20.4, 5.6, 2.8, 2.4)
sofa(-20.5, 3.98, 0, L=2.4, tag='sofa4')
a = At(-22.27, 5.9, 0, 'tv2'); a.box(0.02, 0, 0.95, 0.04, 1.3, 0.75, 'Screen', bev=0.006, seg=1); a.box(0.2, 0, 0.14, 0.4, 1.8, 0.36, 'Wood', bev=0.01)
# kitchen (back middle)
a = At(0, 0, 0, 'kitchen')
a.box(-16.45, 7.62, 0.10, 3.3, 0.60, 0.78, 'Cabinet', bev=0.006, seg=1); a.box(-16.45, 7.61, 0.88, 3.34, 0.64, 0.04, 'Stone', bev=0.006, seg=1)
a.box(-14.83, 6.3, 0.0, 0.62, 1.3, 2.2, 'Cabinet', bev=0.006, seg=1)
a.box(-16.6, 5.55, 0.10, 1.9, 0.85, 0.78, 'Cabinet', bev=0.006, seg=1); a.box(-16.6, 5.55, 0.88, 2.0, 0.95, 0.04, 'Stone', bev=0.006, seg=1)
# maid's room, guest WC
bed(-13.55, 5.66, 0, w=0.9, tag='bed_maid')
a = At(-17.1, 1.75, 0, 'vanity'); a.box(0, 0.25, 0.35, 0.9, 0.42, 0.45, 'Wood', bev=0.008); a.box(0, 0.25, 0.80, 0.94, 0.44, 0.03, 'Stone', bev=0.006, seg=1)
for x, y in [(-20.6, -5.4), (-18.4, -5.4), (-20.6, -3.0), (-18.4, -3.0), (-15.0, -6.2), (-15.0, -4.0)]: downlight(x, y, CEIL_T)        # double-height zone
for x, y in [(-19.6, 2.7), (-17.4, -1.6), (-20.4, 4.7), (-20.4, 6.8), (-17.4, 4.4), (-15.7, 4.4), (-17.4, 6.6), (-15.7, 6.6), (-13.7, 5.6), (-17.1, 0.6), (-17.1, 1.8)]: downlight(x, y, CEIL_G)
nG = len(placed)
# ===== mezzanine =====
Z = ZM
bed(-15.97, 11.8, -90, w=1.8, tag='bed_master'); nightstand(-15.1, 13.0, -90); nightstand(-15.1, 10.6, -90)
rug(-16.2, 11.8, 2.6, 2.6)
a = At(-18.48, 11.6, 0, 'wardrobe'); a.box(0, 0, 0, 0.58, 2.4, 2.4, 'Wood', bev=0.006, seg=1)
bed(-21.3, 11.55, 90, w=1.6, tag='bed2'); nightstand(-22.15, 12.65, 90); nightstand(-22.15, 10.45, 90)
a = At(-19.34, 12.3, 0, 'wardrobe2'); a.box(0, 0, 0, 0.58, 2.0, 2.4, 'Wood', bev=0.006, seg=1)
bed(-20.85, 6.2, 0, w=1.6, tag='bed3'); nightstand(-21.95, 7.05, 0); nightstand(-19.75, 7.05, 0)
for y0 in (3.6, 6.55):                                                                           # curtains at the glazed west wall
    for i in range(7): fu.box(-22.05 + (0.03 if i % 2 else -0.03), y0 + i * 0.08, Z + 0.02, 0.07, 0.09, HEAD + 0.2, 'Curtain', bev=0.03, smooth=True, seg=3)
# study / fourth bedroom (use ASSUMED)
a = At(-14.0, 6.55, 0, 'desk'); a.box(0, 0, 0.71, 1.5, 0.6, 0.04, 'Wood', bev=0.008)
for sx in (-1, 1): a.box(sx * 0.7, 0, 0, 0.04, 0.55, 0.71, 'Metal', bev=0.004, seg=1)
sofa(-14.2, 4.13, 0, L=1.9, tag='sofa5')
art(-19.6, 3.47, 1.25, 1.6, 1.0, 'y')
for x, y in [(-16.9, 9.0), (-16.9, 11.0), (-16.9, 12.9), (-15.2, 12.0), (-20.6, 10.2), (-20.6, 12.4), (-20.6, 4.6), (-20.6, 6.3), (-18.15, 1.4), (-18.15, 3.6),
             (-18.15, 5.6), (-18.15, 7.3), (-20.4, 2.7), (-15.0, 4.4), (-15.0, 6.0), (-16.75, 4.9), (-21.2, 8.2), (-15.6, 8.8)]: downlight(x, y, CEIL_T)
furn = fu.finish(); glass = gl.finish()
for i, (tag, p) in enumerate(placed):
    aa = p.intersection((wallsG if i < nG else wallsM).buffer(-0.01)).area
    if aa > 0.003: print('CLASH with wall:', tag, round(aa, 3), [round(v, 2) for v in p.bounds])

# ---------------- scanned props (Poly Haven, CC0) ----------------
exec(seg("PREP=", "place('coffee_table_round_01'"))                                # desel, load, place
PREP = os.environ.get('ALIA_ASSETS') or os.path.join(os.path.dirname(ROOT), 'assets', 'prep') + '/'
if not os.path.isdir(PREP): PREP = os.path.join(ROOT, 'assets', 'prep') + '/'
Z = ZG
place('coffee_table_round_01', -19.6, -5.0, scale=0.85)
place('mid_century_lounge_chair', -17.75, -5.9, -70)
place('side_table_tall_01', -17.2, -6.75); place('ceramic_vase_03', -17.2, -6.75, z=0.76, dec=0.4)
place('modern_coffee_table_01', -15.2, -5.1, 0)
place('modern_wooden_cabinet', -13.9, -5.1, -90, dec=0.6)
place('modern_arm_chair_01', -15.1, -3.45, 0)
for oy in (-0.72, 0.0, 0.72): place('dining_chair_02', -19.8 - 0.74, -0.35 + oy, 90, dec=0.22); place('dining_chair_02', -19.8 + 0.74, -0.35 + oy, -90, dec=0.22)
place('dining_chair_02', -19.8, -0.35 + 1.5, 0, dec=0.22); place('dining_chair_02', -19.8, -0.35 - 1.5, 180, dec=0.22)
place('potted_plant_01', -21.75, -6.75, 20, scale=1.3, dec=0.2)
place('potted_plant_02', -13.95, -6.85, 0, dec=0.3)
place('potted_plant_04', -17.8, -0.42, 0, z=0.78, dec=0.5); place('ceramic_vase_01', -16.95, -0.42, 0, z=0.78, dec=0.4)
place('book_encyclopedia_set_01', -15.2, -4.8, 100, z=0.39, scale=0.8, dec=0.06)
place('modern_coffee_table_02', -20.4, 5.55, 0); place('ArmChair_01', -18.95, 6.3, -100, dec=0.5)
for sx in (-0.45, 0.35): place('bar_chair_round_01', -16.6 + sx, 4.8, 180, dec=0.6)
Z = ZM
place('Ottoman_01', -17.45, 11.8, 90, scale=0.85)
place('mid_century_lounge_chair', -21.3, 4.3, 150)
place('dining_chair_02', -14.0, 6.0, 0, dec=0.22)
place('potted_plant_02', -18.15, 0.95, 40, dec=0.3)
desel()
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); props = parts[0]; props.name = 'IntProps'
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in SRC.values(): bpy.data.objects.remove(o, do_unlink=True)
print('tris shell', len(shell.data.polygons), 'furn', len(furn.data.polygons), 'props', sum(len(p.vertices) - 2 for p in props.data.polygons))

# ---------------- lightmap UVs, lighting ----------------
exec(seg("def unwrap", "unwrap(shell"))
unwrap(shell, 0.006); unwrap(furn, 0.004)
w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.55, 0.70, 1.0, 1); bg.inputs[1].default_value = 2.2
sun = bpy.data.objects.new('BakeSun', bpy.data.lights.new('BakeSun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.5; sun.data.angle = math.radians(1.5); sun.data.color = (1.0, 0.93, 0.82)
d = Vector((0.42, 1.0, -0.50)).normalized(); sun.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()   # ASSUMED: front taken as south
for i, (x, y, zz, pw, kind) in enumerate(lights):
    L = bpy.data.lights.new(f'DL{i}', kind); L.energy = pw; L.color = (1.0, 0.84, 0.66); L.shadow_soft_size = 0.05
    if kind == 'SPOT': L.spot_size = math.radians(110); L.spot_blend = 0.6
    o = bpy.data.objects.new(L.name, L); o.location = (x, y, zz if kind == 'SPOT' else ZG + zz); sc.collection.objects.link(o)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 4; sc.cycles.sample_clamp_indirect = 8.0

if '--preview' in sys.argv:
    M('Glass').node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.1; M('Glass_Rail').node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.15
    for n, c in {'Wall': (.85, .83, .8), 'Floor': (.55, .42, .3), 'Fabric_Main': (.6, .58, .55), 'Fabric_Accent': (.35, .25, .2), 'Wood': (.3, .2, .13), 'Metal': (.1, .1, .1),
                 'Stone': (.8, .8, .78), 'Rug': (.7, .66, .6), 'Plant_Leaf': (.1, .3, .1), 'Frame': (.05, .05, .05), 'Screen': (.02, .02, .02), 'Cabinet': (.8, .8, .78),
                 'Curtain': (.9, .9, .88), 'Bedding': (.9, .9, .9), 'Grass': (.2, .4, .15), 'Floor_Balcony': (.6, .6, .58)}.items():
        M(n).node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    sc.cycles.samples = 28; sc.render.resolution_x, sc.render.resolution_y = 960, 640; sc.view_settings.exposure = 1.2
    only = [a[7:] for a in sys.argv if a.startswith('--only=')]
    V = {'salon': ((-17.0, -1.9, 1.6), (-20.6, -5.2, 1.0), 15), 'up': ((-15.0, -6.3, 1.6), (-20.5, 1.5, 3.4), 14), 'dining': ((-17.6, -3.6, 1.6), (-20.6, 0.2, 0.8), 16),
         'gallery': ((-18.1, 2.7, ZM + 1.6), (-19.5, -5.0, 0.6), 14), 'master': ((-18.2, 9.2, ZM + 1.6), (-15.5, 12.3, ZM + 0.6), 14), 'kitchen': ((-15.0, 4.2, 1.6), (-17.3, 7.3, 0.8), 14),
         'planG': ((-17.9, 0.5, 2.95), None, 0), 'planM': ((-17.9, 3.4, ZM + 2.75), None, 0)}
    for n, (loc, tg, lens) in V.items():
        if only and n not in only: continue
        cam.location = loc
        if tg is None:
            cam.data.type = 'ORTHO'; cam.data.ortho_scale = 23.5 if n == 'planG' else 22.5; cam.rotation_euler = (0, 0, 0); cam.data.clip_start = 0.01
            sc.render.resolution_x, sc.render.resolution_y = 760, 1100
        else:
            cam.data.type = 'PERSP'; dd = Vector(tg) - Vector(loc); cam.rotation_euler = dd.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
            sc.render.resolution_x, sc.render.resolution_y = 960, 640
        sc.render.filepath = INT + f'prev_{n}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()

# ---------------- bake lighting (irradiance only, neutral albedo) and export ----------------
exec(seg("def bake(o,name):", "if '--nobake'"))
if '--nobake' not in sys.argv:
    glass.hide_render = True; sc.cycles.samples = SAMPLES
    if '--props-only' not in sys.argv: bake(shell, 'lm_shell'); bake(furn, 'lm_furn')
    me = props.data; ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = ca; me.color_attributes.render_color_index = 0
    desel(); props.select_set(True); bpy.context.view_layer.objects.active = props
    sc.render.bake.target = 'VERTEX_COLORS'; sc.cycles.samples = PROP_SAMPLES
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'})
    a = np.zeros(len(me.vertices) * 4, dtype=np.float32); ca.data.foreach_get('color', a); a = a.reshape(-1, 4)
    a[:, :3] = np.clip(a[:, :3] / PROP_K, 0, 1); a[:, 3] = 1; ca.data.foreach_set('color', a.ravel())
    json.dump({'scale': PROP_K}, open(INT + 'props_scale.json', 'w'))
for o in (shell, furn, glass):
    o.data.uv_layers['UV0'].active_render = True; o.data.uv_layers.active = o.data.uv_layers['UV0']
desel()
for o in (shell, furn, glass): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=INT + 'interior.glb', export_format='GLB', use_selection=True, export_apply=True, export_materials='EXPORT', export_image_format='NONE')
desel(); props.select_set(True)
bpy.ops.export_scene.gltf(filepath=INT + 'props.glb', export_format='GLB', use_selection=True, export_apply=True, export_materials='EXPORT', export_image_format='AUTO',
                          export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_tangents=False)
bpy.ops.wm.save_as_mainfile(filepath=OUT + 'alia3868_duplex_a.blend')
print('done')
