# Flags frames that differ sharply from both neighbours (render glitches).
import subprocess, sys, numpy as np
W,H=160,90
raw=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf',f'scale={W}:{H}','-pix_fmt','gray','-f','rawvideo','-'],capture_output=True).stdout
a=np.frombuffer(raw,np.uint8).reshape(-1,H,W).astype(np.float32)
mid=(a[:-2]+a[2:])/2; d=np.abs(a[1:-1]-mid).mean((1,2)); n=np.abs(a[2:]-a[:-2]).mean((1,2))/2
bad=[(i+1,round(float(d[i]),1)) for i in range(len(d)) if d[i]>4 and d[i]>3*n[i]+1]
print(len(a),'frames; suspect:',bad)
