from common import *
from PIL import Image, ImageDraw
def rast(page, layers, k=4, w=1, img=None, color=255):
    S=segs(page,layers)
    W,H=int(DOC[page].rect.width*k),int(DOC[page].rect.height*k)
    if img is None: img=Image.new('L',(W,H),0)
    d=ImageDraw.Draw(img)
    for x1,y1,x2,y2 in S: d.line((x1*k,y1*k,x2*k,y2*k),fill=color,width=w)
    return img
