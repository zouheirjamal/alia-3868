"""Render normal (+depth) passes of the Duplex A model for a list of camera poses, in ONE Blender session.
usage: python pose_render.py poses.json   ->  poses: [{name,x,y,z,heading,hfov,W,H,furn}]   heading: plan degrees (0 = +x east)"""
import bpy, json, math, sys, os
P=json.load(open(sys.argv[1])); OUT=os.path.dirname(os.path.abspath(sys.argv[1]))+'/'
bpy.ops.wm.open_mainfile(filepath=os.environ.get('BLEND','/home/claude/dupbuild/out/alia3868_duplex_a.blend'))
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=1; sc.cycles.use_denoising=False
sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=0
cam=bpy.data.objects.new('C',bpy.data.cameras.new('C')); sc.collection.link(cam) if hasattr(sc.collection,'link') else sc.collection.objects.link(cam); sc.camera=cam
cam.data.sensor_fit='HORIZONTAL'; cam.data.clip_start=0.05
def mat(kind):
    m=bpy.data.materials.new(kind); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission')
    if kind=='depth':
        cd=nt.nodes.new('ShaderNodeCameraData'); d=nt.nodes.new('ShaderNodeMath'); d.operation='DIVIDE'; d.inputs[1].default_value=40
        nt.links.new(cd.outputs['View Z Depth'],d.inputs[0]); nt.links.new(d.outputs[0],e.inputs['Color'])
    else:
        g=nt.nodes.new('ShaderNodeNewGeometry'); v=nt.nodes.new('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'
        v.inputs[1].default_value=(.5,.5,.5); v.inputs[2].default_value=(.5,.5,.5); nt.links.new(g.outputs['Normal'],v.inputs[0]); nt.links.new(v.outputs[0],e.inputs['Color'])
    nt.links.new(e.outputs[0],o.inputs['Surface']); return m
MN,MD=mat('normal'),mat('depth'); vl=bpy.context.view_layer
furn=[o for o in sc.objects if o.type=='MESH' and (o.name.startswith('IntFurn') or o.name.startswith('Style_') or o.name.startswith('P_') or 'prop' in o.name.lower())]
glass=[o for o in sc.objects if o.type=='MESH' and 'Glass' in o.name]
for o in glass: o.hide_render=True
ims=sc.render.image_settings
for p in P:
    for o in furn: o.hide_render=not p.get('furn',False)
    cam.location=(p['x'],p['y'],p['z']); cam.rotation_euler=(math.radians(90+p.get('pitch',0)),0,math.radians(p['heading'])-math.pi/2)
    cam.data.angle=math.radians(p['hfov']); cam.data.type='PANO' if p.get('pano') else 'PERSP'
    if p.get('pano'):
        cam.data.panorama_type='EQUIRECTANGULAR' if hasattr(cam.data,'panorama_type') else None
        try: cam.data.cycles.panorama_type='EQUIRECTANGULAR'
        except Exception: pass
    sc.render.resolution_x,sc.render.resolution_y=p['W'],p['H']; sc.render.resolution_percentage=100
    for kind,m in (('normal',MN),('depth',MD)):
        if kind=='depth' and not p.get('depth',True): continue
        vl.material_override=m; ims.file_format='PNG'; ims.color_mode='BW' if kind=='depth' else 'RGB'; ims.color_depth='16' if kind=='depth' else '8'
        sc.render.filepath=OUT+f"{p['name']}_{kind}.png"; bpy.ops.render.render(write_still=True)
    vl.material_override=None
print('furniture objects toggled:',[o.name for o in furn][:8])
