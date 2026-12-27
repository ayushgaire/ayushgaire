"""Round 7: NepalBuddy on a laptop and Namaste Kalika on a phone, path traced with Mitsuba 3.
The screens show real screenshots of the live sites, taken Dec 26, 2026."""
import numpy as np, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mitsuba as mi
mi.set_variant("llvm_ad_rgb")
from scene import write_obj, roty, sheet
HERE = os.path.dirname(os.path.abspath(__file__))
TEX = "/tmp/r6/tex"

BOX_F = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
def box(name, x0, x1, y0, y1, z0, z1, xf=None):
    V = np.array([[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], float)
    if xf is not None: V = xf(V)
    return write_obj(name, V, [[0, 0]] * 8, BOX_F)
def quad(name, P, xf=None):
    P = np.array(P, float)
    if xf is not None: P = xf(P)
    return write_obj(name, P, [[0, 1], [1, 1], [1, 0], [0, 0]], [(0, 3, 1), (1, 3, 2)])
def mat(rgb, rough=0.5, metal=0.0, spec=0.5):
    return {"type": "twosided", "b": {"type": "principled", "base_color": {"type": "rgb", "value": rgb},
            "roughness": rough, "metallic": metal, "specular": spec}}
def rot_x(ang):
    c, s = math.cos(ang), math.sin(ang)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])

def base_scene(spp, w, h, origin, target, fov, light=11.0):
    S = {"type": "scene", "integrator": {"type": "path", "max_depth": 6}}
    S["cam"] = {"type": "perspective", "fov": fov, "fov_axis": "x",
                "to_world": mi.ScalarTransform4f().look_at(origin=list(origin), target=list(target), up=[0, 1, 0]),
                "film": {"type": "hdrfilm", "width": w, "height": h, "rfilter": {"type": "gaussian"}},
                "sampler": {"type": "independent", "sample_count": spp}}
    S["window"] = {"type": "rectangle", "to_world": mi.ScalarTransform4f().look_at(origin=[-90, 120, -40], target=[0, 0, 0], up=[0, 1, 0]).scale([55, 40, 1]),
                   "emitter": {"type": "area", "radiance": {"type": "rgb", "value": [light, light * 0.95, light * 0.86]}}}
    S["fill"] = {"type": "constant", "radiance": {"type": "rgb", "value": [0.42, 0.43, 0.46]}}
    V, UV, F = sheet(2, 2, 260, 180, lambda x, z: 0.0)
    S["desk"] = {"type": "obj", "filename": write_obj("desk7", V, UV * 2.2, F),
                 "bsdf": {"type": "principled", "base_color": {"type": "bitmap", "filename": f"{TEX}/slate.png", "filter_type": "bilinear"},
                          "roughness": 0.55, "specular": 0.35}}
    return S

def screen(name, P, img, glow):
    return {"type": "obj", "filename": quad(name, P),
            "emitter": {"type": "area", "radiance": {"type": "bitmap", "filename": img, "raw": False}},
            "bsdf": {"type": "principled", "base_color": {"type": "rgb", "value": [0.01, 0.01, 0.01]}, "roughness": 0.08, "specular": 0.6}}

def laptop(spp=64, w=900, h=600):
    S = base_scene(spp, w, h, origin=(30, 36, 46), target=(-1, 9, -4), fov=46)
    alu = mat([0.58, 0.59, 0.61], rough=0.38, metal=0.0, spec=0.55)
    W, D, T = 31.0, 21.5, 1.3
    tf = lambda V: roty(V, math.radians(18), [0, 0, 0])
    S["base"] = {"type": "obj", "filename": box("lt_base", -W / 2, W / 2, 0, T, -D / 2, D / 2, tf), "bsdf": alu}
    S["keys"] = {"type": "obj", "filename": quad("lt_keys", [[-13.2, T + 0.01, -9.6], [13.2, T + 0.01, -9.6], [13.2, T + 0.01, -1.0], [-13.2, T + 0.01, -1.0]], tf), "bsdf": {"type": "twosided", "b": {"type": "principled", "base_color": {"type": "bitmap", "filename": f"{HERE}/keyboard.png"}, "roughness": 0.6}}}
    S["pad"] = {"type": "obj", "filename": quad("lt_pad", [[-6, T + 0.01, 0.8], [6, T + 0.01, 0.8], [6, T + 0.01, 8.6], [-6, T + 0.01, 8.6]], tf), "bsdf": mat([0.5, 0.51, 0.53], 0.3, spec=0.6)}
    # lid opened ~110 degrees: hinge at the back edge
    open_ = math.radians(20)  # lean back from vertical
    H = 20.6
    hinge = np.array([0, T, -D / 2])
    def lid(P):
        P = np.array(P, float); R = rot_x(-open_)
        return tf(P @ R.T + hinge)
    S["lid"] = {"type": "obj", "filename": box("lt_lid", -W / 2, W / 2, 0, H, -0.55, 0.0, lambda V: lid(V)), "bsdf": alu}
    S["bezel"] = {"type": "obj", "filename": quad("lt_bezel", lid([[-W / 2 + 0.2, H - 0.2, 0.01], [W / 2 - 0.2, H - 0.2, 0.01], [W / 2 - 0.2, 0.6, 0.01], [-W / 2 + 0.2, 0.6, 0.01]])), "bsdf": mat([0.02, 0.02, 0.02], 0.15, spec=0.6)}
    sw = 28.6; sh = sw * 868 / 1389
    y0 = 1.6
    S["screen"] = screen("lt_screen", lid([[-sw / 2, y0 + sh, 0.03], [sw / 2, y0 + sh, 0.03], [sw / 2, y0, 0.03], [-sw / 2, y0, 0.03]]), f"{HERE}/nepalbuddy.jpg", 1.0)
    return mi.load_dict(S)

def phone(spp=64, w=900, h=600):
    S = base_scene(spp, w, h, origin=(5, 19, 29), target=(3.6, 8.6, -2.5), fov=46)
    pw, ph, pt = 7.8, 14.6, 0.8
    lean = math.radians(16)
    def stand_xf(P):
        P = np.array(P, float); R = rot_x(-lean)
        return roty(P @ R.T + np.array([0, 1.6, -1.0]), math.radians(-12), [-3, 0, -4])
    S["body"] = {"type": "obj", "filename": box("ph_body", -pw / 2, pw / 2, 0, ph, -pt, 0, stand_xf), "bsdf": mat([0.08, 0.085, 0.09], 0.3, 0.6)}
    sw, sh = 7.2, 7.2 * 960 / 500
    S["screen"] = screen("ph_screen", stand_xf([[-sw / 2, 0.3 + sh, 0.02], [sw / 2, 0.3 + sh, 0.02], [sw / 2, 0.3, 0.02], [-sw / 2, 0.3, 0.02]]), f"{HERE}/namaste.jpg", 1.0)
    S["stand"] = {"type": "obj", "filename": box("ph_stand", -5.0, 5.0, 0, 1.9, -3.0, 1.2, lambda V: roty(V, math.radians(-12), [-3, 0, -4])),
                  "bsdf": mat([0.36, 0.25, 0.16], 0.5)}
    # a small copper karahi with curry, to the right
    from lib3d import lathe
    prof = [(r * 0.62, y * 0.62) for r, y in [(0.001, 0.0), (3.4, 0.0), (5.0, 1.2), (6.0, 2.9), (6.15, 3.2), (5.9, 3.2), (4.8, 1.5), (3.2, 0.45), (0.001, 0.45)]]
    V, F = lathe(prof, 8.6, 0, -2.0, 64)
    S["bowl"] = {"type": "obj", "filename": write_obj("ph_bowl", V, [[0, 0]] * len(V), [tuple(f) for f in F]), "bsdf": mat([0.78, 0.45, 0.28], 0.28, 1.0)}
    Vc, Fc = lathe([(0.001, 1.36), (3.25, 1.36), (3.29, 1.4), (0.001, 1.46)], 8.6, 0, -2.0, 64)
    S["curry"] = {"type": "obj", "filename": write_obj("ph_curry", Vc, [[0, 0]] * len(Vc), [tuple(f) for f in Fc]), "bsdf": mat([0.48, 0.20, 0.07], 0.45, spec=0.6)}
    for i, ang in enumerate((0.0, math.pi)):  # two handles
        cx, cz = 8.6 + 3.95 * math.cos(ang), -2.0 + 3.95 * math.sin(ang)
        S[f"handle{i}"] = {"type": "obj", "filename": box(f"ph_h{i}", cx - 0.55, cx + 0.55, 1.5, 2.05, cz - 0.55, cz + 0.55), "bsdf": mat([0.72, 0.55, 0.3], 0.3, 1.0)}
    return mi.load_dict(S)

if __name__ == "__main__":
    which, spp = sys.argv[1], int(sys.argv[2])
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 900
    img = mi.render({"laptop": laptop, "phone": phone}[which](spp, w, int(w * 2 / 3)))
    mi.util.write_bitmap(f"/tmp/r7/{which}.exr", img)
