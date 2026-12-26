"""Round 6 still life: the three real-world objects behind the three projects, path traced with Mitsuba 3."""
import numpy as np, os, sys, math
import mitsuba as mi
mi.set_variant("llvm_ad_rgb")
TEX = "/tmp/r6/tex"; MESH = "/tmp/r6/mesh"; os.makedirs(MESH, exist_ok=True)

def write_obj(name, V, UV, F):
    p = f"{MESH}/{name}.obj"
    with open(p, "w") as f:
        for v in V: f.write(f"v {v[0]:.5f} {v[1]:.5f} {v[2]:.5f}\n")
        for t in UV: f.write(f"vt {t[0]:.5f} {t[1]:.5f}\n")
        for a, b, c in F: f.write(f"f {a+1}/{a+1} {b+1}/{b+1} {c+1}/{c+1}\n")
    return p

def roty(V, ang, t):
    c, s = math.cos(ang), math.sin(ang)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.asarray(V) @ R.T + np.asarray(t)

def sheet(nx, nz, w, d, hfun):
    """Grid in local x (width) and z (depth, -d/2 far .. +d/2 near). uv: u along x, v=1 at far edge."""
    xs = np.linspace(-w / 2, w / 2, nx); zs = np.linspace(-d / 2, d / 2, nz)
    V, UV = [], []
    for j, z in enumerate(zs):
        for i, x in enumerate(xs):
            V.append([x, hfun(x, z), z]); UV.append([i / (nx - 1), 1 - j / (nz - 1)])
    F = []
    for j in range(nz - 1):
        for i in range(nx - 1):
            a = j * nx + i; b = a + 1; c = a + nx; e = c + 1
            F += [(a, c, b), (b, c, e)]
    return np.array(V), np.array(UV), F

def paper_bsdf(tex):
    return {"type": "twosided", "b": {"type": "principled",
            "base_color": {"type": "bitmap", "filename": f"{TEX}/{tex}", "filter_type": "bilinear"},
            "roughness": 0.78, "specular": 0.25}}

def build(spp=64, w=960, h=440, origin=(0, 84, 50), target=(0, 0, -3), fov=62):
    S = {"type": "scene", "integrator": {"type": "path", "max_depth": 6}}
    # camera
    S["cam"] = {"type": "perspective", "fov": fov, "fov_axis": "x",
                "to_world": mi.ScalarTransform4f().look_at(origin=list(origin), target=list(target), up=[0, 1, 0]),
                "film": {"type": "hdrfilm", "width": w, "height": h, "rfilter": {"type": "gaussian"}},
                "sampler": {"type": "independent", "sample_count": spp}}
    # light: a large soft window at upper left, a little fill from the room
    S["window"] = {"type": "rectangle", "to_world": mi.ScalarTransform4f().look_at(origin=[-90, 120, -40], target=[0, 0, 0], up=[0, 1, 0]).scale([55, 40, 1]),
                   "emitter": {"type": "area", "radiance": {"type": "rgb", "value": [11.0, 10.4, 9.4]}}}
    S["fill"] = {"type": "constant", "radiance": {"type": "rgb", "value": [0.42, 0.43, 0.46]}}
    # desk
    V, UV, F = sheet(2, 2, 260, 180, lambda x, z: 0.0)
    UV = UV * 2.2
    S["desk"] = {"type": "obj", "filename": write_obj("desk", V, UV, F),
                 "bsdf": {"type": "principled", "base_color": {"type": "bitmap", "filename": f"{TEX}/slate.png", "filter_type": "bilinear"},
                          "roughness": 0.55, "specular": 0.35}}
    # folded trek map: four panels, accordion folds
    W, D = 40.0, 28.0
    hts = [0.0, 1.7, 0.15, 1.5, 0.0]
    for i in range(4):
        x0 = -W / 2 + i * W / 4; x1 = x0 + W / 4
        V = [[x0, hts[i], -D / 2], [x1, hts[i + 1], -D / 2], [x1, hts[i + 1], D / 2], [x0, hts[i], D / 2]]
        UV = [[0, 1], [1, 1], [1, 0], [0, 0]]
        V = roty(V, math.radians(7), [-31, 0.05, 3])
        S[f"map{i}"] = {"type": "obj", "filename": write_obj(f"map{i}", V, UV, [(0, 3, 1), (1, 3, 2)]), "bsdf": paper_bsdf(f"map_{i}.png")}
    # kitchen poster on a small oak stand, leaning back
    pw, ph = 17.0, 17.0 * 1556 / 1100
    lean = math.radians(14)
    base_y = 2.4
    V = [[-pw / 2, base_y + ph * math.cos(lean), -1.0 - ph * math.sin(lean)], [pw / 2, base_y + ph * math.cos(lean), -1.0 - ph * math.sin(lean)],
         [pw / 2, base_y, -1.0], [-pw / 2, base_y, -1.0]]
    V = roty(V, math.radians(-4), [0.5, 0, -6])
    S["poster"] = {"type": "obj", "filename": write_obj("poster", V, [[0, 1], [1, 1], [1, 0], [0, 0]], [(0, 3, 1), (1, 3, 2)]), "bsdf": paper_bsdf("poster.png")}
    bx = roty([[x, y, z] for x in (-10, 10) for y in (0, 2.6) for z in (-3.4, 1.0)], math.radians(-4), [0.5, 0, -6])
    S["stand"] = {"type": "obj", "filename": write_obj("stand", bx, [[0, 0]] * 8,
                  [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]),
                  "bsdf": {"type": "twosided", "b": {"type": "principled", "base_color": {"type": "rgb", "value": [0.36, 0.25, 0.16]}, "roughness": 0.5}}}
    # bank statement, flat with the far edge lifting a little
    sw, sd = 21.6, 21.6 * 1600 / 1240
    def curl(x, z):
        lift = max(0.0, (-z - (sd / 2 - 4.0)) / 4.0)
        return 0.25 + 1.6 * lift ** 2 + 0.025 * math.sin(x * 0.35) * (0.5 + 0.5 * math.cos(z * 0.2))
    V, UV, F = sheet(40, 50, sw, sd, curl)
    V = roty(V, math.radians(-9), [30, 0, 3])
    S["statement"] = {"type": "obj", "filename": write_obj("statement", V, UV, F), "bsdf": paper_bsdf("statement.png")}
    # highlighter resting on the statement
    def pen(r, x0, x1, n=40):
        V, F = [], []
        th = np.linspace(0, 2 * np.pi, n, endpoint=False)
        for x in (x0, x1):
            for t in th: V.append([x, r + r * math.sin(t), r * math.cos(t)])
        for k in range(n):
            a, b = k, (k + 1) % n
            F += [(a, b, n + a), (b, n + b, n + a)]
        V += [[x0, r, 0], [x1, r, 0]]
        for k in range(n):
            F += [(2 * n, (k + 1) % n, k), (2 * n + 1, n + k, n + (k + 1) % n)]
        return np.array(V), F
    for nm, (x0, x1, col) in {"pen_body": (-6.5, 4.0, [0.62, 0.50, 0.22]), "pen_cap": (4.0, 7.2, [0.12, 0.12, 0.12])}.items():
        V, F = pen(0.75, x0, x1)
        V = V + np.array([0, 0.45, 0])
        V = roty(V, math.radians(-28), [34, 0, 10.5])
        S[nm] = {"type": "obj", "filename": write_obj(nm, V, [[0, 0]] * len(V), F),
                 "bsdf": {"type": "twosided", "b": {"type": "principled", "base_color": {"type": "rgb", "value": col}, "roughness": 0.35, "specular": 0.5}}}
    return mi.load_dict(S)

if __name__ == "__main__":
    spp = int(sys.argv[1]) if len(sys.argv) > 1 else 32
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 960
    h = int(round(w * 440 / 960))
    out = sys.argv[3] if len(sys.argv) > 3 else "/tmp/r6/test.png"
    img = mi.render(build(spp, w, h))
    mi.util.write_bitmap(out.replace(".png", ".exr"), img)
    mi.util.write_bitmap(out, img)
    print("wrote", out)

SHOTS = {  # close-ups for each case, same scene and light
    "case-nepalbuddy": dict(origin=(-30, 52, 40), target=(-31, 0, 2), fov=46),
    "case-namaste-kalika": dict(origin=(3, 40, 44), target=(0.5, 13, -10), fov=42),
    "case-know-your-finance": dict(origin=(33, 44, 36), target=(31, 0, 3), fov=40),
}
def shots(spp=384):
    for n, kw in SHOTS.items():
        img = mi.render(build(spp, 900, 600, **kw))
        mi.util.write_bitmap(f"/tmp/r6/{n}.exr", img)
