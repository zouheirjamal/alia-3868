import cv2,numpy as np,sys
def analyse(frames,step=3):
    """per frame pair: median and 90th-pct error of the best single homography (camera turn/zoom or panned photo fits it;
    a camera that moves through 3D space with near and far objects does not)"""
    out=[]
    for i in range(0,len(frames)-step,step):
        a=cv2.cvtColor(frames[i],cv2.COLOR_BGR2GRAY); b=cv2.cvtColor(frames[i+step],cv2.COLOR_BGR2GRAY)
        p=cv2.goodFeaturesToTrack(a,600,0.01,8)
        if p is None or len(p)<40: out.append((i,np.nan,np.nan,0,0)); continue
        q,st,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(21,21),maxLevel=3)
        p2,st2,_=cv2.calcOpticalFlowPyrLK(b,a,q,None,winSize=(21,21),maxLevel=3)     # forward-backward check
        ok=(st.ravel()==1)&(st2.ravel()==1)&(np.linalg.norm(p2-p,axis=2).ravel()<0.5)
        P,Q=p[ok].reshape(-1,2),q[ok].reshape(-1,2)
        if len(P)<40: out.append((i,np.nan,np.nan,0,0)); continue
        mov=np.median(np.linalg.norm(Q-P,axis=1))
        H,_=cv2.findHomography(P,Q,cv2.LMEDS)
        e=np.linalg.norm(cv2.perspectiveTransform(P[None],H)[0]-Q,axis=1)
        out.append((i,np.median(e),np.percentile(e,90),mov,len(P)))
    return np.array(out)
