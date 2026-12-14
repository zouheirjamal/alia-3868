"""GLB -> glTF JSON with the binary chunk embedded as base64 (for hosts that do not serve .glb).
usage: glb_to_json.py in.glb out.json [image_dir [uri_prefix]]
With image_dir, embedded textures are written next to out.json as <image_dir>/<n>.<ext> and referenced by URI
(blob: image fetches are blocked by a strict connect-src CSP)."""
import sys, json, struct, base64, os
d=open(sys.argv[1],'rb').read(); assert d[:4]==b'glTF'
jl=struct.unpack_from('<I',d,12)[0]; j=json.loads(d[20:20+jl]); o=20+jl
bl=struct.unpack_from('<I',d,o)[0]; b=d[o+8:o+8+bl]
if len(sys.argv)>3:
    prefix=sys.argv[4] if len(sys.argv)>4 else ''      # e.g. 'duplex-a/' when the JSON sits in a sub-folder of the page
    sub=sys.argv[3]; out=os.path.join(os.path.dirname(sys.argv[2]),sub); os.makedirs(out,exist_ok=True)
    for i,im in enumerate(j.get('images',[])):
        if 'bufferView' not in im: continue
        v=j['bufferViews'][im.pop('bufferView')]; ext='png' if im.pop('mimeType','image/jpeg')=='image/png' else 'jpg'
        s=v.get('byteOffset',0); open(os.path.join(out,f'{i}.{ext}'),'wb').write(b[s:s+v['byteLength']]); im['uri']=f'{prefix}{sub}/{i}.{ext}'
j['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(b).decode()
json.dump(j,open(sys.argv[2],'w'),separators=(',',':')); print(sys.argv[2],len(b))
