import cv2,numpy as np,sys
pano=cv2.imread(sys.argv[1]); PH,PW=pano.shape[:2]
f,cx,cy,l,r=np.load('/home/claude/pano/lens.npy')
W,H=1288,915; fv=f*W/2576
xg,yg=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
X=(xg-W/2)/fv; Y=(yg-H/2)/fv
lon=-np.arctan(X)                                  # pano centre = render 03 direction; image right = clockwise = negative longitude
lat=-np.arctan(Y/np.sqrt(1+X**2))
u=(0.5-lon/(2*np.pi))*PW; v=(0.5-lat/np.pi)*PH
view=cv2.remap(pano,u.astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC)
r03=cv2.resize(cv2.imread('/home/claude/pano/r03.jpg'),(W,H))
def lab(im,t):
    cv2.putText(im,t,(18,46),cv2.FONT_HERSHEY_SIMPLEX,1.1,(0,0,0),6); cv2.putText(im,t,(18,46),cv2.FONT_HERSHEY_SIMPLEX,1.1,(255,255,255),2); return im
cv2.imwrite('model_view_r03cam.jpg',view,[cv2.IMWRITE_JPEG_QUALITY,90])
cv2.imwrite('Salon_model_vs_render03.jpg',np.vstack([lab(r03.copy(),'ADIBUILD render 03'),lab(view.copy(),'Our 3D model, same camera, cut from the 360 (furniture as on the plan)')]),[cv2.IMWRITE_JPEG_QUALITY,88])
