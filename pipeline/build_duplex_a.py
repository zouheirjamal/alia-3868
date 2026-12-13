"""Alia 3868 realism pass: Block A duplex (ground + first floor) -> textured shell + furniture + baked lightmaps.
Source for the layout and the look: ADIBUILD's "Duplex A" deck (plans with room sizes, renders of every room).
  FROM THE DECK: room uses and sizes, stair position (3.3 x 2.0 m in the north-west corner of the dining area), dining beside it,
    curved sofa + facing sofas in the salon, TV feature wall, U-shaped walnut kitchen, panelled living room, four bedrooms and
    their bed positions, garden 9.50 x 6.90 m, backyard 7.50 x 5.00 m, material palette.
  STILL ESTIMATED: all heights (ground 3.40 m, first floor 3.20 m, slab 0.30 m), window sills and heads, which lane of the stair
    is the lower flight, the exact furniture models (built from simple shapes, not the designer pieces in the renders).
Walls, windows and door openings come from the architect's CAD (plan.json). Helpers are taken from build_interior.py.
usage: python build_duplex_a.py [--preview [--only=<view>]] [--nobake]      (run after build_blender.py)"""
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
YARD = box(-22.65, 8.35, -15.15, 13.35); GARDEN = box(-22.65, -14.4, -13.15, -7.5)          # 7.50 x 5.00 m and 9.50 x 6.90 m (deck)
def UU(items, clip): return unary_union([shp(p) for p in items]).intersection(clip) if items else Polygon()
def wins(fl, kind, clip): return unary_union([shp(p) for w in fl['windows'] if w['type'] == kind for p in w['poly']]).intersection(clip)
wallsG = UU(fg['walls'], unary_union([DG, YARD.buffer(0.6)])); footG = UU(fg['footprint'], DG); hdrG = UU(fg['headers'], DG)
wallsM = UU(fm['walls'], DM); footM = UU(fm['footprint'], DM); hdrM = UU(fm['headers'], DM)
stdG, fullG, stdM, fullM = wins(fg, 'std', DG), wins(fg, 'full', DG), wins(fm, 'std', DM), wins(fm, 'full', DM)
VOIDF = [shp(r['poly'][0]) for r in fm['rooms'] if r['area'] > 60 and r['c'][0] < -9.8][0]   # open region of the mezzanine plan
STAIR = box(-22.32, 1.30, -19.05, 3.30); LANE = 2.30                                         # stair well (deck: 3.3 x 2.0 m), lanes split at y = 2.30
GAL = unary_union([box(-19.05, LANE, -18.7, 3.5), box(-18.75, 0.45, -17.55, 8.0)]).intersection(VOIDF)   # landing at the stair top + corridor (deck)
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
sh.extrude(mfloor.difference(wallsM), ZM - 0.02, ZM, 'Floor_Wood', keep='top')
sh.extrude(footM.difference(wallsM), CEIL_T - 0.01, CEIL_T, 'Ceiling', keep='bottom')
# garden and backyard (sizes from the deck): lawn, paving by the house, white boundary wall, low planting
for area, pav in ((GARDEN, box(-22.65, -9.7, -13.15, -7.5)), (YARD, box(-22.65, 8.35, -15.15, 9.3))):
    sh.extrude(area.difference(pav), -0.04, -0.02, 'Grass', keep='top'); sh.extrude(pav.difference(footG), -0.04, -0.015, 'Floor_Balcony', keep='top')
    ring = area.buffer(0.2, join_style=2).difference(area).difference(footG.buffer(0.3))
    sh.extrude(ring.difference(box(-30, -7.6, 0, 8.4)), -0.04, 2.6, 'Wall', keep='notbottom')
sh.extrude(box(-22.6, -14.35, -13.2, -14.0), -0.02, 0.7, 'Plant_Leaf', keep='notbottom')          # planting along the garden's far wall
for x in (-21.0, -19.0, -17.0, -15.0): sh.extrude(box(x - 0.06, -14.42, x + 0.06, -14.38), 1.55, 1.85, 'Light_Emit', keep='all')   # wall lights
for k in range(5): sh.extrude(box(-21.6 + k * 1.75, -11.9, -20.5 + k * 1.75, -11.3), -0.04, -0.012, 'Floor_Balcony', keep='top')   # stepping slabs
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
# ---- internal stair (deck): U-shaped, grey marble treads, closed white body and solid white balustrades ----
# Lower flight in the south lane rising west from the hall, half landing on the west wall, upper flight back east in the north lane.
# ASSUMED: which lane is the lower flight (read off the salon render), 19 risers for the assumed 3.40 m.
NR = 19; RISE = ZM / NR; GO = 0.28; XS = -19.05; XE = XS - 8 * GO; SY0, SY1 = 1.30, 3.28
def prism_y(mesh, pts, y0, y1, mat):                 # vertical slab: polygon in the x-z plane, from y0 to y1
    k = mesh.slot(mat); bm = mesh.bm; n = len(pts); fs = []
    a = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]
    for vs in [a, b[::-1]] + [[a[(i + 1) % n], a[i], b[i], b[(i + 1) % n]] for i in range(n)]:
        try: f_ = bm.faces.new(vs); f_.material_index = k; fs.append(f_)
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=fs)
def tread(x0, x1, y0, y1, zt):
    fu.extrude(box(x0, y0 - 0.05, x1, y1 + 0.05), 0.0, zt - 0.04, 'Wall', keep='all')        # body runs into the balustrades: no coincident faces
    fu.box((x0 + x1) / 2, (y0 + y1) / 2, zt - 0.04, x1 - x0 + 0.015, y1 - y0 - 0.004, 0.04, 'Stone_Dark', bev=0.004, seg=1)
for i in range(8):
    tread(XS - (i + 1) * GO, XS - i * GO, SY0 + 0.12, LANE - 0.06, RISE * (i + 1))            # lower flight
    tread(XE + i * GO, XE + (i + 1) * GO, LANE + 0.06, SY1 - 0.06, RISE * (11 + i))                  # upper flight
tread(-22.34, XE, SY0 + 0.12, LANE - 0.002, RISE * 9); tread(-22.34, XE, LANE + 0.002, SY1 - 0.06, RISE * 10)          # half landing in two levels (winders in the deck)
prism_y(fu, [(-22.3, 0), (XS, 0), (XS, RISE + 0.95), (XE, RISE * 9 + 0.95), (-22.3, RISE * 9 + 0.95)], SY0, SY0 + 0.12, 'Wall')   # balustrade towards the dining area
prism_y(fu, [(XE, 0), (XS + 0.012, 0), (XS + 0.012, ZM + 0.97), (XE, RISE * 11 + 0.97)], LANE - 0.06, LANE + 0.06, 'Wall')                          # spine wall between the flights
# solid white balustrade along the open edge of the first-floor landing and corridor
edge = void.exterior.intersection(mfloor.buffer(0.05)).difference(wallsM.buffer(0.12)).difference(box(XS - 0.12, LANE + 0.06, XS + 0.12, SY1 + 0.1))
fu.extrude(edge.buffer(0.05, cap_style=2), ZM - 0.29, ZM + 1.0, 'Wall', keep='all')
# closed entrance door (from the building lobby, east wall of the salon)
for q in polys(hdrG):
    if q.intersects(box(-16.6, -2.7, -16.0, -1.0)):
        x0, y0, x1, y1 = q.bounds; fu.box((x0 + x1) / 2, (y0 + y1) / 2, ZG, 0.05, (y1 - y0) - 0.02, HEAD_DOOR - 0.01, 'Wood', bev=0.004, seg=1)

# ---------------- furniture: layout and palette from the Duplex A deck; pieces are simple stand-ins for the designer models ----------------
exec(seg("placed=[]\nclass At", "def downlight"))                                 # At, sofa, chair, bed, nightstand
lights = []
def downlight(x, y, ceil): fu.cyl(x, y, ceil - 0.016, 0.055, 0.006, 'Light_Emit', seg=16); lights.append((x, y, ceil - 0.12, 180, 'SPOT'))
def rug(x, y, w, d, mat='Rug', dz=0.0): fu.box(x, y, Z + dz, w, d, 0.012, mat, bev=0.004, seg=1)
def curved_sofa(cx, cy, R, a0, a1, fab='Fabric_Main', n=6):
    D = 0.95
    for i in range(n):
        ang = math.radians(a0 + (a1 - a0) * (i + 0.5) / n); sg = 2 * R * math.sin(math.radians(abs(a1 - a0)) / (2 * n)) + 0.05
        a = At(cx + R * math.cos(ang), cy + R * math.sin(ang), math.degrees(ang) + 90)
        a.cush(0, 0.02, 0.04, sg, D - 0.04, 0.34, fab, puff=0.006, r=0.06, seed=i)
        a.cush(0, -0.10, 0.38, sg - 0.02, 0.74, 0.14, fab, puff=0.03, r=0.06, seed=i + 2)
        a.cush(0, -(D / 2 - 0.12), 0.10, sg + 0.02, 0.24, 0.62, fab, puff=0.02, r=0.08, seed=i + 5)
        if i in (1, 4): a.cush(0, -0.20, 0.54, 0.42, 0.14, 0.38, 'Fabric_Accent', puff=0.06, r=0.07, seed=i + 7)
def dchair(ox, oy, rot, fab='Fabric_Main', leg='Wood'):                          # rounded dining chair; seat faces local +y
    a = At(ox, oy, rot)
    a.cush(0, 0, 0.40, 0.50, 0.50, 0.10, fab, puff=0.02, r=0.05)
    a.cush(0, -0.21, 0.44, 0.52, 0.10, 0.36, fab, puff=0.03, r=0.05, seed=1)
    for sx in (-1, 1):
        for sy in (-1, 1): a.box(sx * 0.19, sy * 0.19, 0, 0.04, 0.04, 0.42, leg, bev=0.006, seg=1)
def bedx(ox, oy, rot, w, base, head, cover='Bedding', hh=1.05, tag='bed'):       # headboard at local +y
    a = At(ox, oy, rot, tag)
    a.cush(0, 0, 0.04, w + 0.10, 2.10, 0.28, base, puff=0.004, r=0.05)
    a.cush(0, -0.02, 0.32, w, 1.98, 0.22, 'Bedding', puff=0.012, r=0.07)
    a.cush(0, 1.10, 0.04, w + 0.5, 0.14, hh, head, puff=0.03, r=0.12)
    a.cush(0, -0.30, 0.515, w + 0.05, 1.42, 0.065, cover, puff=0.02, r=0.03, seed=1)
    for sx in ((-1, 1) if w > 1.2 else (0,)):
        a.cush(sx * w / 4, 0.74, 0.535, min(0.66, w - 0.2), 0.42, 0.15, 'Bedding', puff=0.05, r=0.07, seed=4)
    placed.append((tag, Polygon([a.w(sx * w / 2, sy * 1.05) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])))
def stand(ox, oy, mat='Black', r=0.24): fu.cyl(ox, oy, Z, r, 0.46, mat, seg=28); fu.cyl(ox, oy, Z + 0.46, 0.05, 0.10, 'Light_Emit', seg=12, r2=0.07)
def cabinet(x, y, w, d, h, mat, z0=0.0, lines=0, axis='x'):                      # block with dark shadow-gap lines on its long face
    fu.box(x, y, Z + z0, w, d, h, mat, bev=0.004, seg=1)
# ===== ground floor =====
Z = ZG
# --- salon west wall: white square-panel relief over both storeys, large red abstract canvas
ART = (-6.0, -3.4, 1.5, 4.5)                                   # y0, y1, z0, z1 of the canvas
for iy in range(13):
    for iz in range(10):
        yc = -6.72 + iy * 0.62; zc = 0.20 + iz * 0.62
        if yc > 1.15 or zc + 0.56 > CEIL_T - 0.05: continue
        if ART[0] - 0.3 < yc < ART[1] + 0.3 and ART[2] - 0.6 < zc < ART[3]: continue
        fu.box(-22.29, yc, zc, 0.03, 0.56, 0.56, 'Relief', bev=0.012, seg=1)
fu.box(-22.27, (ART[0] + ART[1]) / 2, ART[2], 0.04, ART[1] - ART[0], ART[3] - ART[2], 'Art', bev=0.004, seg=1)
# --- salon: curved light-grey sectional on layered round rugs, round ottoman
fu.cyl(-19.9, -4.7, Z, 2.0, 0.010, 'Rug_Burgundy', seg=64); fu.cyl(-19.55, -4.45, Z + 0.004, 1.45, 0.010, 'Rug_Pink', seg=64); fu.cyl(-20.2, -5.0, Z + 0.008, 1.0, 0.010, 'Rug', seg=64)
curved_sofa(-19.9, -4.7, 1.55, 135, 290)
fu.cyl(-19.75, -4.5, Z, 0.52, 0.36, 'Fabric_Main', seg=40, r2=0.50); placed.append(('ottoman', Point(-19.75, -4.5).buffer(0.5)))
# --- salon east bay: two modular sofas facing each other, walnut coffee table, TV feature wall on the east wall
BY = -4.95
rug(-15.45, BY, 3.3, 2.5, 'Rug'); rug(-15.45, BY - 0.75, 3.3, 0.16, 'Rug_Burgundy', 0.002); rug(-15.45, BY + 0.6, 3.3, 0.10, 'Rug_Pink', 0.002)
sofa(-15.5, BY + 1.5, 180, L=2.7, tag='sofa_n'); sofa(-15.5, BY - 1.5, 0, L=2.7, tag='sofa_s')
a = At(-15.5, BY, 0, 'coffee'); a.box(-0.25, 0, 0.0, 1.0, 0.75, 0.36, 'Wood', bev=0.008); a.box(0.45, 0.1, 0.0, 0.7, 0.6, 0.26, 'Bronze', bev=0.008)
fu.box(-13.665, BY, 0.0, 0.05, 1.7, CEIL_T - 0.05, 'Bronze', bev=0.004, seg=1)                       # tall bronze panel
fu.box(-13.70, BY, 1.25, 0.04, 1.5, 0.85, 'Screen', bev=0.006, seg=1)
fu.box(-13.80, BY, 0.36, 0.34, 3.6, 0.06, 'Stone', bev=0.008, seg=1)                                # low ledge
for dy in (-1.75, -1.25, 1.25, 1.75): fu.box(-13.635, BY + dy, 0.0, 0.012, 0.02, CEIL_T - 0.05, 'Black', bev=0.0, seg=1)   # shadow gaps in the white panels
fu.box(-13.66, -3.12, 0.0, 0.05, 0.36, CEIL_T - 0.05, 'Panel_Oak', bev=0.004, seg=1); fu.box(-13.66, -6.8, 0.0, 0.05, 0.3, CEIL_T - 0.05, 'Panel_Oak', bev=0.004, seg=1)
# --- dining beside the stair: dark oval table for 8, cream chairs, pendant cluster, walnut sideboard
DX, DY = -20.75, -0.9
a = At(DX, DY, 0, 'dining'); a.box(0, 0, 0.70, 2.5, 1.1, 0.05, 'Cabinet_Dark', bev=0.02, seg=3)
fu.cyl(DX - 0.7, DY, Z, 0.16, 0.70, 'Cabinet_Dark', seg=20, r2=0.10); fu.cyl(DX + 0.7, DY, Z, 0.16, 0.70, 'Cabinet_Dark', seg=20, r2=0.10)
for ox in (-0.75, 0.0, 0.75): dchair(DX + ox, DY - 0.82, 0); dchair(DX + ox, DY + 0.82, 180)
dchair(DX - 1.5, DY, -90); dchair(DX + 1.5, DY, 90)
for k, (dx, dy, hz) in enumerate(((-0.45, 0.1, 2.25), (0.15, -0.15, 2.0), (0.6, 0.2, 2.4))):
    fu.cyl(DX + dx, DY + dy, Z + hz + 0.03, 0.003, CEIL_T - hz - 0.03, 'Metal', seg=6)
    tmp_r = 0.34 - 0.04 * k; fu.cyl(DX + dx, DY + dy, Z + hz, tmp_r, 0.03, 'Bronze', seg=28, r2=tmp_r * 0.7); fu.ball(DX + dx, DY + dy, Z + hz - 0.05, 0.07, 'Light_Emit')
    lights.append((DX + dx, DY + dy, hz - 0.2, 60, 'POINT'))
a = At(-20.6, 1.05, 0, 'sideboard'); a.box(0, 0, 0.0, 2.0, 0.42, 0.82, 'Wood', bev=0.008)
# --- entrance: marble console in front of the WC block
a = At(-17.35, -0.42, 0, 'console'); a.box(0, 0, 0.0, 1.5, 0.36, 0.86, 'Stone', bev=0.008); fu.box(-17.35, -0.22, 0.0, 1.9, 0.03, CEIL_G, 'Panel_Oak', bev=0.003, seg=1)
for x0 in (-21.25, -15.9):                                                                      # sheers over both storeys at the ends of the front glazing
    for i in range(9): fu.box(x0 + i * 0.085, -6.98 + (0.03 if i % 2 else -0.03), Z + 0.02, 0.10, 0.07, ZM + HEAD + 0.2, 'Curtain', bev=0.03, smooth=True, seg=3)
# --- living room (back left): oak-panelled walls, beige L-shaped sofa, marble block table, TV over a burgundy console
fu.box(-22.315, 5.75, 0.0, 0.03, 4.3, CEIL_G, 'Panel_Oak', bev=0.003, seg=1); fu.box(-18.49, 6.65, 0.0, 0.03, 2.5, CEIL_G, 'Panel_Oak', bev=0.003, seg=1)
for dy in (-0.25, 0.25): fu.cyl(-22.28, 5.4 + dy, 1.75, 0.2, 0.03, 'Wood', seg=28)
sofa(-21.72, 5.55, 90, L=3.0, fab='Fabric_Accent', tag='sofa_l1'); sofa(-20.25, 7.42, 180, L=1.7, fab='Fabric_Accent', tag='sofa_l2', pillows=False)
a = At(-20.3, 5.5, 0, 'coffee_l'); a.box(0, 0, 0.0, 0.65, 1.4, 0.30, 'Stone', bev=0.01)
rug(-20.4, 5.6, 2.6, 2.8)
fu.box(-18.52, 6.6, 1.2, 0.04, 1.2, 0.7, 'Screen', bev=0.006, seg=1); a = At(-18.69, 6.6, 0, 'console_l'); a.box(0, 0, 0.32, 0.34, 2.0, 0.26, 'Rug_Burgundy', bev=0.008)
# --- kitchen (back middle): U-shape, walnut base units, beige wall units, stone top, black oven tower
a = At(0, 0, 0, 'kitchen')
a.box(-16.47, 7.60, 0.10, 3.70, 0.60, 0.78, 'Wood', bev=0.006, seg=1); a.box(-16.47, 7.59, 0.88, 3.72, 0.62, 0.04, 'Stone', bev=0.006, seg=1)        # under the window, sink
a.box(-18.05, 6.3, 0.10, 0.60, 1.9, 0.78, 'Wood', bev=0.006, seg=1); a.box(-18.04, 6.3, 0.88, 0.62, 1.92, 0.04, 'Stone', bev=0.006, seg=1)        # west run with the hob
a.box(-18.04, 6.2, 0.925, 0.50, 0.60, 0.006, 'Black', bev=0.002, seg=1); a.box(-17.74, 6.2, 0.18, 0.02, 0.60, 0.60, 'Black', bev=0.004, seg=1)
a.box(-16.0, 3.93, 0.0, 3.0, 0.62, 2.35, 'Wood', bev=0.006, seg=1); a.box(-16.6, 4.25, 0.9, 0.6, 0.02, 0.9, 'Black', bev=0.004, seg=1)             # tall units and oven on the south wall
fu.box(-18.18, 6.3, 1.50, 0.34, 1.9, 0.80, 'Cabinet', bev=0.006, seg=1)
for x, wd in ((-17.9, 0.8), (-15.1, 0.9)): fu.box(x, 7.73, 1.50, wd, 0.34, 0.80, 'Cabinet', bev=0.006, seg=1)
fu.box(-16.47, 7.905, 0.92, 3.7, 0.02, 0.56, 'Stone', bev=0.002, seg=1)                                                                           # splashback
# --- maid's room, guest WC
bedx(-13.55, 5.66, 0, 0.9, 'Fabric_Accent', 'Fabric_Accent', tag='bed_maid')
a = At(-17.1, 1.75, 0, 'vanity'); a.box(0, 0.25, 0.35, 0.9, 0.42, 0.45, 'Wood', bev=0.008); a.box(0, 0.25, 0.80, 0.94, 0.44, 0.03, 'Stone', bev=0.006, seg=1)
# --- backyard: lawn, concrete outdoor counter with a shelf, round table with four chairs
a = At(-17.0, 12.95, 0, 'bbq'); a.box(0, 0, 0.0, 2.6, 0.6, 0.9, 'Concrete', bev=0.01); fu.box(-17.0, 13.18, 1.45, 2.8, 0.25, 0.05, 'Wood', bev=0.006, seg=1)
fu.cyl(-20.7, 10.9, Z, 0.07, 0.72, 'Cabinet_Dark', seg=12); fu.cyl(-20.7, 10.9, Z + 0.72, 0.6, 0.04, 'Concrete', seg=36)
for k in range(4): ang = math.radians(45 + 90 * k); dchair(-20.7 + 0.95 * math.cos(ang), 10.9 + 0.95 * math.sin(ang), math.degrees(ang) + 90, fab='Fabric_Grey', leg='Cabinet_Dark')
# --- front garden: outdoor sofa against the planting, dining table for six on the paving
sofa(-17.9, -13.2, 0, L=3.2, fab='Fabric_Main', tag='sofa_out')
a = At(-17.9, -10.9, 0, 'table_out'); a.box(0, 0, 0.70, 2.2, 0.95, 0.05, 'Concrete', bev=0.01)
for sx in (-0.9, 0.9): a.box(sx, 0, 0, 0.08, 0.7, 0.70, 'Concrete', bev=0.01)
for ox in (-0.7, 0.0, 0.7): dchair(-17.9 + ox, -10.9 - 0.78, 0, fab='Fabric_Grey', leg='Cabinet_Dark'); dchair(-17.9 + ox, -10.9 + 0.78, 180, fab='Fabric_Grey', leg='Cabinet_Dark')
for x, y in [(-20.6, -5.6), (-18.4, -5.6), (-20.6, -3.2), (-18.4, -3.2), (-15.0, -6.2), (-15.0, -3.9), (-20.8, -0.9), (-17.6, -1.7)]: downlight(x, y, CEIL_T)        # double-height zone
for x, y in [(-18.6, 1.6), (-18.6, 3.0), (-20.4, 4.7), (-20.4, 6.8), (-17.4, 4.9), (-15.7, 4.9), (-17.4, 6.8), (-15.7, 6.8), (-13.7, 5.6), (-17.1, 0.6), (-17.1, 1.8)]: downlight(x, y, CEIL_G)
nG = len(placed)
# ===== first floor =====
Z = ZM
# --- master bedroom 1 (north-east, 3.95 x 4.80): mauve bed on the east wall, round bronze panel, black round side tables, beige wardrobe wall
bedx(-15.97, 11.8, -90, 1.8, 'Fabric_Burgundy', 'Fabric_Burgundy', cover='Fabric_Blush', hh=1.15, tag='bed_m1')
fu.box(-14.895, 11.8, Z + 0.9, 0.03, 1.7, 1.7, 'Bronze', bev=0.4, seg=6)
stand(-15.15, 13.05); stand(-15.15, 10.55)
rug(-16.3, 11.8, 2.8, 2.8)
a = At(-18.47, 11.2, 0, 'wardrobe_m1'); a.box(0, 0, 0, 0.6, 3.6, 2.5, 'Cabinet', bev=0.006, seg=1)
# --- master bedroom 2 (north-west): white bed on the west wall, walnut dado with white relief above, walnut wardrobe
fu.box(-22.385, 11.55, Z, 0.03, 3.9, 1.15, 'Wood', bev=0.003, seg=1)
for iy in range(6):
    for iz in range(2): fu.box(-22.385, 9.95 + iy * 0.64, Z + 1.25 + iz * 0.64, 0.03, 0.58, 0.58, 'Relief', bev=0.012, seg=1)
bedx(-21.3, 11.55, 90, 1.6, 'Fabric_Main', 'Fabric_Main', hh=1.0, tag='bed_m2')
stand(-22.1, 12.7, 'Relief', 0.2); stand(-22.1, 10.4, 'Relief', 0.2)
rug(-21.0, 11.55, 2.6, 2.6)
a = At(-19.34, 12.3, 0, 'wardrobe_m2'); a.box(0, 0, 0, 0.58, 2.0, 2.5, 'Wood', bev=0.006, seg=1)
# --- bedroom with twin beds (west, 3.45 x 3.75): heads on the south wall, blush channel panel, dark wardrobe
for k in range(11): fu.cushion(-22.2 + 0.31 * k, 3.62, Z + 0.05, 0.29, 0.07, 1.25, 'Fabric_Blush', puff=0.012, r=0.03, seed=k)
bedx(-21.65, 4.75, 180, 0.9, 'Fabric_Grey', 'Fabric_Blush', cover='Fabric_Grey', hh=0.5, tag='bed_t1'); bedx(-20.15, 4.75, 180, 0.9, 'Fabric_Grey', 'Fabric_Blush', cover='Fabric_Grey', hh=0.5, tag='bed_t2')
a = At(-20.9, 3.92, 0, 'stand_t'); a.box(0, 0, 0.0, 0.42, 0.40, 0.50, 'Fabric_Grey', bev=0.03, seg=3)
a = At(-20.1, 7.0, 0, 'wardrobe_t'); a.box(0, 0, 0, 1.7, 0.55, 2.5, 'Cabinet_Dark', bev=0.006, seg=1)
for y0 in (3.6, 6.55):
    for i in range(7): fu.box(-22.3 + (0.03 if i % 2 else -0.03), y0 + i * 0.08, Z + 0.02, 0.07, 0.09, HEAD + 0.2, 'Curtain', bev=0.03, smooth=True, seg=3)
# --- bedroom (east, 3.95 x 3.50): beige bed, walnut desk panel
bedx(-13.55, 4.75, 180, 1.6, 'Fabric_Accent', 'Fabric_Accent', hh=0.9, tag='bed_e')
a = At(-14.75, 3.9, 0, 'ns_e1'); a.box(0, 0, 0.1, 0.45, 0.4, 0.32, 'Wood', bev=0.01)
fu.box(-15.9, 5.5, Z, 0.03, 2.6, 1.1, 'Wood', bev=0.003, seg=1); a = At(-15.6, 5.9, 0, 'desk'); a.box(0, 0, 0.70, 0.55, 1.4, 0.05, 'Wood', bev=0.008)
dchair(-15.05, 5.9, 90, fab='Fabric_Grey', leg='Wood')
fu.box(-13.6, 3.64, Z + 1.35, 0.6, 0.03, 0.8, 'Art', bev=0.004, seg=1)
for x, y in [(-16.9, 9.0), (-16.9, 11.0), (-16.9, 12.9), (-15.2, 12.0), (-20.6, 10.4), (-20.6, 12.6), (-20.9, 4.6), (-20.9, 6.3), (-18.15, 1.4), (-18.15, 3.6),
             (-18.15, 5.6), (-18.15, 7.3), (-14.2, 4.4), (-14.2, 6.0), (-16.75, 4.9), (-21.2, 8.2), (-15.6, 8.8)]: downlight(x, y, CEIL_T)
furn = fu.finish(); glass = gl.finish()
for i, (tag, p) in enumerate(placed):
    aa = p.intersection((wallsG if i < nG else wallsM).buffer(-0.01)).area
    if aa > 0.003: print('CLASH with wall:', tag, round(aa, 3), [round(v, 2) for v in p.bounds])

# ---------------- scanned plants and small objects (Poly Haven, CC0) ----------------
exec(seg("PREP=", "place('coffee_table_round_01'"))                                # desel, load, place
PREP = os.environ.get('ALIA_ASSETS') or os.path.join(os.path.dirname(ROOT), 'assets', 'prep') + '/'
if not os.path.isdir(PREP): PREP = os.path.join(ROOT, 'assets', 'prep') + '/'
Z = ZG
place('potted_plant_01', -21.75, -2.75, 20, scale=1.5, dec=0.2); place('potted_plant_01', -21.8, -6.6, 140, scale=1.2, dec=0.2)
place('potted_plant_02', -14.0, -6.75, 0, dec=0.3); place('potted_plant_02', -21.9, 9.3, 60, scale=1.3, dec=0.3); place('potted_plant_02', -15.8, 9.2, 10, scale=1.3, dec=0.3)
place('potted_plant_01', -14.0, -8.6, 70, scale=1.4, dec=0.2)
place('potted_plant_04', -17.8, -0.42, 0, z=0.86, dec=0.5); place('ceramic_vase_01', -16.95, -0.42, 0, z=0.86, dec=0.4)
place('ceramic_vase_03', -20.1, 1.05, 0, z=0.82, dec=0.4); place('ceramic_vase_01', -21.0, 1.05, 30, z=0.82, dec=0.4)
place('book_encyclopedia_set_01', -15.75, BY, 100, z=0.36, scale=0.8, dec=0.06)
Z = ZM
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
    M('Glass').node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.1
    for n, c in {'Wall': (.85, .83, .8), 'Floor': (.55, .42, .3), 'Fabric_Main': (.6, .58, .55), 'Fabric_Accent': (.35, .25, .2), 'Wood': (.3, .2, .13), 'Metal': (.1, .1, .1),
                 'Stone': (.8, .8, .78), 'Rug': (.7, .66, .6), 'Plant_Leaf': (.1, .3, .1), 'Frame': (.05, .05, .05), 'Screen': (.02, .02, .02), 'Cabinet': (.8, .8, .78),
                 'Curtain': (.9, .9, .88), 'Bedding': (.9, .9, .9), 'Grass': (.2, .4, .15), 'Floor_Balcony': (.6, .6, .58), 'Floor_Wood': (.6, .45, .3), 'Stone_Dark': (.25, .25, .27),
                 'Panel_Oak': (.7, .55, .38), 'Bronze': (.6, .5, .38), 'Relief': (.92, .9, .87), 'Fabric_Burgundy': (.45, .28, .28), 'Fabric_Blush': (.88, .8, .76), 'Fabric_Grey': (.4, .4, .42),
                 'Rug_Burgundy': (.42, .18, .18), 'Rug_Pink': (.8, .65, .6), 'Cabinet_Dark': (.12, .12, .13), 'Black': (.03, .03, .03), 'Concrete': (.6, .6, .58), 'Art': (.55, .15, .15)}.items():
        M(n).node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    sc.cycles.samples = 28; sc.render.resolution_x, sc.render.resolution_y = 960, 640; sc.view_settings.exposure = 1.2
    only = [a[7:] for a in sys.argv if a.startswith('--only=')]
    V = {'salon': ((-16.9, -1.6, 1.6), (-20.8, -5.2, 1.2), 15), 'stair': ((-16.2, -5.6, 1.6), (-20.6, 1.2, 2.6), 14), 'tv': ((-19.6, -4.9, 1.6), (-13.7, -4.95, 1.6), 14),
         'dining': ((-18.3, -3.4, 1.6), (-21.0, 0.4, 1.0), 15), 'living': ((-18.8, 7.3, 1.6), (-21.4, 5.0, 0.8), 13), 'kitchen': ((-14.9, 4.9, 1.6), (-17.6, 7.2, 0.9), 13),
         'm1': ((-18.0, 9.3, ZM + 1.6), (-15.6, 12.2, ZM + 0.6), 14), 'twin': ((-19.5, 6.3, ZM + 1.6), (-21.2, 4.2, ZM + 0.5), 14), 'gallery': ((-18.1, 3.0, ZM + 1.6), (-20.0, -5.0, 0.6), 14),
         'garden': ((-14.2, -8.3, 1.6), (-19.5, -13.0, 0.6), 16), 'planG': ((-17.9, -0.5, 2.95), None, 0), 'planM': ((-17.9, 3.4, ZM + 2.75), None, 0)}
    for n, (loc, tg, lens) in V.items():
        if only and n not in only: continue
        cam.location = loc
        if tg is None:
            cam.data.type = 'ORTHO'; cam.data.ortho_scale = 29.5 if n == 'planG' else 22.5; cam.rotation_euler = (0, 0, 0); cam.data.clip_start = 0.01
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
    if '--props-only' not in sys.argv:
        if '--furn-only' not in sys.argv: bake(shell, 'lm_shell')
        LM_SIZE = 4096; bake(furn, 'lm_furn')          # many small cushions and panels: the furniture needs the finer map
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
