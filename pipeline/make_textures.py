"""Procedural, tileable PBR texture set for the interior styles (no external assets). Output: out/interior/tex/*.jpg"""
import numpy as np, os
from PIL import Image
N=1024; OUT='/home/user/alia/out/interior/tex/'; os.makedirs(OUT,exist_ok=True)
rng=np.random.default_rng(7)
def noise(beta=2.0,ax=1.0,ay=1.0,seed=None):
    """Periodic fractal noise in 0..1 (FFT-filtered); ax/ay stretch it into grain."""
    r=np.random.default_rng(seed); fx=np.fft.fftfreq(N)[None,:]*ax; fy=np.fft.fftfreq(N)[:,None]*ay
    k=np.sqrt(fx*fx+fy*fy); k[0,0]=1
    s=np.fft.ifft2(np.fft.fft2(r.standard_normal((N,N)))/k**(beta/2)).real
    s-=s.min(); return s/s.max()
def save(name,a,q=88):
    Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(OUT+name+'.jpg',quality=q)
def normal(h,strength):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*strength; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*strength
    n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True); return n*0.5+0.5
def planks(base,dark,rows=8,seed=1):
    """Wood planks running along u. Tile = 2 m: 8 planks of 25 cm."""
    y,x=np.mgrid[0:N,0:N]/N; row=np.floor(y*rows).astype(int); r=np.random.default_rng(seed)
    off=r.random(rows)[row]; tone=r.random((rows,4))
    seg=np.floor(((x+off)%1)*2).astype(int); t=tone[row,seg]
    grain=noise(2.2,ax=1,ay=14,seed=seed)*0.6+noise(1.2,ax=1,ay=40,seed=seed+1)*0.4
    v=0.25+0.5*grain+0.25*t
    col=np.array(dark)[None,None]*(1-v[...,None])+np.array(base)[None,None]*v[...,None]
    gap=np.minimum((y*rows)%1,1-(y*rows)%1)*N/rows; butt=np.minimum(((x+off)%0.5),0.5-((x+off)%0.5))*N
    line=np.clip(np.minimum(gap,butt)/1.5,0,1)
    return col*(0.55+0.45*line[...,None]), grain*0.25+line
def veined(base,vein,seed,amt=1.0):
    w=noise(5.0,seed=seed); w2=noise(4.2,seed=seed+3); fine=noise(3.2,seed=seed+5)
    t=np.abs(np.sin(np.pi*(w*5+w2*2+fine*0.15))); t2=np.abs(np.sin(np.pi*(w2*9+w*3+fine*0.3)))
    m=np.clip(t/0.07,0,1)**0.8; m2=0.75+0.25*np.clip(t2/0.05,0,1)
    m=1-(1-m*m2)*amt; cloud=(noise(4.5,seed=seed+9)[...,None]-0.5)*0.10
    return np.array(vein)[None,None]*(1-m[...,None])+(np.array(base)[None,None]+cloud)*m[...,None]
def tiles(img,n=2,grout=(0.55,0.54,0.52)):
    y,x=np.mgrid[0:N,0:N]/N; g=np.minimum(np.minimum((x*n)%1,1-(x*n)%1),np.minimum((y*n)%1,1-(y*n)%1))*N/n
    line=np.clip(g/2.0,0,1); return img*line[...,None]+np.array(grout)[None,None]*(1-line[...,None]), line
c,h=planks((0.80,0.66,0.48),(0.60,0.45,0.30),seed=1); save('wood_oak',c); save('wood_oak_n',normal(h,2.2),92)
c,h=planks((0.42,0.27,0.16),(0.22,0.13,0.08),rows=8,seed=5); save('wood_walnut',c)
g=noise(2.0,ax=1,ay=18,seed=11)[...,None]; save('wood_veneer',np.array((0.34,0.21,0.12))*(0.75+0.5*g))
m=veined((0.93,0.92,0.90),(0.55,0.54,0.56),seed=21); c,h=tiles(m,n=2,grout=(0.80,0.79,0.77)); save('marble_floor',c); save('tile_n',normal(h,1.6),92)
save('marble_slab',veined((0.92,0.91,0.89),(0.50,0.48,0.47),seed=33))
save('marble_dark',veined((0.10,0.10,0.11),(0.62,0.52,0.36),seed=41))
p=np.array((0.70,0.69,0.67))[None,None]*(0.9+0.2*noise(2.4,seed=51)[...,None]); c,h=tiles(p,n=2,grout=(0.42,0.42,0.42)); save('porcelain',c)
y,x=np.mgrid[0:N,0:N]; weave=0.5+0.25*np.sin(x*2*np.pi/8)*np.sin(y*2*np.pi/8)+0.25*(noise(1.0,seed=61)-0.5)
save('fabric',np.dstack([0.78+0.22*weave]*3)); save('fabric_n',normal(weave,3.0),92)
save('plaster',np.dstack([0.93+0.07*noise(1.6,seed=71)]*3))
r=noise(4.5,seed=81); band=0.5+0.5*np.sin((y/N*3+r*1.2)*2*np.pi); save('rug',np.dstack([0.80+0.12*band+0.08*(noise(1.0,seed=82)-0.5)]*3))
a=noise(5.0,seed=91); b=noise(4.5,seed=92); pal=np.array([(0.90,0.86,0.78),(0.72,0.45,0.32),(0.20,0.21,0.24),(0.80,0.70,0.52)])
idx=np.clip(((a*1.6+b*0.9)%1)*4,0,3.999); i0=idx.astype(int); fr=np.clip((idx-i0-0.5)*6+0.5,0,1)[...,None]
art=pal[i0]*(1-fr)+pal[(i0+1)%4]*fr; save('art',art*(0.94+0.06*noise(1.5,seed=93)[...,None]))
print({f:os.path.getsize(OUT+f)//1024 for f in sorted(os.listdir(OUT))})
