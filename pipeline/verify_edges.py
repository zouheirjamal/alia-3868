"""Did the AI keep the architecture?  Compare an AI-restyled image with the guide render it was made from.

The guide's STRUCTURAL edges (wall corners, window and door reveals, ceiling steps, big furniture outlines) come from
its depth and normal passes (b2_build.py persp:...), so texture and lighting do not count. Each structural edge pixel
should have an image edge in the AI output within a few pixels. Output: a score and an overlay to look at.

usage: python verify_edges.py <guide_name> <ai_image> [out_overlay.jpg]
       e.g. python verify_edges.py out/b2/guide_living_a ai/living_a_v1.png
       (expects <guide_name>_depth.png and <guide_name>_normal.png)
Score: recall = share of structural edges found in the AI image within TOL pixels (at 1536 px width).
       Rule of thumb, to be calibrated on the first test: >= 0.85 pass, 0.70-0.85 look at the overlay, < 0.70 reject.
       The guide's own beauty render scores about 0.95+ against itself; a different room scores about 0.3-0.4.
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

TOL = 6          # pixels at 1536 px width
W = 1536


def load(path, mode):
    im = Image.open(path)
    if mode == 'I':
        a = np.asarray(im).astype(np.float32)
        if a.ndim == 3: a = a[..., 0]
        return a / (65535.0 if a.max() > 255 else 255.0)
    return np.asarray(im.convert('RGB')).astype(np.float32) / 255.0


def structural_edges(depth, normal):
    d = np.where(depth <= 0, 1.0, depth)                                     # sky = far
    gx, gy = ndi.sobel(d, 1), ndi.sobel(d, 0)
    e_d = np.hypot(gx, gy) / np.maximum(d, 0.01) > 0.35                      # relative depth jump
    n = normal * 2 - 1
    e_n = sum(np.hypot(ndi.sobel(n[..., c], 1), ndi.sobel(n[..., c], 0)) for c in range(3)) > 1.6   # crease
    return ndi.binary_dilation(e_d | e_n, iterations=1)


def image_edges(rgb):
    g = ndi.gaussian_filter(rgb @ np.array([0.299, 0.587, 0.114], np.float32), 1.2)
    m = np.hypot(ndi.sobel(g, 1), ndi.sobel(g, 0))
    return m > max(0.06, np.percentile(m, 82))


def main():
    name, ai_path = sys.argv[1], sys.argv[2]
    out = sys.argv[3] if len(sys.argv) > 3 else ai_path.rsplit('.', 1)[0] + '_overlay.jpg'
    depth, normal = load(name + '_depth.png', 'I'), load(name + '_normal.png', 'RGB')
    h, w = depth.shape
    ai_im = Image.open(ai_path).convert('RGB')
    if abs(ai_im.width / ai_im.height - w / h) > 0.02:
        print(f'WARNING: aspect ratio differs (guide {w}x{h}, AI {ai_im.width}x{ai_im.height}); the AI image was cropped or padded')
    ai = np.asarray(ai_im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255.0
    se, ie = structural_edges(depth, normal), image_edges(ai)
    tol = max(2, round(TOL * w / W))
    dist = ndi.distance_transform_edt(~ie)                                   # distance to the nearest AI edge
    hit = dist[se] <= tol
    recall = float(hit.mean()) if hit.size else 0.0
    # where structure is missing: 8x8 grid of recall, to point at the part of the frame that drifted
    gridtxt = []
    for r in range(4):
        row = []
        for c in range(6):
            sl = (slice(r * h // 4, (r + 1) * h // 4), slice(c * w // 6, (c + 1) * w // 6))
            s = se[sl]; row.append('  - ' if s.sum() < 50 else '%.2f' % (dist[sl][s] <= tol).mean())
        gridtxt.append(' '.join(row))
    ov = ai.copy()
    ok = se & (dist <= tol); bad = se & (dist > tol)
    ov[ok] = ov[ok] * 0.3 + np.array([0.1, 0.9, 0.2]) * 0.7                  # green: structure kept
    ov[ndi.binary_dilation(bad, iterations=1)] = (1.0, 0.1, 0.1)             # red: structure the AI lost or moved
    Image.fromarray((ov * 255).astype(np.uint8)).save(out, quality=90)
    verdict = 'PASS' if recall >= 0.85 else 'CHECK OVERLAY' if recall >= 0.70 else 'REJECT'
    print(f'structural-edge recall {recall:.3f} (tolerance {tol}px)  ->  {verdict}')
    print('recall by frame region (4 rows x 6 columns):'); print('\n'.join(gridtxt))
    print('overlay:', out)


if __name__ == '__main__':
    main()
