"""Audit: register the deck's rendered plans to the model frame (scale + offset, no rotation) on the wall pixels,
report the residual, and save the transforms. px = ox + s*x ; py = oy - s*y  (x, y in model metres)."""
import json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.optimize import minimize
from shapely.geometry import Polygon
from shapely.ops import unary_union
from PIL import ImageDraw
inv=json.load(open('inventory.json')); R=inv['regions']
def geom(k): return unary_union([Polygon(q['outer'],q['holes']).buffer(0) for q in R[k]])
RES=0.02; X0,Y0,X1,Y1=-25,-17,-9,16
def raster(g):
    W=int((X1-X0)/RES); H=int((Y1-Y0)/RES); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        d.polygon([((x-X0)/RES,(Y1-y)/RES) for x,y in q.exterior.coords],fill=255)
        for h in q.interiors: d.polygon([((x-X0)/RES,(Y1-y)/RES) for x,y in h.coords],fill=0)
    return np.asarray(im)>0
def wallmask(path):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]
    slate=(abs(r-74)<30)&(abs(g-85)<30)&(abs(b-96)<30)&(b>=r)
    black=(r<45)&(g<45)&(b<45)
    m=ndi.binary_opening(slate|black,iterations=2)
    return m
out={}
for name,img,walls,init in (('ground','deck_p1.png','wallsG',(89.2,2021,1267)),('first','deck_p3.png','wallsM',(105.0,2613,1614))):
    m=wallmask(img); ys,xs=np.nonzero(m); sel=np.random.default_rng(1).choice(len(xs),min(40000,len(xs)),replace=False); xs,ys=xs[sel],ys[sel]
    wr=raster(geom(walls)); dt=ndi.distance_transform_edt(~wr)*RES
    def dist(p):
        s,ox,oy=p; x=(xs-ox)/s; y=(oy-ys)/s
        i=np.clip(((Y1-y)/RES).astype(int),0,dt.shape[0]-1); j=np.clip(((x-X0)/RES).astype(int),0,dt.shape[1]-1)
        inside=(x>X0)&(x<X1)&(y>Y0)&(y<Y1); d=np.where(inside,dt[i,j],1.0); return d
    f=lambda p: np.minimum(dist(p),0.25).mean()
    best=None
    for ds in (-3,-1.5,0,1.5,3):
        for dx in (-25,0,25):
            for dy in (-25,0,25):
                r=minimize(f,(init[0]+ds,init[1]+dx,init[2]+dy),method='Nelder-Mead',options=dict(xatol=0.01,fatol=1e-6,maxiter=600))
                if best is None or r.fun<best.fun: best=r
    d=dist(best.x); inl=d<0.25
    print(name,'scale %.2f px/m  ox %.1f oy %.1f'%tuple(best.x),'| image wall px matched within 3 cm: %.0f%%, 5 cm: %.0f%%, 25 cm: %.0f%% | median residual of matched px: %.1f cm, p90: %.1f cm'%((d<0.03).mean()*100,(d<0.05).mean()*100,inl.mean()*100,np.median(d[inl])*100,np.percentile(d[inl],90)*100))
    out[name]=dict(img=img,s=best.x[0],ox=best.x[1],oy=best.x[2])
json.dump(out,open('align.json','w'),indent=1)
