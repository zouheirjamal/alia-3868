import cv2,numpy as np,sys
name,out=sys.argv[1],sys.argv[2]
d='/home/claude/pano/steps/'
ref=cv2.imread(d+f'{name}_view.png'); m=cv2.imread(d+f'{name}_mask.png',0); o=cv2.imread(out)
if o.shape!=ref.shape: o=cv2.resize(o,(ref.shape[1],ref.shape[0]),interpolation=cv2.INTER_AREA)
keep=cv2.erode((m==0).astype(np.uint8),np.ones((41,41),np.uint8))>0
g1=cv2.cvtColor(ref,cv2.COLOR_BGR2GRAY).astype(np.float32); g2=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(np.float32)
diff=np.abs(ref.astype(int)-o.astype(int)).mean(2)
print(f'{name}: kept-area mean colour difference {diff[keep].mean():.1f}/255, 95th pct {np.percentile(diff[keep],95):.1f}')
# geometric shift: phase correlation on the kept bounding box
ys,xs=np.where(keep); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
win=cv2.createHanningWindow((x1-x0+1,y1-y0+1),cv2.CV_32F)
a=np.where(keep,g1,0)[y0:y1+1,x0:x1+1]; b=np.where(keep,g2,0)[y0:y1+1,x0:x1+1]
(sx,sy),r=cv2.phaseCorrelate(a,b,win); print(f'{name}: overall shift dx={sx:+.2f}px dy={sy:+.2f}px (response {r:.2f})')
# local shifts in a grid of tiles (detect warping / moved objects)
T=160; bad=[]
for ty in range(y0,y1-T,T):
  for tx in range(x0,x1-T,T):
    k=keep[ty:ty+T,tx:tx+T]
    if k.mean()<0.98: continue
    p,q=g1[ty:ty+T,tx:tx+T],g2[ty:ty+T,tx:tx+T]
    if p.std()<6: continue
    (ex,ey),rr=cv2.phaseCorrelate(p,q,cv2.createHanningWindow((T,T),cv2.CV_32F))
    if abs(ex)>1.5 or abs(ey)>1.5: bad.append((tx,ty,round(ex,1),round(ey,1)))
print(f'{name}: textured tiles with local shift >1.5px: {len(bad)}', bad[:12])
# heat map
hm=cv2.applyColorMap(np.clip(diff*4,0,255).astype(np.uint8),cv2.COLORMAP_INFERNO); hm[~keep]=(hm[~keep]*0.25).astype(np.uint8)
cv2.imwrite(f'/home/claude/hf_out/{name}_diff.jpg',cv2.resize(hm,(1280,720)))
