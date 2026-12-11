"""Alia 3868: CAD-layer PDF -> plan.json (metres, world coords; +X east/right, +Y = back of plot, front facade at -Y)."""
import json, cv2, numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString
from shapely.ops import unary_union
from rast import rast, segs, DOC
K=8
WALL=['A-WALL-PATT','FB-WALL-PATT','column','S-COLS','I-WALL','retaining wall','h.col']
GLAZ=['A-GLAZ','FB-GLAZ','FB-GLAZp','A-GLAZ-CURT','A-GLAZ-CWMG']
DOOR=['A-DOOR','FB-DOOR','A-DOOR-FRAM']
EDGE=['FB-Stone','Stone','FB-Plaster','Plaster']
# elevator X centres per page (pt), found from the CAD symbols: A1, A2, B, C
ELEV={0:[(228.7,429.6),(257.3,429.6),(466.1,428.7),(538.3,428.7)],
      1:[(256.7,398.8),(279.7,398.8),(447.4,400.6),(504.1,400.6)],
      2:[(267.0,461.1),(290.9,461.1),(463.6,462.6),(524.7,462.3)]}
PT_PER_M_P1=17.365  # calibrated: Block A salon 790+212=1002 cm = 174.0 pt
def page_to_p1(pg):
    P=np.array(ELEV[pg]); Q=np.array(ELEV[0])
    Pm,Qm=P.mean(0),Q.mean(0)
    s=np.sum((P-Pm)*(Q-Qm))/np.sum((P-Pm)**2)
    res=Q-(s*(P-Pm)+Qm); print('page',pg+1,'scale vs p1',round(s,4),'residual pt',np.round(np.abs(res).max(),2))
    return lambda x,y:( (s*(x-Pm[0])+Qm[0]), (s*(y-Pm[1])+Qm[1]) ), s
O=np.array(ELEV[0][2])  # origin = Block B lift
def to_world(pg):
    f,s=page_to_p1(pg)
    def w(px,py):  # raster px -> metres
        x,y=f(px/K,py/K); return ((x-O[0])/PT_PER_M_P1, -(y-O[1])/PT_PER_M_P1)
    return w, s
def contours_to_polys(mask, w, eps=1.5, min_area_m2=0.01):
    cs,h=cv2.findContours(mask,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_SIMPLE)
    polys=[]
    if h is None: return polys
    h=h[0]
    for i,c in enumerate(cs):
        if h[i][3]!=-1: continue
        def conv(cc):
            cc=cv2.approxPolyDP(cc,eps,True)[:,0,:]
            return [w(float(x),float(y)) for x,y in cc]
        outer=conv(c)
        if len(outer)<3: continue
        holes=[]; j=h[i][2]
        while j!=-1:
            hh=conv(cs[j])
            if len(hh)>=3: holes.append(hh)
            j=h[j][0]
        p=Polygon(outer,holes).buffer(0)
        if p.area>=min_area_m2: polys.append(p)
    return polys
def geo(p):
    ps=[p] if isinstance(p,Polygon) else list(getattr(p,'geoms',[]))
    out=[]
    for q in ps:
        if not isinstance(q,Polygon) or q.area<0.005: continue
        q=q.simplify(0.01)
        out.append({'outer':[list(map(lambda v:round(v,3),c)) for c in q.exterior.coords[:-1]],
                    'holes':[[list(map(lambda v:round(v,3),c)) for c in r.coords[:-1]] for r in q.interiors]})
    return out
def comp_rects(mask):
    n,l,st,_=cv2.connectedComponentsWithStats(mask)
    return n,l,st
def floor(pg):
    w,s=to_world(pg)
    px_per_m = K*PT_PER_M_P1/s   # raster px per metre on this page
    ker=lambda m: max(1,int(round(m*px_per_m)))
    wall=np.array(rast(pg,WALL,k=K,w=2))
    wall=cv2.morphologyEx(wall,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    wall=cv2.morphologyEx(wall,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    gl=np.array(rast(pg,GLAZ,k=K,w=2))
    gl=cv2.morphologyEx(gl,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_RECT,(ker(0.3),ker(0.3))))
    gl=cv2.dilate(gl,np.ones((3,3),np.uint8)); gl[wall>0]=0
    gl=cv2.morphologyEx(gl,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    dr=np.array(rast(pg,DOOR,k=K,w=2)); dr=cv2.dilate(dr,np.ones((9,9),np.uint8))
    # door/opening gaps: bridge wall gaps up to 1.5 m along each axis
    g=ker(1.5)
    br=cv2.morphologyEx(wall,cv2.MORPH_CLOSE,np.ones((1,g),np.uint8))|cv2.morphologyEx(wall,cv2.MORPH_CLOSE,np.ones((g,1),np.uint8))
    gap=((br>0)&(wall==0)&(gl==0)).astype(np.uint8)*255
    gap=cv2.morphologyEx(gap,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(gap)
    hdr=np.zeros_like(gap)
    for i in range(1,n):
        if st[i,4]<30: continue
        comp=(l==i)
        pass
        cs,_=cv2.findContours(comp.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        (_, _),(a,b),_=cv2.minAreaRect(max(cs,key=cv2.contourArea))
        short,long_=sorted([a,b])
        if short<=ker(0.45) and ker(0.55)<=long_<=ker(1.7): hdr[comp]=255
    # windows: classify by long side
    wins=[]
    n,l,st,_=cv2.connectedComponentsWithStats(gl)
    for i in range(1,n):
        if st[i,4]<40: continue
        m=((l==i)*255).astype(np.uint8)
        for p in contours_to_polys(m,w,min_area_m2=0.02):
            r=p.minimum_rotated_rectangle; xs=list(r.exterior.coords)
            e=[np.hypot(xs[k+1][0]-xs[k][0],xs[k+1][1]-xs[k][1]) for k in range(2)]
            L=max(e)
            if L<0.4: continue
            wins.append({'poly':geo(p),'len':round(L,2),'type':'full' if L>=2.4 else 'std'})
    # slab footprint
    edge=np.array(rast(pg,EDGE,k=K,w=3))
    allm=wall|gl|hdr|edge|(gap if pg!=1 else 0*gap)
    cl=cv2.morphologyEx(allm,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ker(0.8),ker(0.8))))
    ff=cl.copy(); h,wd=ff.shape; msk=np.zeros((h+2,wd+2),np.uint8)
    cv2.floodFill(ff,msk,(0,0),128); foot=((ff!=128)*255).astype(np.uint8)
    foot=cv2.morphologyEx(foot,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ker(0.5),ker(0.5))))
    # interior regions (rooms) for void detection
    rooms=((foot>0)&(cl==0)).astype(np.uint8)*255
    out={'walls':[],'windows':wins,'headers':[],'footprint':[],'rooms':[]}
    out['walls']=geo(unary_union(contours_to_polys(wall,w)))
    out['headers']=geo(unary_union(contours_to_polys(hdr,w)))
    fp=unary_union(contours_to_polys(foot,w,eps=2,min_area_m2=2)); out['footprint']=geo(fp)
    for p in contours_to_polys(rooms,w,eps=2,min_area_m2=4): 
        c=p.centroid; out['rooms'].append({'area':round(p.area,1),'c':[round(c.x,2),round(c.y,2)],'poly':geo(p)})
    cv2.imwrite(f'dbg_{pg+1}.png',cv2.resize(np.dstack([wall,gl,hdr|((foot>0)*60).astype(np.uint8)]),None,fx=0.25,fy=0.25))
    return out
plan={'meta':{'project':'Alia 3868','units':'m','origin':'Block B lift centre','front':'-Y'},'floors':{}}
for pg,name in [(0,'typical'),(1,'ground'),(2,'mezzanine')]:
    plan['floors'][name]=floor(pg)
    f=plan['floors'][name]; print(name,'walls',len(f['walls']),'windows',len(f['windows']),'headers',len(f['headers']),'footprint',len(f['footprint']),'rooms',len(f['rooms']))
json.dump(plan,open('plan.json','w'))
