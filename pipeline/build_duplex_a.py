"""Alia 3868 realism pass: Block A duplex (ground + first floor) -> textured shell + furniture + baked lightmaps.
Source for the layout and the look: ADIBUILD's "Duplex A" deck (plans with room sizes, renders of every room).
  FROM THE DECK: room uses and sizes, stair position (3.3 x 2.0 m in the north-west corner of the dining area), dining beside it,
    curved sofa + facing sofas in the salon, TV feature wall, U-shaped walnut kitchen, panelled living room, four bedrooms and
    their bed positions, garden 9.50 x 6.90 m, backyard 7.50 x 5.00 m, material palette.
  STILL ASSUMED (no source): all heights (ground 3.40 m, first floor 3.20 m, slab 0.30 m), window sills and heads, door heads,
    the transom and head heights of the double-height front glazing, riser height. Furniture is built from simple shapes.
  Audited against the deck on 13 Dec 2026 (docs/audit-duplex-a/): positions are read off its rendered plans.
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
DM = unary_union([SAL, box(-22.9, 3.2, -12.55, 14.3), box(-12.6, 3.3, -12.0, 7.3)])          # first floor: + bedrooms; the last box keeps the east bedroom's east wall (x -12.31)
YARD = box(-22.40, 8.35, -14.85, 13.35)             # backyard 7.50 x 5.00 m (deck text), placed on the rendered plan
GARDEN = box(-22.75, -15.4, -13.25, -7.5)          # garden 9.50 wide; the deck's 6.90 m depth runs from the bay line (y -8.5) to y -15.4 on the rendered plan
def UU(items, clip): return unary_union([shp(p) for p in items]).intersection(clip) if items else Polygon()
def wins(fl, kind, clip): return unary_union([shp(p) for w in fl['windows'] if w['type'] == kind for p in w['poly']]).intersection(clip)
wallsG = UU(fg['walls'], unary_union([DG, YARD.buffer(0.6)])); footG = UU(fg['footprint'], DG); hdrG = UU(fg['headers'], DG)
wallsM = UU(fm['walls'], DM); footM = UU(fm['footprint'], DM); hdrM = UU(fm['headers'], DM)
stdG, fullG, stdM, fullM = wins(fg, 'std', DG), wins(fg, 'full', DG), wins(fm, 'std', DM), wins(fm, 'full', DM)
# Door openings the deck's plans draw where the extracted walls are solid or too narrow (found in the audit's door check):
# guest WC and living room (ground); master 1 lobby and east bedroom (first floor). The cut wall becomes a door head.
for _lv, _cuts in (('G', [box(-17.92, 1.42, -17.68, 2.14), box(-19.26, 3.05, -18.98, 3.80)]), ('M', [box(-17.86, 6.90, -17.64, 7.75), box(-17.86, 5.95, -17.64, 6.85)])):
    _c = unary_union(_cuts)
    if _lv == 'G': hdrG = unary_union([hdrG, wallsG.intersection(_c)]); wallsG = wallsG.difference(_c)
    else: hdrM = unary_union([hdrM, wallsM.intersection(_c)]); wallsM = wallsM.difference(_c)
# From the deck, absent from the extracted CAD walls: the east wall of master bedroom 1, and window W4 in its bathroom.
wallsM = unary_union([wallsM, box(-14.88, 8.55, -14.50, 12.55)])
W4 = box(-14.86, 7.37, -14.52, 7.99); wallsM = wallsM.difference(W4); stdM = unary_union([stdM, W4])          # ASSUMED sill 0.90 / head 2.40 like the other windows
VOIDF = [shp(r['poly'][0]) for r in fm['rooms'] if r['area'] > 60 and r['c'][0] < -9.8][0]   # open region of the mezzanine plan
STAIR = box(-22.45, 1.23, -19.06, 3.24); LANE = 2.24                                         # stair well and lane split, measured on the deck's first-floor plan
GAL = unary_union([box(-22.5, 0.66, -17.55, 1.23), box(-19.06, 0.66, -17.55, 3.5), box(-18.75, 0.66, -17.55, 8.0)]).intersection(VOIDF)   # deck: floor strip south of the stair, landing, corridor; edge to the void at y 0.66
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
FRONT = fullG.intersection(box(-30, -7.6, 0, -6.6))          # front glazing of the double-height salon
up(hdrG, ZG + HEAD_DOOR, keep='nottop'); sh.extrude(stdG, ZG, ZG + SILL, 'Wall', keep='notbottom'); up(unary_union([stdG, fullG.difference(FRONT)]), ZG + HEAD, keep='nottop')
sh.extrude(wallsM, ZM, CEIL_T, 'Wall', keep='sides')
sh.extrude(hdrM, ZM + HEAD_DOOR, CEIL_T, 'Wall', keep='nottop'); sh.extrude(stdM, ZM, ZM + SILL, 'Wall', keep='notbottom')
sh.extrude(unary_union([stdM, fullM]), ZM + HEAD, CEIL_T, 'Wall', keep='nottop')
sh.extrude(footG.difference(wallsG), ZG - 0.02, ZG, 'Floor', keep='top')
sh.extrude(mfloor, CEIL_G, ZM - 0.02, 'Ceiling', keep='nottop')                               # slab: soffit + edge towards the void
sh.extrude(mfloor.difference(wallsM), ZM - 0.02, ZM, 'Floor_Wood', keep='top')
sh.extrude(footM.difference(wallsM), CEIL_T - 0.01, CEIL_T, 'Ceiling', keep='bottom')
# garden and backyard: lawn, paving where the rendered plan shows it, white boundary wall
for area, pav in ((GARDEN, box(-22.6, -15.0, -19.2, -8.5)), (YARD, box(-16.2, 8.35, -14.85, 13.35))):
    sh.extrude(area.difference(pav), -0.04, -0.02, 'Grass', keep='top'); sh.extrude(pav.difference(footG), -0.04, -0.015, 'Floor_Balcony', keep='top')
    ring = area.buffer(0.2, join_style=2).difference(area).difference(footG.buffer(0.3))
    sh.extrude(ring.difference(box(-30, -7.6, 0, 8.4)), -0.04, 2.6, 'Wall', keep='notbottom')
sh.extrude(box(-22.3, 12.55, -15.7, 13.1), -0.02, 0.6, 'Plant_Leaf', keep='notbottom')              # planter along the backyard's north wall (rendered plan)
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
gl.extrude(pane(FRONT), ZG + HEAD, ZM, 'Glass')          # renders: double-height glass. ASSUMED: transoms at 2.40 m and 3.40 m, head at 5.80 m
# front corners: the rendered plan shows curved corner glazing; the extracted outline leaves two 0.5 m gaps there. ASSUMED straight glass closes them.
for gx0, gx1 in ((-21.86, -21.34), (-14.62, -14.11)): gl.extrude(box(gx0, -7.70, gx1, -7.66), ZG, ZG + HEAD, 'Glass')
# ---- internal stair, from the deck's two plans: lower flight in the NORTH lane rising west from the hall (the ground plan
# draws tread lines only there), 3 winders on the west wall, upper flight back east in the south lane (up-arrow on both plans),
# 8 goings of 30 cm per flight -> 19 treads, 20 risers. Under the upper flight the ground plan shows a marble plinth.
# ASSUMED: riser 17 cm (20 risers over the assumed 3.40 m), plinth one riser high, balustrade heights.
NR = 20; RISE = ZM / NR; GO = 0.3025; XS = -19.06; XE = XS - 8 * GO; XW = -22.40; SY0, SY1 = 1.23, 3.24
def prism_y(mesh, pts, y0, y1, mat):                 # vertical slab: polygon in the x-z plane, from y0 to y1
    k = mesh.slot(mat); bm = mesh.bm; n = len(pts); fs = []
    a = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]
    for vs in [a, b[::-1]] + [[a[(i + 1) % n], a[i], b[i], b[(i + 1) % n]] for i in range(n)]:
        try: f_ = bm.faces.new(vs); f_.material_index = k; fs.append(f_)
        except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=fs)
def step(poly, zt, solid=True):
    fu.extrude(poly, 0.0 if solid else zt - 0.25, zt - 0.04, 'Wall', keep='all'); fu.extrude(poly.buffer(-0.003), zt - 0.04, zt, 'Stone_Dark', keep='all')
for i in range(8):
    step(box(XS - (i + 1) * GO, LANE + 0.06, XS - i * GO, SY1 + 0.04), RISE * (i + 1))                       # lower flight, north lane
    step(box(XE + i * GO, SY0 + 0.10, XE + (i + 1) * GO, LANE - 0.06), RISE * (12 + i), solid=False)         # upper flight, south lane
for k, tri in enumerate(([(XE, LANE), (XE, SY1 + 0.04), (XW, SY1 + 0.04)], [(XE, LANE), (XW, SY1 + 0.04), (XW, SY0)], [(XE, LANE), (XW, SY0), (XE, SY0)])):
    step(Polygon(tri), RISE * (9 + k))                                                                        # three winders
fu.extrude(box(XE, SY0, -19.0, LANE - 0.06), 0.0, RISE, 'Stone_Dark', keep='all')                             # marble plinth under the upper flight
prism_y(fu, [(XE, 0), (XS + 0.012, 0), (XS + 0.012, ZM + 0.97), (XE, RISE * 12 + 0.97)], LANE - 0.06, LANE + 0.06, 'Wall')      # spine wall between the flights
prism_y(fu, [(XW, RISE * 11 - 0.30), (XE, RISE * 12 - 0.30), (XS, ZM - 0.30), (XS, ZM + 0.97), (XE, RISE * 12 + 0.97), (XW, RISE * 11 + 0.97)], SY0, SY0 + 0.10, 'Wall')   # balustrade of the upper flight
# solid white balustrade along the open edge of the first floor (gallery strip, landing, corridor); open where the stair arrives
edge = unary_union([q.exterior for q in polys(void)]).intersection(mfloor.buffer(0.05)).difference(wallsM.buffer(0.12)).difference(box(XS - 0.12, SY0 + 0.10, XS + 0.12, LANE - 0.06))
fu.extrude(edge.buffer(0.05, cap_style=2), ZM - 0.29, ZM + 1.0, 'Wall', keep='all')
# closed entrance door (deck: opening in the east wall of the salon, y -2.30 .. -1.25, hinged at its north end)
for q in polys(hdrG):
    if q.intersects(box(-16.6, -2.7, -16.0, -1.0)):
        x0, y0, x1, y1 = q.bounds; fu.box((x0 + x1) / 2, (y0 + y1) / 2, ZG, 0.05, (y1 - y0) - 0.02, HEAD_DOOR - 0.01, 'Wood', bev=0.004, seg=1)

# ---------------- furniture: positions read off the deck's rendered plans (metres, +-5 cm); finishes from the renders.
# Pieces are simple stand-ins for the designer models. Where the rendered plan and a render disagree, the plan is followed.
exec(seg("placed=[]\nclass At", "def downlight"))                                 # At, sofa, chair, bed, nightstand
# sofa(x, y, rot): the seat faces south at rot 180, north at 0, EAST at -90 and WEST at 90. A sofa on a west wall needs -90.
lights = []
def downlight(x, y, ceil): fu.cyl(x, y, ceil - 0.016, 0.055, 0.006, 'Light_Emit', seg=16); lights.append((x, y, ceil - 0.12, 180, 'SPOT'))
def rug(x, y, w, d, mat='Rug', dz=0.0): fu.box(x, y, Z + dz, w, d, 0.012, mat, bev=0.004, seg=1)
def curved_sofa(cx, cy, R, a0, a1, fab='Fabric_Main', n=6):
    D = 0.80
    for i in range(n):
        ang = math.radians(a0 + (a1 - a0) * (i + 0.5) / n); sg = 2 * R * math.sin(math.radians(abs(a1 - a0)) / (2 * n)) + 0.05
        a = At(cx + R * math.cos(ang), cy + R * math.sin(ang), math.degrees(ang) + 90)
        a.cush(0, 0.02, 0.04, sg, D - 0.04, 0.34, fab, puff=0.006, r=0.06, seed=i)
        a.cush(0, -0.08, 0.38, sg - 0.02, 0.60, 0.14, fab, puff=0.03, r=0.06, seed=i + 2)
        a.cush(0, -(D / 2 - 0.12), 0.10, sg + 0.02, 0.24, 0.62, fab, puff=0.02, r=0.08, seed=i + 5)
def dchair(ox, oy, rot, fab='Fabric_Main', leg='Wood'):                          # rounded dining chair; seat faces local +y
    a = At(ox, oy, rot)
    a.cush(0, 0, 0.40, 0.50, 0.50, 0.10, fab, puff=0.02, r=0.05)
    a.cush(0, -0.21, 0.44, 0.52, 0.10, 0.36, fab, puff=0.03, r=0.05, seed=1)
    for sx in (-1, 1):
        for sy in (-1, 1): a.box(sx * 0.19, sy * 0.19, 0, 0.04, 0.04, 0.42, leg, bev=0.006, seg=1)
def lounge(ox, oy, rot, fab):                                                     # rounded lounge chair; seat faces local +y
    a = At(ox, oy, rot)
    a.cush(0, 0, 0.0, 0.80, 0.78, 0.40, fab, puff=0.03, r=0.18); a.cush(0, -0.30, 0.30, 0.78, 0.20, 0.42, fab, puff=0.04, r=0.10, seed=1)
    for sx in (-1, 1): a.cush(sx * 0.33, -0.02, 0.30, 0.16, 0.66, 0.24, fab, puff=0.03, r=0.07, seed=2)
def bedx(ox, oy, rot, w, base, head, cover='Bedding', hh=1.05, hw=0.5, tag='bed', Lb=2.04):   # headboard at local +y; w and Lb are the outer size
    a = At(ox, oy, rot, tag); w = w - 0.06
    a.cush(0, 0, 0.04, w + 0.06, Lb, 0.28, base, puff=0.004, r=0.05)
    a.cush(0, -0.02, 0.32, w, Lb - 0.08, 0.22, 'Bedding', puff=0.012, r=0.07)
    a.cush(0, Lb / 2 + 0.05, 0.04, w + hw, 0.12, hh, head, puff=0.03, r=0.10)
    a.cush(0, -0.30, 0.515, w + 0.04, Lb - 0.64, 0.065, cover, puff=0.02, r=0.03, seed=1)
    for sx in ((-1, 1) if w > 1.3 else (0,)):
        a.cush(sx * w / 4, 0.72, 0.535, min(0.66, w - 0.2), 0.42, 0.15, 'Bedding', puff=0.05, r=0.07, seed=4)
    placed.append((tag, Polygon([a.w(sx * w / 2, sy * Lb / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])))
def stand(ox, oy, mat='Black', r=0.18): fu.cyl(ox, oy, Z, r, 0.46, mat, seg=28)
def door(hx, hy, ang, w):                                                         # leaf drawn open: from the hinge, along `ang` (deg)
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    fu.box(hx + c * w / 2, hy + sn * w / 2, Z, w, 0.04, HEAD_DOOR - 0.01, 'Wood', rot=math.radians(ang), bev=0.004, seg=1)
def wc(x, y, rot):                                                                # bowl faces local +y, cistern at the wall
    a = At(x, y, rot, 'wc'); a.box(0, -0.24, 0.0, 0.38, 0.16, 0.82, 'Ceramic', bev=0.02); a.cush(0, 0.06, 0.0, 0.36, 0.48, 0.40, 'Ceramic', puff=0.0, r=0.14)
def basin(x, y, w, d, rot=0):
    a = At(x, y, rot, 'basin'); a.box(0, 0, 0.40, w, d, 0.40, 'Wood', bev=0.008); a.box(0, 0, 0.80, w + 0.02, d + 0.02, 0.04, 'Stone', bev=0.006, seg=1)
    a.box(0, 0, 0.84, min(w, 0.45) - 0.08, min(d, 0.45) - 0.08, 0.02, 'Ceramic', bev=0.008, seg=1)
def shower(x0, y0, x1, y1): fu.box((x0 + x1) / 2, (y0 + y1) / 2, Z, x1 - x0, y1 - y0, 0.03, 'Stone', bev=0.004, seg=1)
# ===== ground floor =====
Z = ZG
# --- salon west wall (renders): white square-panel relief over both storeys, large red abstract canvas
ART = (-6.0, -3.4, 1.5, 4.5)
for iy in range(13):
    for iz in range(10):
        yc = -6.72 + iy * 0.62; zc = 0.20 + iz * 0.62
        if yc > 1.05 or zc + 0.56 > CEIL_T - 0.05: continue
        if ART[0] - 0.3 < yc < ART[1] + 0.3 and ART[2] - 0.6 < zc < ART[3]: continue
        fu.box(-22.33, yc, zc, 0.03, 0.56, 0.56, 'Relief', bev=0.012, seg=1)
fu.box(-22.31, (ART[0] + ART[1]) / 2, ART[2], 0.04, ART[1] - ART[0], ART[3] - ART[2], 'Art', bev=0.004, seg=1)
# --- salon (plan): curved sofa on the north-west arc (46 deg .. 219 deg about (-20.20, -4.75)), layered round rugs, dark table,
#     small marble table, small round stool, red round chair by the glazing
fu.cyl(-20.0, -4.95, Z, 1.85, 0.010, 'Rug_Burgundy', seg=64); fu.cyl(-20.1, -4.85, Z + 0.004, 1.45, 0.010, 'Rug_Pink', seg=64); fu.cyl(-20.3, -4.8, Z + 0.008, 1.0, 0.010, 'Rug', seg=64)
curved_sofa(-20.20, -4.75, 1.42, 46, 219, n=7)
a = At(-19.70, -4.35, 20, 'table_dark'); a.box(0, 0, 0.0, 0.80, 0.80, 0.30, 'Cabinet_Dark', bev=0.12, seg=4)
fu.cyl(-20.50, -5.20, Z, 0.30, 0.42, 'Stone', seg=32); fu.cyl(-19.85, -4.05, Z + 0.30, 0.18, 0.16, 'Fabric_Burgundy', seg=24)
lounge(-19.70, -6.50, 15, 'Rug_Burgundy')
# --- east bay (plan): two sofas facing each other, six cube tables (five walnut, one terracotta), TV on the east wall
BY = -4.95
from shapely import affinity
fu.extrude(affinity.scale(Point(-15.85, BY).buffer(1.0, 48), 1.72, 1.12), Z, Z + 0.012, 'Rug', keep='notbottom')          # oval rug 3.45 x 2.25 (plan)
sofa(-15.55, -3.48, 180, L=2.9, tag='sofa_n'); sofa(-15.70, -6.30, 0, L=2.85, tag='sofa_s')
for ix, cxx in enumerate((-16.30, -15.75, -15.20)):
    for iy, cyy in enumerate((-4.65, -5.20)):
        a = At(cxx, cyy, 0, 'cube'); a.box(0, 0, 0.0, 0.45, 0.45, 0.38, 'Rug_Pink' if (ix, iy) == (1, 1) else 'Wood', bev=0.06, seg=3)
fu.box(-13.665, BY, 0.0, 0.05, 1.7, CEIL_T - 0.05, 'Bronze', bev=0.004, seg=1)                       # tall bronze panel (renders)
fu.box(-13.70, BY, 1.25, 0.04, 1.35, 0.80, 'Screen', bev=0.006, seg=1)
for dy in (-1.75, -1.25, 1.25, 1.75): fu.box(-13.635, BY + dy, 0.0, 0.012, 0.02, CEIL_T - 0.05, 'Black', bev=0.0, seg=1)
fu.box(-13.66, -3.12, 0.0, 0.05, 0.36, CEIL_T - 0.05, 'Panel_Oak', bev=0.004, seg=1); fu.box(-13.66, -6.8, 0.0, 0.05, 0.3, CEIL_T - 0.05, 'Panel_Oak', bev=0.004, seg=1)
# --- dining (plan): dark table 2.57 x 1.07 at (-20.77, -0.89), four chairs on each long side, none at the ends
DX, DY = -20.77, -0.89
a = At(DX, DY, 0, 'dining'); a.box(0, 0, 0.70, 2.57, 1.07, 0.05, 'Cabinet_Dark', bev=0.02, seg=3)
fu.cyl(DX - 0.7, DY, Z, 0.16, 0.70, 'Cabinet_Dark', seg=20, r2=0.10); fu.cyl(DX + 0.7, DY, Z, 0.16, 0.70, 'Cabinet_Dark', seg=20, r2=0.10)
for cxx in (-21.75, -21.15, -20.55, -19.90): dchair(cxx, DY - 0.78, 0); dchair(cxx, DY + 0.78, 180)
for k, (dx, dy, hz) in enumerate(((-0.45, 0.1, 2.25), (0.15, -0.15, 2.0), (0.6, 0.2, 2.4))):     # pendant cluster (renders)
    fu.cyl(DX + dx, DY + dy, Z + hz + 0.03, 0.003, CEIL_T - hz - 0.03, 'Metal', seg=6)
    tmp_r = 0.34 - 0.04 * k; fu.cyl(DX + dx, DY + dy, Z + hz, tmp_r, 0.03, 'Bronze', seg=28, r2=tmp_r * 0.7); fu.ball(DX + dx, DY + dy, Z + hz - 0.05, 0.07, 'Light_Emit')
    lights.append((DX + dx, DY + dy, hz - 0.2, 60, 'POINT'))
for x0 in (-21.25, -15.9):                                                                      # sheers over both storeys at the ends of the front glazing (renders)
    for i in range(9): fu.box(x0 + i * 0.085, -6.98 + (0.03 if i % 2 else -0.03), Z + 0.02, 0.10, 0.07, ZM + HEAD + 0.2, 'Curtain', bev=0.03, smooth=True, seg=3)
# --- living room (plan): sofa along the west wall y 3.7 .. 7.75 with a corner piece to x -20.4, two low tables on a rug,
#     TV unit on the east wall; oak panelling (renders)
fu.box(-22.345, 5.75, 0.0, 0.03, 4.3, CEIL_G, 'Panel_Oak', bev=0.003, seg=1); fu.box(-18.61, 6.65, 0.0, 0.03, 2.5, CEIL_G, 'Panel_Oak', bev=0.003, seg=1)
rug(-20.45, 5.30, 1.40, 3.10)
sofa(-21.80, 5.72, -90, L=4.0, fab='Fabric_Accent', tag='sofa_l1'); sofa(-20.80, 7.24, 180, L=1.2, fab='Fabric_Accent', tag='sofa_l2', pillows=False)
a = At(-20.55, 5.75, 0, 'table_l1'); a.box(0, 0, 0.0, 0.50, 1.30, 0.30, 'Rug_Pink', bev=0.01)
a = At(-20.25, 4.97, 0, 'table_l2'); a.box(0, 0, 0.0, 0.40, 1.05, 0.34, 'Wood', bev=0.01)
a = At(-18.88, 6.55, 0, 'console_l'); a.box(0, 0, 0.30, 0.40, 2.30, 0.28, 'Rug_Burgundy', bev=0.008); fu.box(-18.64, 6.60, 1.2, 0.04, 1.4, 0.75, 'Screen', bev=0.006, seg=1)
# --- kitchen (plan): counter with sink under the north window, counter with hob on the west wall, run of units on the south wall
a = At(0, 0, 0, 'kitchen')
a.box(-16.60, 7.53, 0.10, 3.56, 0.60, 0.78, 'Wood', bev=0.006, seg=1); a.box(-16.60, 7.52, 0.88, 3.58, 0.62, 0.04, 'Stone', bev=0.006, seg=1)   # stops at the corner column (x -14.78)
fu.box(-16.50, 7.52, 0.925, 0.75, 0.42, 0.006, 'Black', bev=0.002, seg=1)                                                            # sink
a.box(-18.10, 6.30, 0.10, 0.55, 1.80, 0.78, 'Wood', bev=0.006, seg=1); a.box(-18.09, 6.30, 0.88, 0.57, 1.82, 0.04, 'Stone', bev=0.006, seg=1)
fu.box(-18.13, 6.20, 0.925, 0.50, 0.90, 0.006, 'Black', bev=0.002, seg=1); fu.box(-17.84, 6.2, 0.18, 0.02, 0.60, 0.60, 'Black', bev=0.004, seg=1)   # hob, oven
a.box(-16.11, 3.92, 0.0, 3.18, 0.58, 2.35, 'Wood', bev=0.006, seg=1); fu.box(-16.6, 4.21, 0.9, 0.6, 0.02, 0.9, 'Black', bev=0.004, seg=1)             # south units (render: tall walnut units)
fu.box(-18.24, 6.30, 1.50, 0.30, 1.80, 0.80, 'Cabinet', bev=0.006, seg=1)
for x, wd in ((-17.9, 0.8), (-15.25, 0.8)): fu.box(x, 7.68, 1.50, wd, 0.30, 0.80, 'Cabinet', bev=0.006, seg=1)
fu.box(-16.60, 7.845, 0.92, 3.56, 0.02, 0.56, 'Stone', bev=0.002, seg=1)
# --- maid's room and its WC, guest WC and basin lobby (plan)
bedx(-13.15, 5.64, 0, 0.9, 'Fabric_Accent', 'Fabric_Accent', hw=0.1, tag='bed_maid', Lb=1.93)   # plan: 0.90 x 1.95, y 4.60 .. 6.55
basin(-14.15, 4.10, 0.40, 0.40); wc(-13.00, 4.00, 90)
wc(-16.75, 1.90, 90); basin(-16.65, 0.88, 0.50, 0.70)
# --- doors, drawn open as on the plan (hinge x, y; direction of the open leaf; width)
door(-19.12, 3.05, 180, 0.75)        # living room: opens into the room
door(-17.90, 4.25, 0, 0.90)          # kitchen: opens into the kitchen
door(-17.75, 1.42, 0, 0.72)          # guest WC: opens in
door(-14.40, 5.35, 90, 0.60)         # maid's room: folded back against the wall
door(-13.95, 4.55, 0, 0.25)          # maid's WC: folding door, shown folded
# --- backyard (plan): L-shaped sofa in the north-west corner, timber deck mat, round table with four chairs, lounge chair,
#     bar counter with two stools, appliance and sink on the east wall, planter along the north wall
sofa(-20.62, 11.95, 180, L=1.55, fab='Fabric_Accent', tag='sofa_y1'); sofa(-21.80, 10.00, -90, L=3.0, fab='Fabric_Accent', tag='sofa_y2')
fu.box(-20.35, 9.90, Z, 0.80, 1.60, 0.03, 'Wood', bev=0.004, seg=1)
fu.cyl(-17.45, 11.30, Z, 0.07, 0.72, 'Cabinet_Dark', seg=12); fu.cyl(-17.45, 11.30, Z + 0.72, 0.60, 0.04, 'Concrete', seg=36)
for k in range(4): ang = math.radians(45 + 90 * k); dchair(-17.45 + 0.90 * math.cos(ang), 11.30 + 0.90 * math.sin(ang), math.degrees(ang) + 90, fab='Fabric_Grey', leg='Cabinet_Dark')
lounge(-18.55, 8.95, 40, 'Fabric_Accent')
a = At(-15.08, 11.72, 0, 'bar'); a.box(0, 0, 0.0, 0.43, 2.35, 1.05, 'Wood', bev=0.01)
for sy in (12.20, 11.65): fu.cyl(-15.50, sy, Z, 0.03, 0.70, 'Cabinet_Dark', seg=10); fu.cyl(-15.50, sy, Z + 0.70, 0.18, 0.06, 'Fabric_Burgundy', seg=24)
a = At(-15.15, 10.05, 0, 'appliance'); a.box(0, 0, 0.0, 0.40, 0.70, 0.90, 'Black', bev=0.01)
a = At(-15.20, 8.70, 0, 'sink_y'); a.box(0, 0, 0.0, 0.50, 0.50, 0.90, 'Concrete', bev=0.01)
# --- front garden (plan): outdoor sectional on the paved terrace along the west side, two timber tables,
#     round dark table with four chairs under a parasol in the south-east, shrubs on the south edge
sofa(-21.27, -9.17, 180, L=2.55, fab='Fabric_Grey', tag='sofa_g1', pillows=False); sofa(-21.92, -13.05, -90, L=3.9, fab='Fabric_Grey', tag='sofa_g2', pillows=False)
fu.cushion(-20.65, -14.35, Z + 0.05, 1.25, 1.25, 0.38, 'Fabric_Grey', puff=0.01, r=0.06)
a = At(-21.95, -10.45, 0, 'table_g1'); a.box(0, 0, 0.0, 1.20, 1.15, 0.30, 'Wood', bev=0.01)
fu.box(-19.95, -11.80, Z, 1.05, 2.10, 0.03, 'Wood', bev=0.004, seg=1); a = At(-19.95, -12.05, 0, 'table_g2'); a.box(0, 0, 0.03, 0.45, 0.45, 0.30, 'Bedding', bev=0.04, seg=3)
fu.cyl(-15.30, -12.20, Z, 0.08, 0.72, 'Cabinet_Dark', seg=12); fu.cyl(-15.30, -12.20, Z + 0.72, 0.70, 0.04, 'Cabinet_Dark', seg=36)
for k in range(4): ang = math.radians(45 + 90 * k); dchair(-15.30 + 1.0 * math.cos(ang), -12.20 + 1.0 * math.sin(ang), math.degrees(ang) + 90, fab='Fabric_Grey', leg='Cabinet_Dark')
fu.cyl(-15.00, -13.65, Z, 0.03, 2.5, 'Cabinet_Dark', seg=10); fu.cyl(-15.00, -13.65, Z + 2.2, 1.40, 0.35, 'Curtain', seg=8, r2=0.05)
fu.ball(-18.0, -14.9, 0.7, 0.9, 'Plant_Leaf'); fu.ball(-16.5, -15.0, 0.5, 0.6, 'Plant_Leaf')
for x, y in [(-20.6, -5.6), (-18.4, -5.6), (-20.6, -3.2), (-18.4, -3.2), (-15.0, -6.2), (-15.0, -3.9), (-20.8, -0.9), (-17.6, -1.7)]: downlight(x, y, CEIL_T)
for x, y in [(-18.6, 0.4), (-18.5, 4.0), (-20.4, 4.7), (-20.4, 6.8), (-17.4, 4.9), (-15.7, 4.9), (-17.4, 6.8), (-15.7, 6.8), (-13.7, 5.6), (-17.1, 0.6), (-17.1, 1.8)]: downlight(x, y, CEIL_G)
nG = len(placed)
# ===== first floor =====
Z = ZM
# --- master bedroom 1 (north-east; plan): bed on the east wall at (-15.95, 11.78), walnut side table north, round side table south,
#     wardrobe strip on the west side y 8.75 .. 12.30, marble vanity with a stool north of it; mauve bed and bronze panel from the render
bedx(-15.95, 11.78, -90, 1.85, 'Fabric_Burgundy', 'Fabric_Burgundy', cover='Fabric_Blush', hh=1.15, tag='bed_m1')
fu.box(-14.915, 11.78, Z + 0.9, 0.03, 1.7, 1.7, 'Bronze', bev=0.4, seg=6)
a = At(-15.10, 13.00, 0, 'ns_m1'); a.box(0, 0, 0.0, 0.40, 0.40, 0.45, 'Wood', bev=0.01); stand(-15.12, 10.55)
a = At(-18.55, 10.52, 0, 'wardrobe_m1'); a.box(0, 0, 0, 0.60, 3.55, 2.5, 'Cabinet', bev=0.006, seg=1)
a = At(-18.53, 12.92, 0, 'vanity_m1'); a.box(0, 0, 0.0, 0.58, 1.22, 0.78, 'Stone', bev=0.01); fu.cyl(-18.10, 12.85, Z, 0.20, 0.45, 'Relief', seg=28)
# --- master bedroom 2 (north-west; plan): bed on the west wall at (-21.45, 12.12), wardrobe along the south wall,
#     oval marble vanity with a stool on the east side; walnut dado and white relief from the render
fu.box(-22.415, 11.55, Z, 0.03, 3.9, 1.15, 'Wood', bev=0.003, seg=1)
for iy in range(6):
    for iz in range(2): fu.box(-22.415, 9.95 + iy * 0.64, Z + 1.25 + iz * 0.64, 0.03, 0.58, 0.58, 'Relief', bev=0.012, seg=1)
bedx(-21.45, 12.12, 90, 1.85, 'Fabric_Main', 'Fabric_Main', hh=1.0, hw=0.1, tag='bed_m2')
a = At(-22.22, 13.38, 0, 'ns_m2'); a.box(0, 0, 0.0, 0.36, 0.36, 0.45, 'Wood', bev=0.01); stand(-22.22, 10.93)
a = At(-21.20, 9.92, 0, 'wardrobe_m2'); a.box(0, 0, 0, 2.46, 0.58, 2.5, 'Wood', bev=0.006, seg=1)
a = At(-19.24, 12.18, 0, 'vanity_m2'); a.box(0, 0, 0.72, 0.38, 1.45, 0.05, 'Stone', bev=0.15, seg=5)
for sy in (-0.5, 0.5): fu.cyl(-19.24, 12.18 + sy, Z, 0.03, 0.72, 'Metal', seg=10)
fu.cyl(-19.58, 12.20, Z, 0.20, 0.45, 'Relief', seg=28)
# --- west bedroom (plan): twin beds 1.2 m wide, heads on the south wall, at x -21.85 and -20.00; side table between;
#     wardrobe 3.3 m along the north wall; blush channel panel from the render
for k in range(11): fu.cushion(-22.2 + 0.31 * k, 3.62, Z + 0.05, 0.29, 0.07, 1.25, 'Fabric_Blush', puff=0.012, r=0.03, seed=k)
bedx(-21.85, 4.64, 180, 1.2, 'Fabric_Grey', 'Fabric_Blush', cover='Fabric_Grey', hh=0.5, hw=0.0, tag='bed_t1'); bedx(-20.00, 4.64, 180, 1.2, 'Fabric_Grey', 'Fabric_Blush', cover='Fabric_Grey', hh=0.5, hw=0.0, tag='bed_t2')
a = At(-20.93, 3.92, 0, 'stand_t'); a.box(0, 0, 0.0, 0.50, 0.42, 0.50, 'Fabric_Grey', bev=0.03, seg=3)
a = At(-20.85, 6.94, 0, 'wardrobe_t'); a.box(0, 0, 0, 3.30, 0.38, 2.5, 'Cabinet_Dark', bev=0.006, seg=1)
for y0 in (3.6, 6.3):
    for i in range(5): fu.box(-22.38 + (0.03 if i % 2 else -0.03), y0 + i * 0.08, Z + 0.02, 0.07, 0.09, HEAD + 0.2, 'Curtain', bev=0.03, smooth=True, seg=3)
# --- east bedroom = the deck's "Bedroom 3": the plan draws twin beds, but the owner chose the render (14 Dec 2026): one double bed,
#     head on the south wall, centred where the twins' side table stood (x -13.80); beige upholstered bed with a wide headboard,
#     walnut two-drawer nightstand on each side; wardrobe on the west side unchanged
bedx(-13.80, 4.64, 180, 1.6, 'Fabric_Main', 'Fabric_Main', cover='Fabric_Grey', hh=1.0, hw=0.3, tag='bed_e')
for sx, tg in ((-14.88, 'ns_e1'), (-12.72, 'ns_e2')):
    a = At(sx, 3.86, 0, tg); a.box(0, 0, 0.0, 0.45, 0.42, 0.50, 'Wood', bev=0.01)
a = At(-15.64, 4.70, 0, 'wardrobe_e'); a.box(0, 0, 0, 0.58, 2.15, 2.5, 'Wood', bev=0.006, seg=1)
# --- bathrooms and WC (plan): fixtures where they are drawn
shower(-22.42, 7.70, -21.72, 9.38); wc(-21.05, 9.08, 180); basin(-20.82, 7.93, 1.45, 0.40)                 # bath of master 2
shower(-16.45, 9.00, -14.95, 9.75); wc(-16.00, 7.52, 0); basin(-15.20, 8.00, 0.40, 1.40)                     # bath of master 1
shower(-17.50, 3.62, -16.20, 4.30); wc(-17.22, 4.75, -90); basin(-17.35, 5.35, 0.35, 0.50)                   # bath by the east bedroom
wc(-16.75, 1.25, 90); basin(-16.60, 2.10, 0.45, 0.45)                                                       # WC on the landing
# --- doors, drawn open as on the plan
door(-19.09, 9.55, 90, 0.85)         # master 2: opens into the room, leaf against the room's east wall (was drawn shut across the doorway)
door(-20.07, 9.05, 180, 0.75)        # its bath
door(-17.72, 6.92, 0, 0.85)          # master 1 lobby
door(-17.72, 6.82, 0, 0.90)          # east bedroom (same jamb; the plan shows both leaves open against the short wall)
door(-16.50, 8.70, 0, 0.72)          # bath of master 1
door(-16.42, 5.70, -90, 0.72)        # bath by the east bedroom
door(-19.12, 6.65, 180, 0.90)        # west bedroom
door(-17.62, 2.37, 0, 0.75)          # landing WC
for x, y in [(-16.9, 9.0), (-16.9, 11.0), (-16.9, 12.9), (-15.2, 12.0), (-20.6, 10.4), (-20.6, 12.6), (-20.9, 4.6), (-20.9, 6.3), (-18.15, 1.4), (-18.15, 3.6),
             (-18.15, 5.6), (-18.15, 7.3), (-14.2, 4.4), (-14.2, 6.0), (-16.75, 4.9), (-21.2, 8.2), (-15.6, 8.8), (-20.5, 0.95)]: downlight(x, y, CEIL_T)
furn = fu.finish(); glass = gl.finish()
for i, (tag, p) in enumerate(placed):
    aa = p.intersection((wallsG if i < nG else wallsM).buffer(-0.01)).area
    if aa > 0.003: print('CLASH with wall:', tag, round(aa, 3), [round(v, 2) for v in p.bounds])

# ---------------- scanned plant (Poly Haven, CC0): the one plant the plan shows, north-west of the curved sofa ----------------
exec(seg("PREP=", "place('coffee_table_round_01'"))                                # desel, load, place
PREP = os.environ.get('ALIA_ASSETS') or os.path.join(os.path.dirname(ROOT), 'assets', 'prep') + '/'
if not os.path.isdir(PREP): PREP = os.path.join(ROOT, 'assets', 'prep') + '/'
Z = ZG
place('potted_plant_01', -21.70, -3.30, 20, scale=1.5, dec=0.2)
desel()
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
if len(parts) > 1: bpy.ops.object.join()
props = parts[0]; props.name = 'IntProps'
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
    V = {'salon': ((-16.9, -1.6, 1.6), (-20.8, -5.2, 1.2), 15), 'stair': ((-17.2, -2.6, 1.6), (-21.0, 2.2, 2.2), 14), 'gallery': ((-18.1, 2.8, ZM + 1.6), (-20.0, -5.0, 0.6), 14),
         'planG': ((-17.9, -1.0, 2.95), None, 0), 'planM': ((-17.4, 3.4, ZM + 2.75), None, 0)}
    for n, (loc, tg, lens) in V.items():
        if only and n not in only: continue
        cam.location = loc
        if tg is None:
            cam.data.type = 'ORTHO'; cam.data.ortho_scale = 31.0 if n == 'planG' else 22.5; cam.rotation_euler = (0, 0, 0); cam.data.clip_start = 0.01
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
