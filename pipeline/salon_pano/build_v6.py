"""Salon panorama v6, real walls only.
Layers (top wins): render 03 (untouched inside its own frame) > render 01's TV wall (plane-mapped, fitted on real TV/bronze edges)
> AI fill L1/L2 (floor and furniture only within the glide). Colour of render 01 is matched per surface and a per-row offset
measured at render 03's edge is faded into render 01 over ~250 px, so there is no step at the join."""
import cv2,numpy as np
exec(open('compose.py').read().split("if __name__")[0])
fvv,VW,VH,aB,xr=np.load('rect_meta.npy'); s,tx,ty=np.load('/tmp/sim.npy')
r01=cv2.imread('/home/claude/duplexa_player/img/salon_tv.jpg'); K=r01.shape[1]/1600
rel=(uu-u0)/f-np.radians(aB); Xr=np.tan(rel)
xrect=VW/2+fvv*Xr; yrect=VH/2+fvv*((vv-v0)/f)*np.sqrt(1+Xr**2)
x01=(xrect-tx)/s; y01=(yrect-ty)/s
W01=cv2.remap(r01,(x01*K).astype(np.float32),(y01*K).astype(np.float32),cv2.INTER_CUBIC).astype(np.float32)
lim=np.select([x01<330,x01<425,x01<490,x01<600,x01<=990],[965,940,968,978,948],940)
wallL=(x01>=284)&(x01<=1230)&(y01>=0)&(y01<lim)&~((x01>826)&(x01<918)&(y01>848))
TV=(x01>=640)&(x01<=934)&(y01>=736)&(y01<=925); BR=(x01>=600)&(x01<=978)&(y01<950)&~TV; WH=~TV&~BR
bm=cv2.erode(bm.astype(np.uint8),np.ones((7,7),np.uint8))>0
dist03=cv2.distanceTransform(bm.astype(np.uint8),cv2.DIST_L2,5)
fitm=(dist03>4)&wallL
g0=base[fitm&WH].mean(0)/np.maximum(W01[fitm&WH].mean(0),1); W01=np.where(WH[...,None],W01*g0,W01)
for R in (TV,BR):
    m=R&fitm
    for c in range(3):
        a,b=np.linalg.lstsq(np.c_[W01[m][:,c],np.ones(m.sum())],base[m][:,c],rcond=None)[0]; W01[...,c]=np.where(R,W01[...,c]*a+b,W01[...,c])
# per-row offset at render 03's left edge, faded leftwards
left=np.argmax(bm,axis=1)                      # first column of render 03 in each row
D=np.zeros((CH,3),np.float32); has=np.zeros(CH,bool)
for yy in range(CH):
    x=left[yy]
    if bm[yy].any() and wallL[yy,x+1:x+7].all():
        D[yy]=base[yy,x+1:x+7].mean(0)-W01[yy,x+1:x+7].mean(0); has[yy]=True
D=cv2.GaussianBlur(D[:,None,:],(1,0),sigmaX=0.1,sigmaY=6)[:,0,:] if False else np.stack([cv2.GaussianBlur(D[:,c].reshape(-1,1),(1,25),0).ravel() for c in range(3)],1)
dx=(left[:,None]-np.arange(CW)[None,:]).astype(np.float32)          # distance to the left of render 03's edge
fade=np.clip(1-dx/250,0,1)*has[:,None]        # full offset inside render 03's frame, fading out to the left
W01+=D[:,None,:]*fade[...,None]
acc=np.zeros((CH,CW,3),np.float32); cov=np.zeros((CH,CW),bool)
for p,c in (('/home/claude/hf_out/L2_out.png',-62),('/home/claude/hf_out/L1_out.png',-32)):
    img,m=warp_step(p,c); w=weight(m) if cov.any() else m[...,None].astype(np.float32); acc=acc*(1-w)+img*w; cov|=m
# under render 01's sofa line: continue its plain vertical panels down over what the AI layer shows as wall
band=(x01>=284)&(x01<495)&(y01>=lim-2)&(y01<1010)
G=cv2.cvtColor(np.clip(acc,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
ext=band&(cv2.morphologyEx((G>172).astype(np.uint8),cv2.MORPH_OPEN,np.ones((7,7),np.uint8))>0)
Wext=cv2.remap(r01,(x01*K).astype(np.float32),(np.full_like(y01,932)*K).astype(np.float32),cv2.INTER_CUBIC).astype(np.float32)*g0
we=np.clip(cv2.GaussianBlur(ext.astype(np.float32),(0,0),2.0),0,1)[...,None]; acc=acc*(1-we)+Wext*we
w01=np.clip(cv2.GaussianBlur(wallL.astype(np.float32),(0,0),2.5),0,1)[...,None]
out=acc*(1-w01)+W01*w01; cov|=wallL
wb=np.where(wallL[...,None]|~cov[...,None],np.clip((dist03-1)/3,0,1)[...,None],np.clip((dist03-2)/32,0,1)[...,None])
wb=np.where(cov[...,None],wb,bm[...,None].astype(np.float32))
out=out*(1-wb)+base*wb
top=np.argmax(bm,axis=0); colok=bm.any(0)
ys=np.arange(CH)[:,None]
above=colok[None,:]&(ys<top[None,:])&(ys>=top[None,:]-90)&(x01>790)
src_row=np.clip(top+5,0,CH-1)
topcol=base[src_row,np.arange(CW)]                     # (CW,3)
fadeup=np.clip(1-(top[None,:]-ys)/90,0,1)[...,None]
ext_top=np.where(above[...,None],topcol[None,:,:],0)
wtop=above[...,None]*np.clip(fadeup*1.6,0,1)
out=out*(1-wtop)+ext_top*wtop
out=np.clip(out,0,255).astype(np.uint8)
cv2.imwrite('canvas_v6.png',out)
