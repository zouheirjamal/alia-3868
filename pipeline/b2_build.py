"""Alia 3868 - Block B floor 2 interior in the ADIBUILD Simplex B/C style, for photoreal 360 guide renders.
Shell, windows and rail come from build_interior.py (b2_head.py, floor 2). Furniture follows the rendered layout in
ADIBUILD "ALIA - Apartment areas" (27/11/2026) p.2; positions are read off that sheet and are approximate.
usage: python b2_build.py [plan] [pano:<room>[:WxH:samples]] ...   e.g.  python b2_build.py plan pano:living:1024x512:16
"""
import sys, math, os
# Project root: the folder that holds pipeline/, public/ and out/. Override with ALIA_ROOT.
ROOT = os.environ.get('ALIA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
exec(open(os.path.join(ROOT, 'pipeline', 'b2_head.py')).read())

TEX = os.path.join(ROOT, 'out', 'interior', 'tex') + '/'
OUTR = os.path.join(ROOT, 'out', 'b2') + '/'
os.makedirs(OUTR, exist_ok=True)


# ---------------- furniture helpers (from build_interior.py, fabric selectable) ----------------
class At:
    def __init__(s, ox, oy, rot=0.0): s.o = (ox, oy); s.r = math.radians(rot)
    def w(s, lx, ly):
        c, sn = math.cos(s.r), math.sin(s.r)
        return s.o[0] + c * lx - sn * ly, s.o[1] + sn * lx + c * ly
    def box(s, lx, ly, z0, w, d, h, mat, **k): x, y = s.w(lx, ly); fu.box(x, y, Z + z0, w, d, h, mat, rot=s.r, **k)
    def cush(s, lx, ly, z0, w, d, h, mat, **k): x, y = s.w(lx, ly); fu.cushion(x, y, Z + z0, w, d, h, mat, rot=s.r, **k)
    def cyl(s, lx, ly, z0, r, h, mat, **k): x, y = s.w(lx, ly); fu.cyl(x, y, Z + z0, r, h, mat, **k)


def sofa(ox, oy, rot, L=2.4, fab='Fabric_Cream', pillow='Fabric_Terracotta'):
    """Low modern sofa; seat faces local +y; rot=0 faces +y (back of the flat), rot=180 faces the front."""
    a = At(ox, oy, rot + 180); D = 0.98
    a.box(0, 0, 0.13, L, D, 0.05, 'Wood', bev=0.01)
    a.cush(0, 0.02, 0.18, L - 0.02, D - 0.04, 0.20, fab, puff=0.004, r=0.04)
    a.cush(0, D / 2 - 0.10, 0.18, L, 0.20, 0.56, fab, puff=0.012, r=0.07)
    for sx in (-1, 1): a.cush(sx * (L / 2 - 0.10), -0.02, 0.18, 0.20, D - 0.04, 0.44, fab, puff=0.012, r=0.07)
    n = max(1, round((L - 0.4) / 0.85)); w = (L - 0.42) / n
    for i in range(n):
        x = -(L - 0.42) / 2 + w * (i + 0.5)
        a.cush(x, -0.10, 0.37, w - 0.012, 0.74, 0.17, fab, puff=0.028, r=0.06, seed=i)
        a.cush(x, 0.24, 0.50, w - 0.03, 0.20, 0.40, fab, puff=0.045, r=0.08, seed=i + 9)
    if pillow:
        a.cush(-(L / 2 - 0.44), 0.06, 0.54, 0.44, 0.15, 0.42, pillow, puff=0.06, r=0.07, seed=3)
        a.cush((L / 2 - 0.46), 0.07, 0.54, 0.40, 0.14, 0.38, 'Bedding', puff=0.06, r=0.07, seed=5)
    for sx in (-1, 1):
        for sy in (-1, 1): a.box(sx * (L / 2 - 0.14), sy * (D / 2 - 0.14), 0, 0.035, 0.035, 0.13, 'Metal', bev=0.006, seg=1)


def curved_sofa(cx, cy, R, a0, a1, fab='Fabric_Terracotta', n=6):
    """Curved sectional around (cx, cy): segments on an arc of radius R from angle a0 to a1 (degrees), seats face the centre."""
    D = 0.95
    for i in range(n):
        ang = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        seg = 2 * R * math.sin(math.radians(abs(a1 - a0)) / (2 * n)) + 0.05
        px, py = cx + R * math.cos(ang), cy + R * math.sin(ang)
        rot = math.degrees(ang) + 90          # local +y (seat direction) points to the centre
        a = At(px, py, rot)
        a.box(0, 0, 0.10, seg, D, 0.06, 'Wood', bev=0.01)
        a.cush(0, 0.02, 0.16, seg, D - 0.04, 0.24, fab, puff=0.006, r=0.04, seed=i)
        a.cush(0, -0.10, 0.40, seg - 0.02, 0.74, 0.16, fab, puff=0.03, r=0.06, seed=i + 2)
        a.cush(0, -(D / 2 - 0.12), 0.16, seg + 0.02, 0.24, 0.62, fab, puff=0.02, r=0.08, seed=i + 5)
        if i in (1, 4):
            a.cush(0, -0.20, 0.56, 0.42, 0.14, 0.40, 'Fabric_Cream', puff=0.06, r=0.07, seed=i + 7)


def lounge_chair(ox, oy, rot, fab='Boucle'):
    """Rounded boucle lounge chair; seat faces local +y."""
    a = At(ox, oy, rot)
    a.cush(0, 0, 0.0, 0.78, 0.76, 0.40, fab, puff=0.03, r=0.18)
    a.cush(0, -0.30, 0.30, 0.76, 0.20, 0.42, fab, puff=0.04, r=0.10, seed=1)
    for sx in (-1, 1): a.cush(sx * 0.33, -0.02, 0.30, 0.16, 0.66, 0.24, fab, puff=0.03, r=0.07, seed=2)
    a.cush(0, 0.04, 0.38, 0.52, 0.56, 0.12, fab, puff=0.04, r=0.06, seed=3)


def dining_chair(ox, oy, rot, fab='Fabric_Grey'):
    """Upholstered dining chair; backrest at local -y, seat faces local +y."""
    a = At(ox, oy, rot)
    a.cush(0, 0, 0.42, 0.48, 0.48, 0.08, fab, puff=0.015, r=0.04)
    a.cush(0, -0.22, 0.48, 0.46, 0.07, 0.46, fab, puff=0.015, r=0.035, seed=1)
    for sx in (-1, 1):
        for sy in (-1, 1): a.box(sx * 0.19, sy * 0.19, 0, 0.03, 0.03, 0.43, 'Metal', bev=0.004, seg=1)


def bed(ox, oy, rot, w=1.8):
    a = At(ox, oy, rot)
    a.box(0, 0, 0.06, w + 0.08, 2.08, 0.06, 'Wood', bev=0.01)
    a.cush(0, 0, 0.12, w + 0.06, 2.06, 0.20, 'Fabric_Grey', puff=0.004, r=0.04)
    a.cush(0, -0.02, 0.32, w, 1.98, 0.22, 'Bedding', puff=0.012, r=0.07)
    a.cush(0, 1.08, 0.12, w + 0.20, 0.11, 1.05, 'Fabric_Grey', puff=0.02, r=0.05)
    a.cush(0, -0.30, 0.515, w + 0.05, 1.42, 0.065, 'Bedding', puff=0.02, r=0.03, seed=1)
    a.cush(0, -0.78, 0.56, w + 0.07, 0.52, 0.045, 'Fabric_Grey', puff=0.012, r=0.02, seed=2)
    for sx in ((-1, 1) if w > 1.2 else (0,)):
        a.cush(sx * w / 4, 0.74, 0.535, min(0.66, w - 0.2), 0.42, 0.15, 'Bedding', puff=0.05, r=0.07, seed=4)
        a.cush(sx * w / 4, 0.50, 0.56, min(0.52, w - 0.3), 0.16, 0.34, 'Fabric_Grey', puff=0.05, r=0.07, seed=6)


def nightstand(ox, oy, rot):
    """Walnut nightstand with a black round lamp (as on the ADIBUILD plan)."""
    a = At(ox, oy, rot); a.box(0, 0, 0.06, 0.45, 0.40, 0.42, 'Wood', bev=0.01)
    a.cyl(0, 0, 0.48, 0.09, 0.02, 'Black'); a.cyl(0, 0, 0.50, 0.012, 0.20, 'Black', seg=8)
    a.cyl(0, 0, 0.68, 0.15, 0.20, 'Black', r2=0.12); a.cyl(0, 0, 0.67, 0.10, 0.01, 'Light_Emit')


lights = []
def downlight(x, y):
    fu.cyl(x, y, CEIL - 0.016, 0.055, 0.006, 'Light_Emit', seg=16); lights.append((x, y))


# ---------------- salon (front left): curved terracotta sectional round a marble table ----------------
TX, TY = -6.55, -4.75
fu.cyl(TX, TY, Z, 1.75, 0.012, 'Rug_Pink', seg=64)
curved_sofa(TX, TY, 1.30, 150, 285)
fu.cyl(TX, TY, Z, 0.30, 0.34, 'Stone', seg=40, r2=0.26)                 # pedestal
fu.cyl(TX, TY, Z + 0.34, 0.50, 0.05, 'Stone', seg=48)                   # round marble top
fu.cyl(TX + 0.12, TY - 0.08, Z + 0.39, 0.10, 0.12, 'Ceramic', seg=24, r2=0.06)
lounge_chair(TX + 0.45, TY + 1.25, 195)
lounge_chair(TX + 1.30, TY - 0.30, 115)
# ---------------- TV lounge (front right): two cream sofas facing each other ----------------
LX, LY = -2.15, -4.65
fu.box(LX, LY, Z, 2.9, 3.3, 0.012, 'Rug_Border', bev=0.004, seg=1)
fu.box(LX, LY, Z + 0.001, 2.55, 2.95, 0.012, 'Rug_Beige', bev=0.004, seg=1)
sofa(LX, LY + 1.25, 180, L=2.3)
sofa(LX, LY - 1.25, 0, L=2.3)
fu.box(LX, LY, Z, 1.2, 0.72, 0.36, 'Stone', bev=0.02)
fu.cyl(LX + 0.15, LY, Z + 0.36, 0.17, 0.07, 'Ceramic', seg=32, r2=0.12)
for k, (w, c) in enumerate(((0.30, 'Book_A'), (0.27, 'Book_B'), (0.24, 'Book_C'))): fu.box(LX - 0.30, LY - 0.05, Z + 0.36 + k * 0.035, w, 0.22, 0.034, c, bev=0.003, seg=1)
fu.cushion(LX + 0.85, LY + 1.30, Z + 0.55, 0.55, 0.85, 0.05, 'Throw', puff=0.01, r=0.02)
a = At(0.02, LY, 0); a.box(0.16, 0, 1.0, 0.04, 1.55, 0.88, 'Screen', bev=0.006, seg=1)
a.box(0.13, 0, 0.18, 0.30, 2.0, 0.40, 'Wood', bev=0.01)                 # low walnut TV unit
# ---------------- dining (behind the salon): marble table for 8, grey chairs ----------------
DX, DY = -7.15, -0.20      # 0.35 m south of the first reading, so the sideboard on the north wall keeps 0.4 m
fu.box(DX, DY, Z + 0.72, 1.10, 2.60, 0.05, 'Stone', bev=0.012)
for sy in (-0.85, 0.85): fu.box(DX, DY + sy, Z, 0.42, 0.14, 0.72, 'Stone', bev=0.01)
for i, oy in enumerate((-0.96, -0.32, 0.32, 0.96)):
    dining_chair(DX - 0.78, DY + oy, -90)
    dining_chair(DX + 0.78, DY + oy, 90)
for dy in (-0.7, 0.0, 0.7):
    fu.cyl(DX, DY + dy, Z + 1.85, 0.004, CEIL - Z - 1.85, 'Metal', seg=6)
    fu.cyl(DX, DY + dy, Z + 1.62, 0.13, 0.24, 'Glass_Pendant', r2=0.10)
    fu.cyl(DX, DY + dy, Z + 1.70, 0.05, 0.08, 'Light_Emit')
    lights.append((DX, DY + dy, 1.70, 35))
# dining sideboard on the north wall (ADIBUILD sheet; north wall face y 1.88, glazing west of x -7.14)
a = At(-6.05, 1.877 - 0.225, 0); a.box(0, 0, 0.12, 1.60, 0.44, 0.66, 'Wood', bev=0.01)
for k in (-1, 0, 1): a.box(k * 0.53, -0.222, 0.20, 0.004, 0.006, 0.50, 'Black', bev=0.0, seg=1)
for k in (-1, 1): a.box(k * 0.68, 0.0, 0.0, 0.04, 0.36, 0.12, 'Black', bev=0.004, seg=1)
fu.cyl(-6.45, 1.65, Z + 0.78, 0.09, 0.32, 'Ceramic', seg=24, r2=0.05)
fu.cyl(-5.65, 1.66, Z + 0.78, 0.16, 0.05, 'Stone', seg=32, r2=0.13)
fu.box(-6.05, 1.858, Z + 1.20, 1.20, 0.03, 0.80, 'Art', bev=0.004, seg=1); fu.box(-6.05, 1.868, Z + 1.17, 1.26, 0.03, 0.86, 'Frame', bev=0.004, seg=1)
# entrance console on the hall's south wall (face y -2.59), beside the front door
a = At(-0.10, -2.587 + 0.18, 0); a.box(0, 0, 0.0, 1.00, 0.34, 0.80, 'Wood', bev=0.008, seg=1)
fu.cyl(-0.40, -2.41, Z + 0.80, 0.11, 0.22, 'Ceramic', seg=24, r2=0.07)
fu.box(-0.10, -2.575, Z + 1.10, 0.90, 0.02, 0.70, 'Frame', bev=0.004, seg=1)       # mirror frame
fu.box(-0.10, -2.562, Z + 1.13, 0.84, 0.005, 0.64, 'Mirror', bev=0.0, seg=1)      # mirror
# art on the salon side wall, sheer curtains at the ends of the front glazing
fu.box(-8.84, -4.2, Z + 1.05, 0.03, 1.7, 1.1, 'Art', bev=0.004, seg=1)
fu.box(-8.855, -4.2, Z + 1.02, 0.03, 1.78, 1.16, 'Frame', bev=0.004, seg=1)
for x0 in (-8.72, -1.95):
    for i in range(9):
        fu.box(x0 + i * 0.085, -7.0 + (0.03 if i % 2 else -0.03), Z + 0.02, 0.10, 0.07, HEAD + 0.25, 'Curtain', bev=0.03, smooth=True, seg=3)
# ---------------- master bedroom: grey upholstered bed, black lamps, walnut wardrobe ----------------
# Bedroom 3 = the architect's "Logia" (glazed outer wall); ADIBUILD's sales sheet furnishes it as a bedroom
bed(-5.6, 3.45, 180, w=1.8); nightstand(-6.8, 2.52, 180); nightstand(-4.4, 2.52, 180)
fu.box(-5.6, 4.1, Z, 2.6, 2.0, 0.012, 'Rug_Beige', bev=0.004, seg=1)
fu.box(-3.86, 3.50, Z, 0.60, 2.20, 2.45, 'Wood', bev=0.006, seg=1)               # walnut wardrobe on the corridor wall
for i in range(1, 4): fu.box(-4.165, 2.40 + i * 0.55, Z + 0.10, 0.012, 0.012, 2.25, 'Black', bev=0.0, seg=1)
fu.box(-4.175, 3.50, Z + 1.10, 0.01, 0.03, 0.35, 'Metal', bev=0.0, seg=1)
for y0 in (2.32, 5.55):                                                            # sheer curtain stacks at the ends of the glass wall
    for i in range(8): fu.box(-6.95 + (0.03 if i % 2 else -0.03), y0 + i * 0.075, Z + 0.02, 0.07, 0.09, HEAD + 0.25, 'Curtain', bev=0.03, smooth=True, seg=3)
fu.box(-5.6, 2.255, Z + 1.30, 1.10, 0.03, 0.75, 'Art', bev=0.004, seg=1); fu.box(-5.6, 2.235, Z + 1.27, 1.16, 0.03, 0.81, 'Frame', bev=0.004, seg=1)   # frame behind the canvas
# bedroom 2 (back left, seen through doors)
bed(-5.75, 10.25, 90, w=1.6); nightstand(-6.6, 11.4, 90); nightstand(-6.6, 9.1, 90)
# MASTER BEDROOM (architect: back right, en-suite bath): double bed, headboard on the east wall, wardrobe on the west wall
bed(-0.95, 12.0, -90, w=1.8); nightstand(-0.10, 13.17, -90); nightstand(-0.10, 10.83, -90)
fu.box(-1.15, 12.0, Z, 2.4, 2.8, 0.012, 'Rug_Beige', bev=0.004, seg=1)
fu.box(-3.50, 12.35, Z, 0.55, 2.0, 2.45, 'Wood', bev=0.006, seg=1)
for i in range(1, 4): fu.box(-3.225, 11.35 + i * 0.5, Z + 0.10, 0.012, 0.012, 2.25, 'Black', bev=0.0, seg=1)
fu.box(0.225, 12.0, Z + 1.45, 0.03, 1.40, 0.80, 'Art', bev=0.004, seg=1); fu.box(0.235, 12.0, Z + 1.42, 0.03, 1.46, 0.86, 'Frame', bev=0.004, seg=1)
lounge_chair(-2.85, 13.25, -135)
# ---------------- kitchen, as described in the 12 Dec review of ADIBUILD's sheet: counter with hob on the south wall,
# appliances in tall units on the east wall, walnut tall unit on the west wall, no island. Positions are approximate.
# Wall faces from plan.json: south y 2.85, east x 2.00, west x -2.05 (door y 3.53-4.43), north y 6.29 (window x 0.64-1.90).
KS, KE, KW = 2.852, 2.003, -2.052
a = At(0, 0, 0)
x0, x1 = -1.05, KE - 0.62                                                         # clear of the door leaf (x -2.05..-1.15 at y 3.53)
cx, ln = (x0 + x1) / 2, x1 - x0
a.box(cx, KS + 0.30, 0.10, ln, 0.60, 0.78, 'Cabinet', bev=0.006, seg=1)          # base units
a.box(cx, KS + 0.32, 0.88, ln, 0.64, 0.04, 'Stone', bev=0.006, seg=1)            # white marble top
a.box(cx, KS + 0.01, 0.92, ln, 0.02, 0.60, 'Stone', bev=0.002, seg=1)            # marble backsplash
a.box(0.55, KS + 0.32, 0.925, 0.60, 0.52, 0.006, 'Black', bev=0.002, seg=1)      # hob
a.box(cx, KS + 0.27, 0.0, ln, 0.50, 0.10, 'Black', bev=0.002, seg=1)          # recessed plinth
for zz in (0.36, 0.62): a.box(cx, KS + 0.605, 0.10 + zz, ln, 0.004, 0.006, 'Black', bev=0.0, seg=1)   # drawer shadow gaps
a.box(-0.40, KS + 0.32, 0.905, 0.62, 0.42, 0.02, 'Black', bev=0.004, seg=1)      # undermount sink (black basin edge)
fu.cyl(-0.40, KS + 0.12, Z + 0.92, 0.012, 0.30, 'Metal', seg=8)                  # tap
a.box(cx, KS + 0.18, 1.52, ln, 0.35, 0.72, 'Cabinet', bev=0.006, seg=1)          # wall cabinets
a.box(cx, KS + 0.355, 1.50, ln, 0.012, 0.02, 'Light_Emit', bev=0.0, seg=1)       # under-cabinet LED
for i in range(1, 4): a.box(x0 + i * ln / 4, KS + 0.356, 1.54, 0.006, 0.004, 0.68, 'Black', bev=0.0, seg=1)
# east wall: fridge and oven columns, white lacquer, walnut tall unit on the west wall
for y0, w_ in ((KS, 0.75), (KS + 0.75, 0.62)):
    a.box(KE - 0.31, y0 + w_ / 2, 0.0, 0.62, w_ - 0.01, 2.25, 'Cabinet', bev=0.006, seg=1)
    a.box(KE - 0.30, y0 + w_ / 2, 0.0, 0.58, w_ - 0.03, 0.10, 'Black', bev=0.002, seg=1)
a.box(KE - 0.625, KS + 0.75 + 0.31, 0.95, 0.004, 0.56, 0.48, 'Black', bev=0.002, seg=1)   # built-in oven glass
fu.box(KE - 0.625, KS + 0.10, Z + 0.20, 0.006, 0.02, 1.80, 'Metal', bev=0.0, seg=1)       # fridge handle
a.box(KW + 0.30, 5.40, 0.0, 0.60, 1.70, 2.25, 'Wood', bev=0.006, seg=1)          # walnut tall unit, y 4.55-6.25
for i in range(1, 3): a.box(KW + 0.605, 4.55 + i * 0.567, 0.10, 0.004, 0.012, 2.05, 'Black', bev=0.0, seg=1)
fu.cyl(1.05, KS + 0.30, Z + 0.92, 0.17, 0.07, 'Ceramic', seg=32, r2=0.12)        # fruit bowl
for k, (dx, dy) in enumerate(((0.0, 0.0), (0.07, 0.05), (-0.06, 0.06))): fu.ball(1.05 + dx, KS + 0.30 + dy, Z + 1.0, 0.04, 'Fruit')
fu.cyl(-0.85, KS + 0.25, Z + 0.92, 0.07, 0.20, 'Metal', seg=24, r2=0.06)         # kettle
a.box(0.05, KS + 0.30, 0.92, 0.42, 0.28, 0.02, 'Wood', bev=0.006, seg=1)          # chopping board
# bathroom vanity
a = At(-5.4, 7.85, 0); a.box(0, 0, 0.35, 1.2, 0.48, 0.45, 'Wood', bev=0.008); a.box(0, 0, 0.80, 1.24, 0.5, 0.03, 'Stone', bev=0.006, seg=1)
# downlights
for x, y in [(-2.8, y) for y in (2.6, 4.4, 6.2, 8.0, 9.6)] + [(-5.3, 3.2), (-5.3, 5.0), (-5.2, 9.2), (-5.2, 11.2), (-1.8, 11.2), (-1.8, 12.9),
             (-0.9, 3.7), (1.0, 3.7), (-0.9, 5.3), (1.0, 5.3), (-5.4, 7.3), (-1.0, 7.2), (-1.0, 9.2), (-4.1, 0.8),
             (-3.0, -4.0), (-1.2, -3.6), (-1.2, -6.0), (-4.6, -2.4), (-7.6, -2.2), (-0.1, -1.4)]: downlight(x, y)
# ---------------- doors: leaves from the CAD door layer (A-DOOR / FB-DOOR, typical floor), drawn open ----------------
DOORS = [((-3.025, 10.21), (-3.025, 11.12)), ((-3.35, 8.955), (-4.25, 8.955)), ((-3.56, 6.105), (-4.46, 6.105)),
         ((-2.05, 3.525), (-1.15, 3.525)), ((-3.385, 0.78), (-3.385, 1.48)), ((-5.81, 6.47), (-5.81, 7.17)),
         ((-2.05, 8.87), (-1.35, 8.87)), ((-0.865, 1.92), (-0.865, 2.64)), ((-2.27, 4.67), (-2.27, 5.57)),
         ((0.235, 6.32), (0.235, 6.98))]
# Entrance door: the opening is in the plan (header at x 0.75..0.96, y -2.57..-1.18) but had no leaf, so the unlit lift lobby
# showed as a black hole from the living room. Drawn closed.
fu.box(0.855, -1.875, Z, 1.39, 0.05, HEAD_DOOR - 0.01, 'Door', rot=math.pi / 2, bev=0.004, seg=1)
for p, q in DOORS:
    P, Q = Point(p), Point(q)
    if P.distance(walls) > Q.distance(walls): p, q = q, p                          # hinge = the end at the wall
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); ang = math.atan2(dy, dx)
    cx, cy = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    fu.box(cx, cy, Z, L - 0.01, 0.042, HEAD_DOOR - 0.01, 'Door', rot=ang, bev=0.004, seg=1)
    hx, hy = p[0] + dx * 0.9, p[1] + dy * 0.9
    for side in (-1, 1):
        nx, ny = -math.sin(ang) * side * 0.04, math.cos(ang) * side * 0.04
        fu.box(hx + nx, hy + ny, Z + 1.0, 0.14, 0.02, 0.02, 'Metal', rot=ang, bev=0.004, seg=1)
# ---------------- skirting (10 cm, white) and the salon's gypsum ceiling cove with a hidden LED line ----------------
sk = walls.buffer(0.014, join_style=2).difference(walls).intersection(free)
fu.extrude(sk, Z, Z + 0.10, 'Skirting', keep='notbottom')
salon = [Polygon(r['poly'][0]['outer']) for r in f['rooms'] if abs(r['area'] - 66.8) < 0.5]
if salon:
    room = salon[0].intersection(free); inner = room.buffer(-0.55, join_style=2)
    fu.extrude(room.difference(inner), CEIL - 0.14, CEIL - 0.001, 'Ceiling', keep='all')
    led = unary_union([g.exterior for g in polys(inner)]).buffer(0.025, cap_style=2).difference(inner.buffer(-0.03))
    fu.extrude(led, CEIL - 0.004, CEIL - 0.002, 'Light_Emit', keep='bottom')
# ---------------- generic surroundings (placeholder massing until the real OSM context is available) ----------------
import random as _rnd
cx_ = Mesh('Context'); rnd = _rnd.Random(3868)
cx_.extrude(box(-320, -320, 320, 320).difference(box(-32, -16, 24, 22)), -0.35, -0.25, 'Ground_Context', keep='top')
cx_.extrude(box(-320, -24, 320, -16), -0.24, -0.22, 'Road', keep='top')              # street in front of the plot
cx_.extrude(box(-44, -320, -34, 320), -0.24, -0.22, 'Road', keep='top')              # side street
cx_.extrude(box(28, -320, 38, 320), -0.24, -0.22, 'Road', keep='top')
placed_b = [box(-34, -16, 28, 30)]
for k in range(140):
    r = rnd.uniform(40, 260); a_ = rnd.uniform(0, 2 * math.pi)
    bx, by = r * math.cos(a_) - 4, r * math.sin(a_) + 3
    w_, d_ = rnd.uniform(14, 26), rnd.uniform(12, 22); fl = rnd.choice([3, 4, 4, 5, 5, 6, 7, 8])
    fp = box(bx - w_ / 2, by - d_ / 2, bx + w_ / 2, by + d_ / 2)
    if any(fp.buffer(5).intersects(o) for o in placed_b) or any(fp.intersects(rd) for rd in (box(-320, -24, 320, -16), box(-44, -320, -34, 320), box(28, -320, 38, 320))):
        continue
    placed_b.append(fp)
    cx_.extrude(fp, -0.25, fl * 3.2, rnd.choice(['Facade_A', 'Facade_B', 'Facade_C']), keep='notbottom')
    cx_.extrude(fp.buffer(-0.3), fl * 3.2, fl * 3.2 + 1.0, 'Parapet', keep='notbottom')
for k in range(90):
    r = rnd.uniform(22, 200); a_ = rnd.uniform(0, 2 * math.pi)
    tx, ty = r * math.cos(a_) - 4, r * math.sin(a_) + 3
    if any(Point(tx, ty).buffer(2).intersects(o) for o in placed_b[1:]) or box(-34, -16, 28, 30).contains(Point(tx, ty)): continue
    hh = rnd.uniform(4, 9); cx_.cyl(tx, ty, -0.25, 0.18, hh * 0.45, 'Tree_Trunk', seg=8)
    cx_.ball(tx, ty, hh * 0.65, hh * 0.32, 'Tree_Leaf', sq=0.85)
context = cx_.finish()
furn = fu.finish(); glass = gl.finish()

# ---------------- plants: reuse the two scanned potted plants from the repo's props.glb ----------------
def load_plants():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'public', 'models', 'interior', 'props.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    keep = [(-8.35, -6.5), (-0.35, -6.5)]
    for o in new:
        if o.type != 'MESH': continue
        o.data.transform(o.matrix_world); o.matrix_world = Matrix(); o.parent = None
        bm = bmesh.new(); bm.from_mesh(o.data)
        dead = [fc for fc in bm.faces if min(math.hypot(fc.calc_center_median().x - kx, fc.calc_center_median().y - ky) for kx, ky in keep) > 0.75]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
        bmesh.ops.translate(bm, vec=(0, 0, Z - 6.60), verts=bm.verts)        # props were built on floor 1
        bm.to_mesh(o.data); bm.free()
        for m in o.data.materials:                                          # ignore baked vertex colours, keep textures
            if m and m.use_nodes:
                for nd in list(m.node_tree.nodes):
                    if nd.type == 'VERTEX_COLOR' or nd.type == 'ATTRIBUTE':
                        m.node_tree.nodes.remove(nd)
        o.name = 'Plants'
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o, do_unlink=True)
load_plants()

# ---------------- materials (Cycles) ----------------
def img(name, srgb=True):
    i = bpy.data.images.load(TEX + name + '.jpg', check_existing=True)
    if not srgb: i.colorspace_settings.name = 'Non-Color'
    return i

STY = {
    'Floor':            dict(map='travertine', normal='travertine_n', size=1.2, rough=0.38),
    'Floor_Balcony':    dict(map='travertine', normal='travertine_n', size=1.2, rough=0.5),
    'Wall':             dict(color=(0.93, 0.91, 0.87), map='plaster', size=2.0, rough=0.9),
    'Ceiling':          dict(color=(0.97, 0.96, 0.94), rough=0.92),
    'Fabric_Cream':     dict(color=(0.88, 0.84, 0.77), map='fabric', normal='fabric_n', size=0.3, rough=0.95, sheen=0.4),
    'Fabric_Terracotta': dict(color=(0.62, 0.30, 0.22), map='fabric', normal='fabric_n', size=0.3, rough=0.9, sheen=0.5),
    'Fabric_Grey':      dict(color=(0.56, 0.55, 0.53), map='fabric', normal='fabric_n', size=0.3, rough=0.95, sheen=0.4),
    'Boucle':           dict(color=(0.93, 0.90, 0.84), map='boucle', normal='boucle_n', size=0.12, rough=1.0, sheen=0.6),
    'Wood':             dict(map='wood_walnut', size=1.6, rough=0.4),
    'Cabinet':          dict(color=(0.94, 0.93, 0.90), rough=0.35),
    'Metal':            dict(color=(0.55, 0.42, 0.26), rough=0.3, metal=1.0),
    'Black':            dict(color=(0.03, 0.03, 0.03), rough=0.35),
    'Stone':            dict(map='marble_slab', size=1.4, rough=0.12),
    'Ceramic':          dict(color=(0.86, 0.82, 0.74), rough=0.25),
    'Rug_Pink':         dict(color=(0.90, 0.78, 0.74), map='rug', size=2.5, rough=1.0),
    'Rug_Beige':        dict(color=(0.86, 0.80, 0.70), map='rug', size=2.5, rough=1.0),
    'Rug_Border':       dict(color=(0.60, 0.33, 0.25), rough=1.0),
    'Bedding':          dict(color=(0.95, 0.94, 0.91), map='fabric', size=0.4, rough=0.95, sheen=0.3),
    'Curtain':          dict(color=(0.95, 0.93, 0.89), rough=0.95, trans=0.35),
    'Art':              dict(map='art', size=1.8, rough=0.7),
    'Frame':            dict(color=(0.08, 0.07, 0.06), rough=0.4),
    'Screen':           dict(color=(0.01, 0.01, 0.012), rough=0.08),
    'Mirror':           dict(color=(0.92, 0.92, 0.90), rough=0.02, metal=1.0),
    'Glass_Pendant':    dict(color=(0.95, 0.90, 0.80), rough=0.1, trans=0.6),
    'Door':             dict(map='wood_walnut', size=1.6, rough=0.35),
    'Skirting':         dict(color=(0.95, 0.94, 0.91), rough=0.3),
    'Book_A':           dict(color=(0.55, 0.30, 0.22), rough=0.7),
    'Book_B':           dict(color=(0.86, 0.82, 0.74), rough=0.7),
    'Book_C':           dict(color=(0.20, 0.22, 0.24), rough=0.7),
    'Throw':            dict(color=(0.72, 0.62, 0.50), map='fabric', normal='fabric_n', size=0.2, rough=1.0, sheen=0.5),
    'Fruit':            dict(color=(0.85, 0.55, 0.12), rough=0.4),
    'Ground_Context':   dict(color=(0.42, 0.44, 0.36), rough=1.0),
    'Road':             dict(color=(0.22, 0.22, 0.23), rough=0.9),
    'Facade_A':         dict(color=(0.90, 0.87, 0.80), map='facade', size=9.6, rough=0.8),
    'Facade_B':         dict(color=(0.84, 0.80, 0.72), map='facade', size=9.6, rough=0.8),
    'Facade_C':         dict(color=(0.93, 0.92, 0.89), map='facade', size=9.6, rough=0.8),
    'Parapet':          dict(color=(0.86, 0.84, 0.78), rough=0.9),
    'Tree_Leaf':        dict(color=(0.20, 0.32, 0.14), rough=0.9),
    'Tree_Trunk':       dict(color=(0.30, 0.22, 0.15), rough=0.9),
}
for m in bpy.data.materials:
    base = m.name.split('.')[0]            # duplicates like 'Glass.001' get the same style
    if not m.use_nodes or m.name.startswith('P_') or base not in STY and base not in ('Glass', 'Light_Emit'):
        continue
    nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    if b is None: continue
    if base == 'Glass':
        # thin architectural glass: mostly see-through (alpha), a faint reflection; no refraction, so sky and daylight pass straight in
        b.inputs['Base Color'].default_value = (0.92, 0.95, 0.95, 1); b.inputs['Roughness'].default_value = 0.0
        b.inputs['Transmission Weight'].default_value = 0.0; b.inputs['Alpha'].default_value = 0.10
        continue
    if base == 'Light_Emit':
        b.inputs['Emission Color'].default_value = (1.0, 0.86, 0.68, 1); b.inputs['Emission Strength'].default_value = 12.0
        continue
    d = STY[base]
    b.inputs['Roughness'].default_value = d.get('rough', 0.6)
    b.inputs['Metallic'].default_value = d.get('metal', 0.0)
    if d.get('sheen'): b.inputs['Sheen Weight'].default_value = d['sheen']
    if d.get('trans'): b.inputs['Transmission Weight'].default_value = d['trans']
    col = d.get('color', (1, 1, 1))
    b.inputs['Base Color'].default_value = (*col, 1)
    if 'map' in d or 'normal' in d:
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UV0'
        mp = nt.nodes.new('ShaderNodeMapping'); s = 1.0 / d.get('size', 1.0)
        mp.inputs['Scale'].default_value = (s, s, s); nt.links.new(uv.outputs['UV'], mp.inputs['Vector'])
        if 'map' in d:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(d['map']); nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
            if 'color' in d:
                mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
                mix.inputs['Factor'].default_value = 1.0; mix.inputs['A'].default_value = (*col, 1)
                nt.links.new(t.outputs['Color'], mix.inputs['B']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
            else:
                nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if 'normal' in d:
            tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img(d['normal'], False); nt.links.new(mp.outputs['Vector'], tn.inputs['Vector'])
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UV0'; nm.inputs['Strength'].default_value = 0.5
            nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], b.inputs['Normal'])
# grey exterior building: keep it light so the views out read as daylight
for ob in bpy.data.objects:
    if ob.type == 'MESH' and ob.name.startswith(('L1_', 'L3_', 'L4_', 'G_', 'M_', 'Roof', 'Core', 'Site', 'Front')):
        pass

# ---------------- daylight + interior lights ----------------
w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes['Background']
grad = nt.nodes.new('ShaderNodeTexGradient'); grad.gradient_type = 'LINEAR'
tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0])
nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.62, 0.62, 0.58, 1)    # ground (direction z < 0)
ramp.color_ramp.elements[1].position = 0.40; ramp.color_ramp.elements[1].color = (0.36, 0.56, 0.90, 1)   # sky
mid = ramp.color_ramp.elements.new(0.04); mid.color = (0.98, 0.88, 0.74, 1)   # warm golden-hour horizon                               # bright hazy horizon
nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 3.0
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 4.5; sun.data.angle = math.radians(1.2); sun.data.color = (1.0, 0.78, 0.55)
# Golden hour: low sun from the front-left. ASSUMPTION: the drawings have no north arrow, the front is taken as south-west.
# (This assignment used to sit inside a comment, so the sun pointed straight down and no sunlight entered the rooms.)
dv = Vector((0.55, 1.0, -0.30)).normalized()
sun.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
for i, l in enumerate(lights):
    x, y = l[0], l[1]; zz = Z + l[2] if len(l) > 2 else CEIL - 0.12; pw = l[3] if len(l) > 3 else 25
    L = bpy.data.lights.new(f'DL{i}', 'SPOT' if len(l) == 2 else 'POINT'); L.energy = pw * (3 if len(l) == 2 else 1)
    L.color = (1.0, 0.90, 0.78); L.shadow_soft_size = 0.05
    if len(l) == 2: L.spot_size = math.radians(110); L.spot_blend = 0.6
    o = bpy.data.objects.new(L.name, L); o.location = (x, y, zz); sc.collection.objects.link(o)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 4; sc.cycles.glossy_bounces = 4; sc.cycles.transmission_bounces = 6
sc.cycles.sample_clamp_indirect = 6.0
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = 0.5
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92

# ---------------- viewpoints (plan x, y; eye 1.50 m) and renders ----------------
VIEWS = {
    'living':   (-4.35, -2.75, 0.0),
    'dining':   (-5.40, -1.30, 0.0),
    'kitchen':  (-0.20, 4.60, 0.0),        # moved off the door swing and 1.1 m from the counter
    'master':   (-2.60, 11.60, 0.0),
    'bedroom3': (-5.00, 5.35, 0.0),
}
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam


def aux_pass(path, kind):
    """Depth or normal pass of the current camera, for AI guide inputs and for checking that the AI kept the geometry.
    depth: 16-bit grey, value = distance along the view axis / 40 m (0 = sky). normal: world normal * 0.5 + 0.5."""
    m = bpy.data.materials.new('Aux_' + kind); m.use_nodes = True; nt_ = m.node_tree; nt_.nodes.clear()
    out = nt_.nodes.new('ShaderNodeOutputMaterial'); em = nt_.nodes.new('ShaderNodeEmission')
    if kind == 'depth':
        cd = nt_.nodes.new('ShaderNodeCameraData'); mt = nt_.nodes.new('ShaderNodeMath'); mt.operation = 'DIVIDE'; mt.inputs[1].default_value = 40.0
        nt_.links.new(cd.outputs['View Z Depth'], mt.inputs[0]); nt_.links.new(mt.outputs[0], em.inputs['Color'])
    else:
        ge = nt_.nodes.new('ShaderNodeNewGeometry'); vm = nt_.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'
        vm.inputs[1].default_value = (0.5, 0.5, 0.5); vm.inputs[2].default_value = (0.5, 0.5, 0.5)
        nt_.links.new(ge.outputs['Normal'], vm.inputs[0]); nt_.links.new(vm.outputs[0], em.inputs['Color'])
    nt_.links.new(em.outputs[0], out.inputs['Surface'])
    vl = bpy.context.view_layer; vs = sc.view_settings; ims = sc.render.image_settings
    old = (vs.view_transform, vs.look, vs.exposure, sc.cycles.samples, sc.cycles.use_denoising, bg.inputs['Strength'].default_value,
           ims.file_format, ims.color_depth, glass.hide_render, sc.render.filepath)
    vl.material_override = m; vs.view_transform = 'Raw'; vs.look = 'None'; vs.exposure = 0.0
    sc.cycles.samples = 4; sc.cycles.use_denoising = False; bg.inputs['Strength'].default_value = 0.0; glass.hide_render = True
    ims.file_format = 'PNG'; ims.color_depth = '16'
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    vl.material_override = None
    (vs.view_transform, vs.look, vs.exposure, sc.cycles.samples, sc.cycles.use_denoising, bg.inputs['Strength'].default_value,
     ims.file_format, ims.color_depth, glass.hide_render, sc.render.filepath) = old


# 'plan' deletes the ceilings, so it always runs last, whatever the argument order.
for arg in sorted(sys.argv[1:], key=lambda a: a == 'plan'):
    if arg.startswith('persp:'):
        # persp:<name>:<x>,<y>:<tx>,<ty>[:<hfov deg>[:<WxH>[:<samples>]]]  - eye-level perspective guide view, verticals straight,
        # plus depth and normal passes. Example: persp:living_a:-3.2,-2.2:-7.0,-5.8:70:1536x1024:48
        parts = arg.split(':'); name = parts[1]
        x, y = (float(v) for v in parts[2].split(',')); tx, ty = (float(v) for v in parts[3].split(','))
        fov = float(parts[4]) if len(parts) > 4 else 70.0
        W, Hh = (int(v) for v in (parts[5] if len(parts) > 5 else '1536x1024').split('x'))
        smp = int(parts[6]) if len(parts) > 6 else 48
        cam.data.type = 'PERSP'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.angle = math.radians(fov); cam.data.clip_start = 0.05
        cam.location = (x, y, Z + 1.50)
        cam.rotation_euler = (math.radians(90), 0, math.atan2(ty - y, tx - x) - math.pi / 2)   # level camera: verticals stay vertical
        sc.render.resolution_x, sc.render.resolution_y = W, Hh; sc.cycles.samples = smp
        sc.render.filepath = OUTR + f'guide_{name}.jpg'; bpy.ops.render.render(write_still=True)
        aux_pass(OUTR + f'guide_{name}_depth.png', 'depth'); aux_pass(OUTR + f'guide_{name}_normal.png', 'normal')
        print('rendered guide', name, 'wall clearance %.2f m' % Point(x, y).distance(walls))
        continue
    if arg == 'plan':
        for nm in ('L3', 'L4', 'Roof'):
            if nm in bpy.data.collections: bpy.data.collections[nm].hide_render = True
        for mob in (shell, furn):
            sh_c = mob.data
            bm = bmesh.new(); bm.from_mesh(sh_c)
            bmesh.ops.delete(bm, geom=[fc for fc in bm.faces if sh_c.materials[fc.material_index].name.split('.')[0] in ('Ceiling', 'Light_Emit')], context='FACES')
            bm.to_mesh(sh_c); bm.free()
        sc.view_settings.exposure = -0.4; sun.rotation_euler = Vector((0.2, 0.4, -1.0)).normalized().to_track_quat('-Z', 'Y').to_euler()
        cam.data.type = 'ORTHO'; cam.data.ortho_scale = 21.0
        cam.location = (-3.3, 2.9, Z + 20); cam.rotation_euler = (0, 0, 0)
        sc.render.resolution_x, sc.render.resolution_y = 900, 1500; sc.cycles.samples = 24
        sc.render.filepath = OUTR + 'plan.jpg'; bpy.ops.render.render(write_still=True)
        print('rendered plan')
    elif arg.startswith('pano:'):
        parts = arg.split(':'); room = parts[1]
        W, Hh = (int(v) for v in (parts[2] if len(parts) > 2 else '4096x2048').split('x'))
        smp = int(parts[3]) if len(parts) > 3 else 64
        x, y, yaw = VIEWS[room]
        cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'
        cam.location = (x, y, Z + 1.50); cam.rotation_euler = (math.radians(90), 0, math.radians(yaw - 90))   # image centre looks towards +y... see viewer
        sc.render.resolution_x, sc.render.resolution_y = W, Hh; sc.cycles.samples = smp
        sc.render.filepath = OUTR + f'pano_{room}_{W}.jpg'; bpy.ops.render.render(write_still=True)
        print('rendered', room, W, Hh, smp)
