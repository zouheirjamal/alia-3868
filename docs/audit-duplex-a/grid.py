import json, sys
from PIL import Image, ImageDraw
AL=json.load(open('align.json'))
def crop(level,x0,y0,x1,y1,name,zoom=2.2):
    A=AL[level]; im=Image.open(A['img']).convert('RGB'); s=A['s']
    b=(int(A['ox']+s*x0),int(A['oy']-s*y1),int(A['ox']+s*x1),int(A['oy']-s*y0)); c=im.crop(b); c=c.resize((int(c.width*zoom),int(c.height*zoom)),Image.LANCZOS)
    d=ImageDraw.Draw(c); k=s*zoom
    import math
    gx=math.ceil(x0*2)/2
    while gx<x1:
        X=(gx-x0)*k; major=abs(gx-round(gx))<1e-6; d.line([(X,0),(X,c.height)],fill=(255,0,0) if major else (255,150,150),width=1)
        if major: d.text((X+2,2),str(int(round(gx))),fill=(200,0,0)); d.text((X+2,c.height-12),str(int(round(gx))),fill=(200,0,0))
        gx+=0.5
    gy=math.ceil(y0*2)/2
    while gy<y1:
        Y=(y1-gy)*k; major=abs(gy-round(gy))<1e-6; d.line([(0,Y),(c.width,Y)],fill=(0,0,255) if major else (150,150,255),width=1)
        if major: d.text((2,Y+1),str(int(round(gy))),fill=(0,0,200)); d.text((c.width-22,Y+1),str(int(round(gy))),fill=(0,0,200))
        gy+=0.5
    c.save(name); print(name,c.size)
crop('ground',-22.9,3.0,-12.3,8.4,'g_back.png',1.9)
crop('ground',-22.9,-3.2,-15.9,3.6,'g_mid.png',2.4)
crop('ground',-22.9,-7.9,-13.2,-2.4,'g_salon.png',2.0)
crop('ground',-22.9,8.2,-14.6,13.6,'g_yard.png',2.0)
crop('ground',-22.9,-15.6,-13.0,-7.3,'g_garden.png',1.6)
crop('first',-22.9,7.0,-14.2,13.9,'f_north.png',1.6)
crop('first',-22.9,0.3,-12.0,7.6,'f_mid.png',1.5)
