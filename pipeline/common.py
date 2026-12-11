import pymupdf as fitz, numpy as np
SRC="/home/claude/plan_in/x/AI/Alia 3868 Architecture.pdf"
DOC=fitz.open(SRC)
def segs(page, layers):
    out=[]
    M=DOC[page].rotation_matrix
    for x in DOC[page].get_drawings():
        if x.get('layer') not in layers: continue
        for it in x['items']:
            if it[0]=='l': out.append((it[1].x,it[1].y,it[2].x,it[2].y))
            elif it[0]=='qu':
                q=it[1]; pts=[q.ul,q.ur,q.lr,q.ll,q.ul]
                for a,b in zip(pts,pts[1:]): out.append((a.x,a.y,b.x,b.y))
            elif it[0]=='c':
                pts=[it[1],it[2],it[3],it[4]]
                # sample bezier
                P=np.array([[p.x,p.y] for p in pts]); prev=P[0]
                for t in np.linspace(0,1,9)[1:]:
                    q=(1-t)**3*P[0]+3*(1-t)**2*t*P[1]+3*(1-t)*t**2*P[2]+t**3*P[3]
                    out.append((prev[0],prev[1],q[0],q[1])); prev=q
            elif it[0]=='re':
                r=it[1]; pts=[(r.x0,r.y0),(r.x1,r.y0),(r.x1,r.y1),(r.x0,r.y1),(r.x0,r.y0)]
                for a,b in zip(pts,pts[1:]): out.append((*a,*b))
    A=np.array(out,dtype=float).reshape(-1,4)
    def tr(x,y):
        return x*M.a+y*M.c+M.e, x*M.b+y*M.d+M.f
    x1,y1=tr(A[:,0],A[:,1]); x2,y2=tr(A[:,2],A[:,3])
    return np.stack([x1,y1,x2,y2],1)
