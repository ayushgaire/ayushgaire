"""Round 7 banner: a racing kayak on a still lake below snow mountains, path traced with Mitsuba 3.
Day for GitHub's light theme, night for the dark theme."""
import numpy as np, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mitsuba as mi
mi.set_variant("llvm_ad_rgb")
from PIL import Image, ImageDraw
from lib3d import write_ply, grid_faces, fbm, lathe, rgb, srgb_to_lin
from scene import write_obj
OUT = "/tmp/r7"; os.makedirs(OUT, exist_ok=True)

def sky(name, top, horizon, stars=False, glow=None):
    W, H = 4096, 2048
    t = np.linspace(0, 1, H)[:, None]  # 0 = zenith, 0.5 = horizon
    k = np.clip(t / 0.5, 0, 1) ** 3.2
    top, hor = np.array(srgb_to_lin(rgb(top))), np.array(srgb_to_lin(rgb(horizon)))
    img = (top[None, None] * (1 - k[..., None]) + hor[None, None] * k[..., None]) * np.ones((H, W, 1))
    if glow is not None:  # warm glow near the horizon toward the sun or moon
        u = np.linspace(0, 1, W)[None, :]
        g = np.exp(-((u - glow[0]) ** 2) / 0.004 - ((t - 0.5) ** 2) / 0.006)
        img += g[..., None] * np.array(srgb_to_lin(rgb(glow[1])))[None, None] * glow[2]
    img[H // 2:] = img[H // 2 - 1]  # below horizon: same as horizon
    if stars:
        r = np.random.default_rng(4)
        for _ in range(1400):
            y, x = int(r.uniform(0, H * 0.45)), int(r.uniform(0, W))
            img[y, x] += r.uniform(1.0, 6.0)
    p = f"{OUT}/{name}.exr"
    mi.Bitmap(img.astype(np.float32)).write(p)
    return p

def ridge(name, z, depth, width, h, base_y, seed, snow, col_low, col_high, nx=420, nz=40, lean=None):
    xs = np.linspace(-width / 2, width / 2, nx); zs = np.linspace(z - depth / 2, z + depth / 2, nz)
    X, Z = np.meshgrid(xs, zs)
    n = fbm(X / width * 6 + 10, Z / depth * 2, oct=6, seed=seed, scale=1.0, ridged=True)
    edge = np.clip(1 - np.abs((Z - z) / (depth / 2)) ** 1.5, 0, 1)
    prof = 1.0 if lean is None else (lean[0] + (1 - lean[0]) * np.clip((X - lean[1]) / (lean[2] - lean[1]), 0, 1) ** 1.2)
    Y = base_y + h * n * edge * prof
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    hn = np.clip((Y - base_y) / h, 0, 1)
    low, high = np.array(rgb(col_low)), np.array(rgb(col_high))
    C = low[None] * (1 - hn.reshape(-1, 1)) + high[None] * hn.reshape(-1, 1)
    if snow is not None:
        s = np.clip((hn.reshape(-1) - snow) / 0.08, 0, 1)
        C = C * (1 - s[:, None]) + np.array([0.86, 0.88, 0.9])[None] * s[:, None]
    C = srgb_to_lin(C)
    return write_ply(V, grid_faces(nx, nz), C, name=name)

def kayak(name):
    L, Wd = 5.2, 0.52
    ts = np.linspace(-1, 1, 81); th = np.linspace(0, math.pi, 25)
    V = []
    for t in ts:
        half = Wd / 2 * (1 - t * t) ** 0.6 + 0.004
        depth = 0.22 * (1 - t * t) ** 0.5 + 0.01
        for a in th:  # hull: from one gunwale under to the other
            V.append([t * L / 2, 0.10 - depth * math.sin(a), half * math.cos(a)])
    nT, nA = len(ts), len(th)
    F = []
    for i in range(nT - 1):
        for j in range(nA - 1):
            a = i * nA + j; b = a + 1; c = a + nA; d = c + 1
            F += [(a, c, b), (b, c, d)]
    # deck: slightly domed
    base = len(V)
    for t in ts:
        half = Wd / 2 * (1 - t * t) ** 0.6 + 0.004
        for s in np.linspace(-1, 1, 9):
            V.append([t * L / 2, 0.10 + 0.05 * (1 - s * s) * (1 - t * t) ** 0.5, half * s])
    for i in range(nT - 1):
        for j in range(8):
            a = base + i * 9 + j; b = a + 1; c = a + 9; d = c + 1
            F += [(a, b, c), (b, d, c)]
    return write_obj(name, np.array(V), [[0, 0]] * len(V), F)

def build(mode, spp, w, h):
    day = mode == "day"
    env = sky("sky_" + mode, "#6f9cc2", "#c9d9e6", glow=(0.62, "#f3d6ab", 1.1)) if day else \
          sky("sky_" + mode, "#070d1a", "#24304a", stars=True, glow=(0.62, "#3a4a6a", 0.6))
    S = {"type": "scene", "integrator": {"type": "path", "max_depth": 8}}
    S["cam"] = {"type": "perspective", "fov": 58, "fov_axis": "x",
                "to_world": mi.ScalarTransform4f().look_at(origin=[0, 2.4, 9.0], target=[0, 8.2, -120], up=[0, 1, 0]),
                "film": {"type": "hdrfilm", "width": w, "height": h, "rfilter": {"type": "gaussian"}},
                "sampler": {"type": "independent", "sample_count": spp}}
    S["env"] = {"type": "envmap", "filename": env, "scale": 1.0 if day else 0.6,
                "to_world": mi.ScalarTransform4f().rotate([0, 1, 0], 90)}
    if day:
        S["sun"] = {"type": "directional", "direction": [-0.55, -0.32, 0.77], "irradiance": {"type": "rgb", "value": [3.4, 3.0, 2.4]}}
    else:
        S["moonlight"] = {"type": "directional", "direction": [-0.4, -0.35, 0.85], "irradiance": {"type": "rgb", "value": [0.3, 0.34, 0.44]}}
        S["moon"] = {"type": "sphere", "center": [250, 150, -800], "radius": 14.0,
                     "emitter": {"type": "area", "radiance": {"type": "rgb", "value": [9, 9, 8.4]}}}
    S["water"] = {"type": "rectangle", "to_world": mi.ScalarTransform4f().rotate([1, 0, 0], -90).scale([600, 600, 1]),
                  "bsdf": {"type": "principled", "base_color": {"type": "rgb", "value": [0.012, 0.03, 0.035] if day else [0.004, 0.008, 0.012]},
                           "roughness": 0.025, "specular": 0.9}}
    vc = lambda: {"type": "diffuse", "reflectance": {"type": "mesh_attribute", "name": "vertex_color"}}
    S["far"] = {"type": "ply", "filename": ridge("far", -700, 160, 2600, 260, -8, 3, 0.4, "#7d8796", "#a3abb6", lean=(0.1, -500, 500)), "bsdf": vc()}
    S["mid"] = {"type": "ply", "filename": ridge("mid", -430, 90, 1800, 70, -4, 9, 0.75, "#56645f", "#6f7a72", lean=(0.08, -350, 300)), "bsdf": vc()}
    S["near"] = {"type": "ply", "filename": ridge("near", -250, 50, 1200, 14, -3, 21, None, "#2e3c32", "#3f4d3c"), "bsdf": vc()}
    # a few pines on the near shore
    r = np.random.default_rng(5); parts = []
    for i in range(140):
        x = r.uniform(-160, 200); z = r.uniform(-228, -214); s = r.uniform(4.0, 8.0)
        v, f = lathe([(0.001, 0), (s * 0.28, s * 0.18), (s * 0.18, s * 0.45), (s * 0.12, s * 0.62), (0.001, s)], x, -0.5, z, 10)
        parts.append((v, f))
    from lib3d import merge
    V, F = merge(parts)
    S["pines"] = {"type": "obj", "filename": write_obj("pines", V, [[0, 0]] * len(V), [tuple(x) for x in F]),
                  "bsdf": {"type": "diffuse", "reflectance": {"type": "rgb", "value": srgb_to_lin(rgb("#22302a")).tolist()}}}
    # the kayak, angled across the frame, plus a paddle resting on it
    def place(V, ang, t):
        c, s = math.cos(ang), math.sin(ang)
        return np.asarray(V) @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]).T + np.array(t)
    kp = kayak("kayak_raw")
    raw = [l.split()[1:] for l in open(kp) if l.startswith("v ")]
    Vk = place(np.array(raw, float), math.radians(-24), [3.2, 0, -15.0])
    Fk = [tuple(int(p.split("/")[0]) - 1 for p in l.split()[1:]) for l in open(kp) if l.startswith("f ")]
    S["kayak"] = {"type": "obj", "filename": write_obj("kayak", Vk, [[0, 0]] * len(Vk), Fk),
                  "bsdf": {"type": "twosided", "b": {"type": "principled", "base_color": {"type": "rgb", "value": srgb_to_lin(rgb("#a8432f")).tolist()}, "roughness": 0.22, "specular": 0.6}}}
    cv, cf = lathe([(0.001, 0), (0.2, 0), (0.2, 0.02), (0.001, 0.02)], 0, 0, 0, 40)
    cv = cv * np.array([1.9, 1, 1]) + np.array([0, 0.145, 0])
    S["cockpit"] = {"type": "obj", "filename": write_obj("cockpit", place(cv, math.radians(-24), [3.2, 0, -15.0]), [[0, 0]] * len(cv), [tuple(x) for x in cf]),
                    "bsdf": {"type": "diffuse", "reflectance": {"type": "rgb", "value": [0.02, 0.02, 0.02]}}}
    pv, pf = lathe([(0.016, -1.05), (0.016, 1.05)], 0, 0, 0, 16)
    pv = pv[:, [0, 2, 1]] + np.array([0.15, 0.19, 0])  # lies across the cockpit
    PV = place(pv, math.radians(-24), [3.2, 0, -15.0])
    blades = []
    for sgn in (-1, 1):
        bv = np.array([[x, y, z] for x in (0.04, 0.26) for y in (0.17, 0.2) for z in (sgn * 0.88, sgn * 1.32)], float)
        blades.append((bv, [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]))
    BV, BF = merge(blades)
    S["blades"] = {"type": "obj", "filename": write_obj("blades", place(BV, math.radians(-24), [3.2, 0, -15.0]), [[0, 0]] * len(BV), [tuple(x) for x in BF]),
                   "bsdf": {"type": "twosided", "b": {"type": "principled", "base_color": {"type": "rgb", "value": [0.03, 0.03, 0.035]}, "roughness": 0.3}}}
    S["shaft"] = {"type": "obj", "filename": write_obj("shaft", PV, [[0, 0]] * len(PV), [tuple(x) for x in pf]),
                  "bsdf": {"type": "principled", "base_color": {"type": "rgb", "value": [0.03, 0.03, 0.035]}, "roughness": 0.3}}
    return mi.load_dict(S)

def label(img_path, out, mode, w, h, phone=False):
    from PIL import ImageFont
    F = os.path.expanduser("~/.fonts/")
    im = Image.open(img_path).convert("RGB")
    d = ImageDraw.Draw(im)
    ink = (28, 34, 44) if mode == "day" else (236, 238, 242)
    sub = (44, 52, 64) if mode == "day" else (204, 210, 220)
    s = w / 1280 * (1.45 if phone else 1.0)
    x, y = int(64 * w / 1280 * (1.4 if phone else 1)), int((44 if not phone else 40) * h / 400)
    d.text((x, y), "Ayush Gaire", font=ImageFont.truetype(F + "ibm-plex-serif-latin-600-normal.ttf", int(62 * s)), fill=ink)
    d.text((x + 3, y + int(80 * s)), "I build full-stack web apps.", font=ImageFont.truetype(F + "ibm-plex-sans-latin-500-normal.ttf", int(26 * s)), fill=ink)
    d.text((x + 3, y + int(120 * s)), "Nepal · Japan · Minnesota", font=ImageFont.truetype(F + "ibm-plex-mono-400.ttf", int(19 * s)), fill=sub)
    im.save(out)

if __name__ == "__main__":
    mode, spp, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    h = int(sys.argv[4]) if len(sys.argv) > 4 else w * 400 // 1280
    img = mi.render(build(mode, spp, w, h))
    mi.util.write_bitmap(f"{OUT}/banner_{mode}_{w}.exr", img)
