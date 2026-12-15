"""Duplex A guide views for the photoreal (Higgsfield) pass: eye-level perspective renders of the Block A duplex, one or more per space,
framed like ADIBUILD's deck renders where the deck has one, plus a depth and a normal pass per view (inputs for the AI and for
pipeline/verify_edges.py, which checks that the AI kept the walls and openings).

Materials follow the viewer's fixed 'adibuild' look (components/alia-viewer/styles.ts): same textures, colours and texture sizes.
Run after build_duplex_a.py (it reads out/alia3868_duplex_a.blend). No AI service is called here.
usage: python duplex_a_guides.py [view ...] [--res=WxH] [--samples=N]      (no view names = all views)"""
import bpy, math, os, sys, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get('ALIA_ROOT') or os.path.dirname(HERE)
REPO = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'out') + '/'; G = OUT + 'duplex_a_guides/'; os.makedirs(G, exist_ok=True)
TEX = os.path.join(REPO, 'public', 'models', 'interior', 'tex') + '/'
ZG, ZM, EYE = 0.0, 3.40, 1.50

# name: (level z, eye (x, y), target (x, y, height above floor), horizontal fov deg, deck reference)
VIEWS = {
    'salon_tv':      (ZG, (-20.0, -4.7), (-14.8, -4.7, 1.6), 70, 'deck p6 left: facing sofas and the TV feature wall, glazing on the right'),
    'salon_curved':  (ZG, (-16.3, -3.6), (-22.0, -5.2, 1.5), 72, 'deck p6 right: curved sofa, red art on the relief wall, garden glass on the left'),
    'dining_stair':  (ZG, (-18.6, -4.8), (-20.6, 2.0, 1.7), 68, 'deck p7 left: dining table under the stair, red art on the left'),
    'salon_glazing': (ZG, (-18.4, 0.4), (-17.6, -7.3, 2.0), 72, 'deck p7 right: double-height front glazing with sheers'),
    'living':        (ZG, (-19.9, 4.3), (-22.3, 7.6, 1.3), 74, 'deck p12: panelled living room, sofa and TV wall'),
    'kitchen':       (ZG, (-17.0, 4.4), (-17.0, 7.9, 1.3), 74, 'deck p10/p11: U-shaped walnut kitchen, window over the sink'),
    'garden_front':  (ZG, (-15.6, -10.8), (-22.0, -11.6, 1.2), 72, 'deck p9: front garden, outdoor dining, building glass on the right'),
    'backyard':      (ZG, (-15.4, 9.0), (-22.0, 12.6, 1.2), 74, 'deck p13/p14: backyard lounge and outdoor kitchen'),
    'master1':       (ZM, (-18.1, 12.6), (-14.8, 11.6, 1.1), 86, 'deck p15: master bedroom 1, mauve bed, sheers on the left'),
    'master2':       (ZM, (-19.2, 13.3), (-22.4, 11.9, 1.1), 86, 'deck p16: master bedroom 2, relief wall over a walnut dado'),
    'bedroom3':      (ZM, (-14.3, 6.40), (-13.6, 3.6, 1.1), 86, 'deck p17: bedroom 3, double bed (owner chose the render)'),
    'p1_left':       (ZG, (-20.4, -2.2), (-15.59, -3.58, 1.5), 78, 'salon point 1 (render 03 spot) turned left: TV wall (style ref: render 01)'),
    'p1_center':     (ZG, (-20.4, -2.2), (-17.98, -6.57, 1.5), 78, 'salon point 1: render 03 direction, living room with the garden door'),
    'p1_right':      (ZG, (-20.4, -2.2), (-22.98, -6.49, 1.5), 78, 'salon point 1 turned right: curved sofa and red art wall (style ref: render 09)'),
    'r03cal':        (ZG, (-20.4, -2.2), (-18.114, -6.647, 1.5), 53.4, 'calibration: render 03 lens measured from its vanishing points'),
    'st_L1':         (ZG, (-20.4, -2.2), (-16.104, -4.760, 1.5), 72, 'salon pano fill step L1 (32 deg left of render 03)'),
    'st_R1':         (ZG, (-20.4, -2.2), (-21.079, -7.154, 1.5), 72, 'salon pano fill step R1 (35 deg right of render 03)'),
    'st_L2':         (ZG, (-20.4, -2.2), (-15.4005, -2.2698, 1.5), 72, 'salon pano fill step L2 (62 deg left of render 03)'),
    'bedroom4':      (ZM, (-21.6, 6.45), (-20.6, 3.6, 1.1), 86, 'deck p18: bedroom 4, twin beds'),
}

COMMON = {'Ceiling': ('#fbfaf8', None, None, 1, .9, 0), 'Plant_Leaf': ('#3f6b3a', None, None, 1, .7, 0), 'Screen': ('#050506', None, None, 1, .15, 0),
          'Floor_Balcony': (None, 'porcelain', 'tile_n', 1.2, .6, 0), 'Grass': ('#5c7d3e', None, None, 1, 1, 0)}
# (colour, map, normal map, texture size in metres, roughness, metalness): the 'adibuild' entries of styles.ts
ADI = {'Wall': ('#f3f0ea', 'plaster', None, 2, .9, 0), 'Floor': (None, 'marble_grey', None, 2.4, .28, 0),
       'Floor_Wood': (None, 'wood_oak', 'wood_oak_n', 2, .5, 0), 'Stone': (None, 'marble_slab', None, 1.4, .22, 0),
       'Stone_Dark': ('#c9c9cc', 'marble_stair', None, 1.6, .25, 0), 'Wood': (None, 'wood_walnut', None, 1.6, .5, 0),
       'Panel_Oak': (None, 'oak_panel', None, 2.4, .55, 0), 'Bronze': ('#a78f73', None, None, 1, .45, .35), 'Relief': ('#f4f1eb', None, None, 1, .85, 0),
       'Fabric_Main': ('#dedbd4', 'fabric', 'fabric_n', .35, .95, 0), 'Fabric_Accent': ('#b3a390', 'fabric', 'fabric_n', .35, .95, 0),
       'Fabric_Burgundy': ('#8a5a5c', 'fabric', 'fabric_n', .35, .95, 0), 'Fabric_Blush': ('#ead9d0', 'fabric', 'fabric_n', .35, .95, 0),
       'Fabric_Grey': ('#6e6f73', 'fabric', 'fabric_n', .35, .95, 0), 'Bedding': ('#f6f4f0', 'fabric', None, .4, .95, 0),
       'Rug': ('#e6ddcf', 'rug', None, 2.5, 1, 0), 'Rug_Burgundy': ('#7c3336', 'rug', None, 2.5, 1, 0), 'Rug_Pink': ('#dcb9ae', 'rug', None, 2.5, 1, 0),
       'Cabinet': ('#cdbfa9', None, None, 1, .4, 0), 'Cabinet_Dark': ('#2b2b2e', None, None, 1, .35, 0), 'Black': ('#121213', None, None, 1, .4, 0),
       'Concrete': ('#a9a8a3', 'plaster', None, 1.5, .9, 0), 'Ceramic': ('#f6f6f3', None, None, 1, .2, 0), 'Metal': ('#1b1b1c', None, None, 1, .4, 1),
       'Curtain': ('#f5f2ea', None, None, 1, .95, 0), 'Plant_Pot': ('#d9d4ca', None, None, 1, .8, 0), 'Art': (None, 'art_red', None, 3.0, .8, 0),
       'Plant_Leaf': ('#3c5a33', None, None, 1, .9, 0), 'Grass': ('#567a3c', None, None, 1, 1, 0), 'Frame': ('#232324', None, None, 1, .45, .6)}
LOOK = {**COMMON, **ADI}

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1,)

def image(name, srgb):
    key = name + ('' if srgb else '_n')
    if key in bpy.data.images: return bpy.data.images[key]
    im = bpy.data.images.load(TEX + name + '.jpg'); im.name = key
    if not srgb: im.colorspace_settings.name = 'Non-Color'
    return im

def restyle(m):
    """Rebuild a material from the viewer's look. The bake left neutral albedo and lightmap image nodes in these materials."""
    base = m.name.split('.')[0]
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0], out.inputs[0])
    if base == 'Glass':
        b.inputs['Base Color'].default_value = (.85, .9, .9, 1); b.inputs['Roughness'].default_value = 0.02; b.inputs['Alpha'].default_value = 0.08
        return
    if base == 'Light_Emit':
        b.inputs['Emission Color'].default_value = (1, .86, .7, 1); b.inputs['Emission Strength'].default_value = 6; return
    col, mp, nm, size, rough, metal = LOOK.get(base, ('#d8d6d2', None, None, 1, .8, 0))
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    rgb = lin(col) if col else (1, 1, 1, 1)
    uv = None
    if mp or nm:
        tc = nt.nodes.new('ShaderNodeUVMap'); tc.uv_map = 'UV0'
        mapn = nt.nodes.new('ShaderNodeMapping'); mapn.inputs['Scale'].default_value = (1 / size, 1 / size, 1)
        nt.links.new(tc.outputs[0], mapn.inputs['Vector']); uv = mapn.outputs[0]
    if mp:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(mp, True); nt.links.new(uv, t.inputs[0])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1
        nt.links.new(t.outputs['Color'], mix.inputs['A']); mix.inputs['B'].default_value = rgb
        nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    else:
        b.inputs['Base Color'].default_value = rgb
    if nm:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(nm, False); nt.links.new(uv, t.inputs[0])
        nmap = nt.nodes.new('ShaderNodeNormalMap'); nmap.uv_map = 'UV0'; nmap.inputs['Strength'].default_value = 0.6
        nt.links.new(t.outputs['Color'], nmap.inputs['Color']); nt.links.new(nmap.outputs[0], b.inputs['Normal'])

def aux(path, kind):
    """depth: 16-bit grey, distance along the view axis / 40 m. normal: world normal * 0.5 + 0.5. Same encoding as b2_build.py."""
    m = bpy.data.materials.new('Aux_' + kind); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    if kind == 'depth':
        cd = nt.nodes.new('ShaderNodeCameraData'); mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'DIVIDE'; mt.inputs[1].default_value = 40.0
        nt.links.new(cd.outputs['View Z Depth'], mt.inputs[0]); nt.links.new(mt.outputs[0], em.inputs['Color'])
    else:
        ge = nt.nodes.new('ShaderNodeNewGeometry'); vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'
        vm.inputs[1].default_value = (.5, .5, .5); vm.inputs[2].default_value = (.5, .5, .5)
        nt.links.new(ge.outputs['Normal'], vm.inputs[0]); nt.links.new(vm.outputs[0], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    vl = bpy.context.view_layer; vs = sc.view_settings; ims = sc.render.image_settings
    old = (vs.view_transform, vs.exposure, sc.cycles.samples, sc.cycles.use_denoising, ims.file_format, ims.color_depth, ims.color_mode, sc.render.filepath)
    hidden = [o for o in sc.objects if o.type == 'MESH' and o.name == 'IntGlass' and not o.hide_render]
    for o in hidden: o.hide_render = True
    vl.material_override = m; vs.view_transform = 'Standard'; vs.exposure = 0; sc.cycles.samples = 1; sc.cycles.use_denoising = False
    ims.file_format = 'PNG'; ims.color_mode = 'BW' if kind == 'depth' else 'RGB'; ims.color_depth = '16' if kind == 'depth' else '8'
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    vl.material_override = None
    for o in hidden: o.hide_render = False
    vs.view_transform, vs.exposure, sc.cycles.samples, sc.cycles.use_denoising, ims.file_format, ims.color_depth, ims.color_mode, sc.render.filepath = old

bpy.ops.wm.open_mainfile(filepath=OUT + 'alia3868_duplex_a.blend')
sc = bpy.context.scene
for m in bpy.data.materials:
    if not m.name.startswith('P_') and m.users: restyle(m)
for name in ('IntShell', 'IntFurn', 'IntGlass'):
    o = bpy.data.objects.get(name)
    if o and 'UV0' in o.data.uv_layers: o.data.uv_layers['UV0'].active_render = True
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0.6
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
cam = bpy.data.objects.new('GuideCam', bpy.data.cameras.new('GuideCam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.clip_start = 0.05

args = [a for a in sys.argv[1:] if not a.startswith('--') and a in VIEWS]
res = next((a[6:] for a in sys.argv if a.startswith('--res=')), '1536x1024'); W, H = (int(v) for v in res.split('x'))
smp = int(next((a[10:] for a in sys.argv if a.startswith('--samples=')), '48'))
meta = {}
for name in (args or list(VIEWS)):
    z, (x, y), (tx, ty, th), fov, note = VIEWS[name]
    cam.location = (x, y, z + EYE)
    d = Vector((tx - x, ty - y, (z + th) - (z + EYE)))
    pitch = math.atan2(d.z, d.xy.length)
    cam.rotation_euler = (math.radians(90), 0, math.atan2(d.y, d.x) - math.pi / 2)   # level camera: verticals stay vertical
    cam.data.angle = math.radians(fov)
    cam.data.shift_y = max(  # look up or down by lens shift, not by tilting
        -0.3, min(0.3, math.tan(pitch) / (2 * math.tan(math.radians(fov) / 2)) * (W / H)))
    sc.render.resolution_x, sc.render.resolution_y = W, H; sc.cycles.samples = smp
    sc.render.filepath = G + f'guide_{name}.jpg'; bpy.ops.render.render(write_still=True)
    aux(G + f'guide_{name}_depth.png', 'depth'); aux(G + f'guide_{name}_normal.png', 'normal')
    meta[name] = {'level_z': z, 'eye': [x, y, z + EYE], 'target': [tx, ty, z + th], 'hfov_deg': fov, 'shift_y': round(cam.data.shift_y, 3), 'deck_reference': note}
    print('rendered guide', name)
old = json.load(open(G + 'views.json')) if os.path.exists(G + 'views.json') else {}
old.update(meta); json.dump(old, open(G + 'views.json', 'w'), indent=1)
