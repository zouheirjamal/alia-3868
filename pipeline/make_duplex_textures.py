"""Extra tileable textures for the Duplex A look (ADIBUILD deck): procedural, no external assets.
Output: out/interior/tex/marble_grey.jpg (striated silver marble floor), marble_stair.jpg (dark grey veined marble),
        oak_panel.jpg (vertical-grain oak wall panels), art_red.jpg (burgundy / off-white abstract canvas)"""
import numpy as np, os
from PIL import Image
N = 1024
ROOT = os.environ.get('ALIA_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out', 'interior', 'tex') + '/'; os.makedirs(OUT, exist_ok=True)

def noise(beta=2.0, ax=1.0, ay=1.0, seed=None):
    r = np.random.default_rng(seed); fx = np.fft.fftfreq(N)[None, :] * ax; fy = np.fft.fftfreq(N)[:, None] * ay
    k = np.sqrt(fx * fx + fy * fy); k[0, 0] = 1
    s = np.fft.ifft2(np.fft.fft2(r.standard_normal((N, N))) / k ** (beta / 2)).real
    s -= s.min(); return s / s.max()
def save(name, a, q=88): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(OUT + name + '.jpg', quality=q)
def mix(a, b, t): return np.array(a)[None, None] * (1 - t[..., None]) + np.array(b)[None, None] * t[..., None]

# striated silver marble: long soft bands running along u, 1.2 x 0.6 m slabs (tile = 2.4 m)
band = noise(2.6, ax=1, ay=22, seed=3) * 0.65 + noise(1.6, ax=1, ay=60, seed=4) * 0.35
c = mix((0.62, 0.62, 0.63), (0.90, 0.89, 0.88), np.clip((band - 0.25) * 1.9, 0, 1))
y, x = np.mgrid[0:N, 0:N] / N
row = np.floor(y * 4); xo = (x + 0.5 * (row % 2)) % 1
g = np.minimum(np.minimum((y * 4) % 1, 1 - (y * 4) % 1) * N / 4, np.minimum((xo * 2) % 1, 1 - (xo * 2) % 1) * N / 2)
save('marble_grey', c * (0.80 + 0.20 * np.clip(g / 1.5, 0, 1))[..., None])
# dark grey marble with pale veins (stair treads)
w = noise(5.0, seed=21); w2 = noise(4.2, seed=24); fine = noise(3.0, seed=26)
t = np.clip(np.abs(np.sin(np.pi * (w * 6 + w2 * 3 + fine * 0.2))) / 0.06, 0, 1) ** 0.7
save('marble_stair', mix((0.72, 0.71, 0.70), (0.25, 0.25, 0.27), t) + (noise(4.0, seed=30)[..., None] - 0.5) * 0.08)
# oak wall panels: vertical grain, a shadow gap every 60 cm (tile = 2.4 m, 4 panels)
grain = noise(2.2, ax=16, ay=1, seed=41) * 0.6 + noise(1.3, ax=48, ay=1, seed=42) * 0.4
tone = np.random.default_rng(5).random(4)[np.floor(x * 4).astype(int)]
c = mix((0.60, 0.44, 0.28), (0.80, 0.64, 0.45), np.clip(0.2 + 0.6 * grain + 0.2 * tone, 0, 1))
gap = np.minimum((x * 4) % 1, 1 - (x * 4) % 1) * N / 4
save('oak_panel', c * (0.55 + 0.45 * np.clip(gap / 2.0, 0, 1))[..., None])
# abstract canvas: burgundy shapes on off-white (not tileable on purpose; one tile = the canvas)
a = noise(4.6, seed=61); b = noise(3.6, seed=64)
m = ((np.abs(np.sin(np.pi * (a * 4.5 + b * 1.5))) > 0.55) & (b > 0.35)).astype(np.float32)
from scipy import ndimage as ndi
m = np.clip(ndi.gaussian_filter(m, 1.2) * 1.4 - 0.2, 0, 1)
save('art_red', mix((0.90, 0.87, 0.82), (0.45, 0.11, 0.12), m) + (noise(1.0, seed=70)[..., None] - 0.5) * 0.05)
print('written to', OUT)
