"""Compose the salon panorama: render 03 + accepted fill steps, with 32 px feathered joins (no hard edge lines)."""
import cv2,numpy as np
f,u0,v0,CW,CH,cx,cy=np.load('canvas_meta.npy'); CW,CH=int(CW),int(CH)
W,H=2560,1440; fv=(W/2)/np.tan(np.radians(36)); FE=32
uu,vv=np.meshgrid(np.arange(CW,dtype=np.float32),np.arange(CH,dtype=np.float32))
def warp_step(path,c):
    rel=(uu-u0)/f-np.radians(c); ok=np.abs(rel)<np.radians(36)
    X=np.tan(np.where(ok,rel,0)); x=W/2+fv*X; y=H/2+fv*((vv-v0)/f)*np.sqrt(1+X**2)
    inside=ok&(x>=1)&(x<=W-2)&(y>=1)&(y<=H-2)
    img=cv2.remap(cv2.imread(path),np.where(inside,x,-1).astype(np.float32),np.where(inside,y,-1).astype(np.float32),cv2.INTER_CUBIC)
    return img.astype(np.float32),inside
def weight(m):   # 0 at the region's border, 1 after FE px inside
    d=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5); return np.clip((d-2)/FE,0,1)[...,None]
src=cv2.imread('r03.jpg')
X=(uu-u0)/f; okc=np.cos(X)>0.05
mx=np.where(okc,cx+f*np.tan(X),-1).astype(np.float32); my=np.where(okc,cy+(vv-v0)/np.maximum(np.cos(X),0.05),-1).astype(np.float32)
base=cv2.remap(src,mx,my,cv2.INTER_CUBIC).astype(np.float32); bm=(mx>=1)&(mx<=src.shape[1]-2)&(my>=1)&(my<=src.shape[0]-2)
def compose(steps):
    """steps from lowest to highest priority; render 03 always goes on top. Each layer is feathered at its own border."""
    acc=np.zeros((CH,CW,3),np.float32); cov=np.zeros((CH,CW),bool)
    for path,c in steps:
        img,m=warp_step(path,c); w=weight(m)
        if not cov.any(): w=m[...,None].astype(np.float32)
        acc=acc*(1-w)+img*w; cov|=m
    wb=np.where(cov[...,None],weight(bm),bm[...,None].astype(np.float32)); out=acc*(1-wb)+base*wb; cov|=bm
    return np.clip(out,0,255).astype(np.uint8),cov
if __name__=='__main__':
    import sys
    out,cov=compose([('/home/claude/hf_out/L2_out.png',-62),('/home/claude/hf_out/L1_out.png',-32)])
    cv2.imwrite('canvas_v3.png',out); cv2.imwrite('canvas_v3_known.png',cov.astype(np.uint8)*255)
