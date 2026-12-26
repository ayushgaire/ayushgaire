"""Small helpers to build meshes (as PLY) and render them with Mitsuba 3."""
import numpy as np, os, struct

OUT = os.environ.get("R3_TMP", "/tmp/r3/meshes")
os.makedirs(OUT, exist_ok=True)
_counter = [0]

def write_ply(verts, faces, colors=None, name=None):
    verts = np.asarray(verts, dtype=np.float32)
    faces = np.asarray(faces, dtype=np.int32)
    _counter[0] += 1
    path = os.path.join(OUT, (name or f"m{_counter[0]}") + ".ply")
    with open(path, "wb") as f:
        hdr = ["ply", "format binary_little_endian 1.0", f"element vertex {len(verts)}",
               "property float x", "property float y", "property float z"]
        if colors is not None:
            hdr += ["property float r", "property float g", "property float b"]
        hdr += [f"element face {len(faces)}", "property list uchar int vertex_indices", "end_header"]
        f.write(("\n".join(hdr) + "\n").encode())
        if colors is not None:
            c = np.clip(np.asarray(colors, dtype=np.float32), 0, 1)
            rec = np.zeros(len(verts), dtype=[("p", "<f4", 3), ("c", "<f4", 3)])
            rec["p"] = verts; rec["c"] = c
            f.write(rec.tobytes())
        else:
            f.write(verts.tobytes())
        fr = np.zeros(len(faces), dtype=[("n", "u1"), ("i", "<i4", 3)])
        fr["n"] = 3; fr["i"] = faces
        f.write(fr.tobytes())
    return path

def grid_faces(nx, nz, offset=0):
    idx = np.arange(nx * nz).reshape(nz, nx) + offset
    a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c = idx[1:, :-1].ravel(); d = idx[1:, 1:].ravel()
    return np.concatenate([np.stack([a, c, b], 1), np.stack([b, c, d], 1)])

# ---- primitive meshes ----
def box(cx, cy, cz, sx, sy, sz, rot_y=0.0):
    """Axis box centred at (cx, cy, cz) with full sizes sx, sy, sz, rotated about y."""
    hx, hy, hz = sx / 2, sy / 2, sz / 2
    v = np.array([[x, y, z] for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)], dtype=float)
    f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return _place(v, f, cx, cy, cz, rot_y)

def prism_roof(cx, cy, cz, sx, sz, h, rot_y=0.0):
    """Gable roof: ridge runs along x."""
    hx, hz = sx / 2, sz / 2
    v = np.array([[-hx, 0, -hz], [hx, 0, -hz], [hx, 0, hz], [-hx, 0, hz], [-hx, h, 0], [hx, h, 0]], dtype=float)
    f = [(0, 4, 5), (0, 5, 1), (3, 2, 5), (3, 5, 4), (0, 3, 4), (1, 5, 2), (0, 1, 2), (0, 2, 3)]
    return _place(v, f, cx, cy, cz, rot_y)

def lathe(profile, cx, cy, cz, seg=48):
    """Revolve (r, y) profile around the y axis."""
    pr = np.asarray(profile, dtype=float)
    th = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    v = []
    for r, y in pr:
        for t in th:
            v.append([cx + r * np.cos(t), cy + y, cz + r * np.sin(t)])
    f = []
    n = len(pr)
    for i in range(n - 1):
        for j in range(seg):
            a = i * seg + j; b = i * seg + (j + 1) % seg; c = (i + 1) * seg + j; d = (i + 1) * seg + (j + 1) % seg
            f += [(a, c, b), (b, c, d)]
    return np.array(v), np.array(f)

def cone(cx, cy, cz, r, h, seg=32):
    return lathe([(r, 0), (r * 0.5, h * 0.5), (0.0001, h)], cx, cy, cz, seg)

def cylinder(cx, cy, cz, r, h, seg=32, r2=None):
    r2 = r if r2 is None else r2
    v, f = lathe([(0.0001, 0), (r, 0), (r2, h), (0.0001, h)], cx, cy, cz, seg)
    return v, f

def _place(v, f, cx, cy, cz, rot_y):
    c, s = np.cos(rot_y), np.sin(rot_y)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return v @ R.T + np.array([cx, cy, cz]), np.array(f)

def merge(parts):
    vs, fs, off = [], [], 0
    for v, f in parts:
        vs.append(v); fs.append(np.asarray(f) + off); off += len(v)
    return np.concatenate(vs), np.concatenate(fs)

# ---- noise ----
def value_noise(x, z, seed=0, scale=1.0):
    rng = np.random.default_rng(seed)
    G = rng.random((257, 257))
    xs, zs = x * scale, z * scale
    xi = np.floor(xs).astype(int) % 256; zi = np.floor(zs).astype(int) % 256
    xf = xs - np.floor(xs); zf = zs - np.floor(zs)
    u = xf * xf * (3 - 2 * xf); w = zf * zf * (3 - 2 * zf)
    a = G[zi, xi]; b = G[zi, xi + 1]; c = G[zi + 1, xi]; d = G[zi + 1, xi + 1]
    return (a * (1 - u) + b * u) * (1 - w) + (c * (1 - u) + d * u) * w

def fbm(x, z, oct=6, seed=0, scale=1.0, ridged=False):
    tot, amp, norm = 0.0, 1.0, 0.0
    for o in range(oct):
        n = value_noise(x, z, seed + o * 17, scale * (2 ** o))
        if ridged:
            n = 1 - np.abs(2 * n - 1); n = n * n
        tot = tot + amp * n; norm += amp; amp *= 0.5
    return tot / norm

def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)

def rgb(hexs):
    hexs = hexs.lstrip("#")
    return [int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4)]

def srgb_to_lin(c):
    c = np.asarray(c, dtype=float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
