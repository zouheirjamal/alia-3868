"""Export the model as glTF JSON with its buffer embedded as base64 (for hosts that do not serve .glb)."""
import bpy, json, base64, os, sys
out=sys.argv[sys.argv.index('--')+1]
tmp='/home/user/alia/out/gltf_tmp'; os.makedirs(tmp,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/home/user/alia/out/alia3868_grey.blend')
bpy.ops.export_scene.gltf(filepath=tmp+'/alia3868.gltf',export_format='GLTF_SEPARATE',export_apply=True)
j=json.load(open(tmp+'/alia3868.gltf'))
b=open(tmp+'/'+j['buffers'][0]['uri'],'rb').read()
j['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(b).decode()
json.dump(j,open(out,'w'),separators=(',',':'))
print('wrote',out,os.path.getsize(out))
