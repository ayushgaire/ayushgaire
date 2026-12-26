import sys, numpy as np, mitsuba as mi
mi.set_variant("scalar_rgb")
from PIL import Image
def aces(x):
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)
src, dst = sys.argv[1], sys.argv[2]
exp = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
x = np.array(mi.Bitmap(src)).astype(float)[..., :3] * exp
y = aces(x)
y = np.where(y <= 0.0031308, 12.92 * y, 1.055 * np.power(y, 1 / 2.4) - 0.055)
h, w = y.shape[:2]
yy, xx = np.mgrid[0:h, 0:w]
v = 1 - 0.18 * (((xx / w - 0.5) * 1.2) ** 2 + ((yy / h - 0.5) * 1.6) ** 2)
y = np.clip(y * v[..., None], 0, 1)
Image.fromarray((y * 255 + 0.5).astype(np.uint8)).save(dst)
