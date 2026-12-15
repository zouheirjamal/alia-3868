"""Apply a furniture style set (JSON) to the Duplex A blend: clear the zone's existing furniture, add the style's pieces as ONE
separate object (swappable), add the listed shell pieces. usage: python apply_style.py style.json in.blend out.blend"""
import bpy, bmesh, json, math, sys
from mathutils import Vector, Matrix
S = json.load(open(sys.argv[1])); bpy.ops.wm.open_mainfile(filepath=sys.argv[2]); sc = bpy.context.scene
M = {m.name.split('.')[0]: m for m in bpy.data.materials}
need = {p.get('mat') or p.get('fabric') for p in S['pieces'] + S['shell_additions']} | {'Plant_Leaf', 'Plant_Pot', 'Fabric_Main'}
print('missing materials:', [n for n in need if n and n not in M])
# 1) clear the zone in the furniture and props meshes (keep curtains), and the old TV screen
R = S['clear_region']; keep = set(R['keep_materials'])
for name in ('IntFurn', 'IntProps'):
    ob = bpy.data.objects.get(name)
    if not ob: continue
    bm = bmesh.new(); bm.from_mesh(ob.data); mw = ob.matrix_world; dead = []
    for f in bm.faces:
        c = mw @ f.calc_center_median(); mat = ob.material_slots[f.material_index].material.name.split('.')[0] if ob.material_slots else ''
        inzone = R['x'][0] < c.x < R['x'][1] and R['y'][0] < c.y < R['y'][1] and mat not in keep
        if inzone or mat == 'Screen': dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(ob.data); bm.free(); print(name, 'removed faces:', len(dead))
# 2) build the style object
me = bpy.data.meshes.new('Style_' + S['name']); ob = bpy.data.objects.new('Style_' + S['name'], me); sc.collection.objects.link(ob)
bm = bmesh.new(); slots = []
def slot(n):
    if n not in slots: slots.append(n)
    return slots.index(n)
def box(x0, x1, y0, y1, z0, z1, mat, rot=None, pivot=None):
    r = bmesh.ops.create_cube(bm, size=1.0); vs = r['verts']
    for v in vs:
        v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
        if rot is not None:
            d = v.co.xy - Vector(pivot); c, s = math.cos(rot), math.sin(rot)
            v.co.x, v.co.y = pivot[0] + c * d.x - s * d.y, pivot[1] + s * d.x + c * d.y
    k = slot(mat)
    for f in {f for v in vs for f in v.link_faces}: f.material_index = k
def cyl(x, y, r, z0, z1, mat, seg=40):
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=z1 - z0)
    for v in res['verts']: v.co += Vector((x, y, (z0 + z1) / 2))
    k = slot(mat)
    for f in {f for v in res['verts'] for f in v.link_faces}: f.material_index = k
def sofa(x, y, back, sh, bh, fab, chaise=None):
    t = 0.24; arm = 0.20
    box(x[0], x[1], y[0], y[1], 0.0, sh, fab)                                    # seat block
    if back == 'north': box(x[0], x[1], y[1] - t, y[1], sh, bh, fab); ends = ('x', y)
    elif back == 'south': box(x[0], x[1], y[0], y[0] + t, sh, bh, fab); ends = ('x', y)
    elif back == 'west': box(x[0], x[0] + t, y[0], y[1], sh, bh, fab); ends = ('y', x)
    else: box(x[1] - t, x[1], y[0], y[1], sh, bh, fab); ends = ('y', x)
    if ends[0] == 'x':
        box(x[1] - arm, x[1], y[0], y[1], sh, sh + 0.18, fab)
        if not chaise: box(x[0], x[0] + arm, y[0], y[1], sh, sh + 0.18, fab)
    else:
        box(x[0], x[1], y[0], y[0] + arm, sh, sh + 0.18, fab); box(x[0], x[1], y[1] - arm, y[1], sh, sh + 0.18, fab)
    if chaise: box(chaise['x'][0], chaise['x'][1], chaise['y'][0], chaise['y'][1], 0.0, sh, fab)
for p in S['pieces']:
    k = p['kind']
    if k == 'sofa': sofa(p['x'], p['y'], p['back'], p['seat_h'], p['back_h'], p['fabric'], p.get('chaise'))
    elif k == 'box': box(*p['x'], *p['y'], *p['z'], p['mat'])
    elif k == 'cyl': cyl(p['x'], p['y'], p['r'], 0.0, p['h'], p['mat'])
    elif k == 'sofa_rot':
        a = math.radians(p['facing_deg']) - math.pi / 2; L, D = p['len'], p['depth']; cx, cy = p['cx'], p['cy']
        # local frame: x along the sofa, y = facing direction; back at local y = -D/2
        # local +x points to the sofa's right hand (seen sitting on it); the chaise sits on its left end (local -x) and runs 0.6 m further forward
        box(cx - L / 2, cx + L / 2, cy - D / 2, cy + D / 2, 0, p['seat_h'], p['fabric'], a, (cx, cy))
        box(cx - L / 2 + p.get('chaise_w', 0.9), cx + L / 2, cy - D / 2, cy - D / 2 + 0.24, p['seat_h'], p['back_h'], p['fabric'], a, (cx, cy))   # back on the main block only
        box(cx + L / 2 - 0.2, cx + L / 2, cy - D / 2, cy + D / 2, p['seat_h'], p['seat_h'] + 0.18, p['fabric'], a, (cx, cy))   # right arm
        box(cx - L / 2, cx - L / 2 + p.get('chaise_w', 0.9), cy + D / 2, cy + D / 2 + p.get('chaise_fwd', 0.6), 0, p['seat_h'], p['fabric'], a, (cx, cy))   # chaise
    elif k == 'plant':
        cyl(p['x'], p['y'], 0.28, 0.0, 0.55, 'Plant_Pot')
        for i, (dx, dy, dz, r) in enumerate(((0, 0, 1.55, 0.55), (0.2, 0.15, 1.95, 0.45), (-0.2, -0.1, 1.2, 0.5), (0.05, -0.2, 2.2, 0.35))):
            s = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
            for v in s['verts']: v.co += Vector((p['x'] + dx, p['y'] + dy, dz))
            kk = slot('Plant_Leaf')
            for f in {f for v in s['verts'] for f in v.link_faces}: f.material_index = kk
for p in S['shell_additions']:
    if p['kind'] == 'door_frame':
        x0, x1 = p['x']; y = p['y']; w = 0.06
        box(x0, x0 + w, y - 0.04, y + 0.04, 0, p['h'], p['mat']); box(x1 - w, x1, y - 0.04, y + 0.04, 0, p['h'], p['mat'])
        box(x0, x1, y - 0.04, y + 0.04, p['h'] - w, p['h'], p['mat'])
    elif p['kind'] == 'sheers':
        x = p['x'][0]; i = 0
        while x < p['x'][1]:
            yy = p['y'] + (0.03 if i % 2 else -0.03); g = p['gap_x'][0] < x < p['gap_x'][1]
            box(x, x + 0.10, yy - 0.035, yy + 0.035, p['gap_h'] if g else 0.02, 6.0, p['mat']); x += 0.085; i += 1
bm.to_mesh(me); bm.free()
for n in slots: me.materials.append(M.get(n) or M['Fabric_Main'])
mod = ob.modifiers.new('bevel', 'BEVEL'); mod.width = 0.03; mod.segments = 2; mod.limit_method = 'ANGLE'
for poly in me.polygons: poly.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[3]); print('saved', sys.argv[3], 'pieces', len(S['pieces']))
