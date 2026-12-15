import cv2,numpy as np
DT03=np.load('/home/claude/calib/r03_dt.npy'); M03=cv2.imread('/home/claude/calib/r03_lines.png',0)>0
def model_edges(path):
    n=cv2.imread(path); e=cv2.Canny(n,25,70)>0
    g=cv2.cvtColor(n,cv2.COLOR_BGR2GRAY).astype(np.float32)
    # drop near-vertical edges (curtain/mullion verticals are ambiguous); keep lines that carry position information
    gx=cv2.Sobel(n.astype(np.float32).sum(2),cv2.CV_32F,1,0); gy=cv2.Sobel(n.astype(np.float32).sum(2),cv2.CV_32F,0,1)
    ang=np.abs(np.degrees(np.arctan2(gy,gx+1e-6)))
    vert=(ang<6)|(ang>174)
    return e&~vert
def score(path,T=15):
    e=model_edges(path)
    if e.sum()<150: return 99,e
    s1=np.minimum(DT03[e],T).mean()
    dtm=cv2.distanceTransform((~e).astype(np.uint8)*255,cv2.DIST_L2,3)
    s2=np.minimum(dtm[M03],T).mean()
    return s1+s2,e
