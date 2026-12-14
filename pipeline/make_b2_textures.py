"""Extra tileable textures for the ADIBUILD Simplex B/C look (procedural, no external assets).
Output: out/interior/tex/travertine.jpg (+ _n), boucle.jpg, cream_tile.jpg"""
import numpy as np, os
from PIL import Image
N = 1024
ROOT = os.environ.get('ALIA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out', 'interior', 'tex') + '/'
os.makedirs(OUT, exist_ok=True)


def noise(beta=2.0, ax=1.0, ay=1.0, seed=None):
    r = np.random.default_rng(seed)
    fx = np.fft.fftfreq(N)[None, :] * ax
    fy = np.fft.fftfreq(N)[:, None] * ay
    k = np.sqrt(fx * fx + fy * fy); k[0, 0] = 1
    s = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) / k ** (beta / 2)).real
    s -= s.min(); return s / s.max()


def save(name, a, q=90):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(OUT + name + '.jpg', quality=q)


def normal(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


# Vein-cut travertine: one texture tile = 1.2 m x 1.2 m = two 120 x 60 cm slabs, joints offset.
y, x = np.mgrid[0:N, 0:N] / N
bands = noise(2.6, ax=0.6, ay=22, seed=3) * 0.55 + noise(1.6, ax=1, ay=60, seed=4) * 0.25 + noise(3.5, seed=5) * 0.20
base = np.array((0.86, 0.79, 0.68)); light = np.array((0.93, 0.89, 0.80)); dark = np.array((0.72, 0.62, 0.50))
t = bands[..., None]
col = dark * (1 - t) + light * t
col = col * 0.55 + base * 0.45
pores = noise(0.6, ax=0.7, ay=6, seed=9)
pm = np.clip((pores - 0.86) / 0.06, 0, 1)[..., None]
col = col * (1 - 0.30 * pm)
row = np.floor(y * 2).astype(int)
off = np.where(row % 2 == 0, 0.0, 0.5)
gy = np.minimum((y * 2) % 1, 1 - (y * 2) % 1) * N / 2
gx = np.minimum(((x + off)) % 1, 1 - ((x + off) % 1)) * N
line = np.clip(np.minimum(gy, gx) / 1.6, 0, 1)
col = col * line[..., None] + np.array((0.80, 0.75, 0.66)) * (1 - line[..., None])
tone = np.where(row % 2 == 0, 1.0, 0.97)[..., None]
save('travertine', col * tone)
save('travertine_n', normal(bands * 0.15 + line * 0.6 - pm[..., 0] * 0.2, 1.8), 92)

# Boucle: looped wool, cream, used as a colour multiplier
loops = noise(0.4, seed=21) * 0.6 + noise(1.2, seed=22) * 0.4
save('boucle', np.dstack([0.80 + 0.20 * loops] * 3))
save('boucle_n', normal(loops, 4.0), 92)

# Cream wall/floor tile for wet areas, 60 x 60 cm, tile = 1.2 m
p = np.array((0.92, 0.89, 0.83))[None, None] * (0.95 + 0.08 * noise(2.2, seed=31)[..., None])
g = np.minimum(np.minimum((x * 2) % 1, 1 - (x * 2) % 1), np.minimum((y * 2) % 1, 1 - (y * 2) % 1)) * N / 2
ln = np.clip(g / 1.5, 0, 1)[..., None]
save('cream_tile', p * ln + np.array((0.80, 0.77, 0.71)) * (1 - ln))
print(sorted(os.listdir(OUT)))

# Facade for placeholder neighbours: one tile = 9.6 m x 9.6 m = 3 floors x 3 bays of windows
y, x = np.mgrid[0:N, 0:N] / N
fy = (y * 3) % 1; fx = (x * 3) % 1
win = (fx > 0.22) & (fx < 0.78) & (fy > 0.30) & (fy < 0.78)
col = np.ones((N, N, 3)) * 0.95 * (0.96 + 0.06 * noise(2.0, seed=41)[..., None])
glass = np.array((0.30, 0.34, 0.38)) * (0.8 + 0.4 * noise(1.0, seed=42)[..., None])
col = np.where(win[..., None], glass, col)
slab = (fy < 0.06)
col = np.where(slab[..., None], col * 0.88, col)
save('facade', col)
