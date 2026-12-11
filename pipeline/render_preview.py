import bpy, math, sys
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/user/alia/out/alia3868_grey.blend')
sc=bpy.context.scene
if 'Units' in bpy.data.collections: bpy.data.collections['Units'].hide_render=True
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=32; sc.cycles.use_denoising=True
sc.render.resolution_x,sc.render.resolution_y=1400,900
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(0.62,0.74,0.9,1); bg.inputs[1].default_value=0.9
sun=bpy.data.objects.new('Sun',bpy.data.lights.new('Sun','SUN')); sc.collection.objects.link(sun)
sun.data.energy=3.5; sun.rotation_euler=(math.radians(50),0,math.radians(-35))
cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera=cam
def look(loc,target,lens):
    cam.location=loc; d=Vector(target)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
views={'duplex':((-1.5,-5.8,1.6),(-8.6,0.5,2.6),17),'stairA':((-13,-14,30),(-12.7,2.2,8),35),'front':((-4,-62,9),(-4,0,9.5),32),'aerial':((-48,-52,42),(-4,2,6),30),'back':((30,55,25),(-4,2,8),30)}
for n in sys.argv[sys.argv.index('--')+1:]:
    look(*views[n]); sc.render.filepath=f'/home/user/alia/out/prev_{n}.png'; bpy.ops.render.render(write_still=True)
