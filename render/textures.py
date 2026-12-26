"""Paper textures for the round 6 still life: a trek map, the kitchen curry poster, a bank statement.
All content is illustrative: the QR encodes a placeholder string, the statement rows are invented."""
import numpy as np, os, sys, qrcode
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib3d import fbm
OUT = "/tmp/r6/tex"; os.makedirs(OUT, exist_ok=True)
F = os.path.expanduser("~/.fonts/")
def font(name, size): return ImageFont.truetype(F + name, size)
JP = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
def jp(size): return ImageFont.truetype(JP, size)
rng = np.random.default_rng(7)

def paper(w, h, base=(238, 232, 219), grain=6, seed=1):
    n = fbm(*np.meshgrid(np.linspace(0, 40, w), np.linspace(0, 40 * h / w, h)), oct=4, seed=seed, scale=1.0)
    fine = np.random.default_rng(seed).normal(0, 1, (h, w))
    a = np.array(base, float)[None, None, :] + ((n - 0.5) * grain * 2 + fine * 1.6)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------- trek map ----------
def trek_map():
    W, H = 2000, 1400
    img = paper(W, H, (236, 231, 214), seed=3)
    X, Z = np.meshgrid(np.linspace(0, 6, W), np.linspace(0, 6 * H / W, H))
    h = fbm(X, Z, oct=6, seed=11, scale=0.55)
    h = h + 0.55 * (X / 6) + 0.25 * (1 - Z / 4.2)  # rises to the north-east
    # contours
    lev = h * 26
    f = lev - np.floor(lev)
    gy, gx = np.gradient(lev)
    g = np.hypot(gx, gy) + 1e-6
    line = np.clip(1.4 - np.minimum(f, 1 - f) / (g * 1.6), 0, 1)
    index = (np.floor(lev) % 5 == 0)
    a = np.asarray(img).astype(float)
    tint = np.array([128, 92, 60])
    strength = np.where(index, 1.0, 0.7)[..., None] * line[..., None]
    a = a * (1 - strength) + tint * strength
    # forest tint on lower slopes
    forest = (fbm(X, Z, oct=4, seed=5, scale=1.4) > 0.52) & (h < 1.0)
    a[forest] = a[forest] * 0.93 + np.array([150, 168, 128]) * 0.07
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # grid
    for x in range(0, W, 250): d.line([(x, 0), (x, H)], fill=(196, 188, 168), width=1)
    for y in range(0, H, 250): d.line([(0, y), (W, y)], fill=(196, 188, 168), width=1)
    # river
    rv = [(0, 1180), (260, 1120), (430, 1150), (640, 1040), (820, 990), (980, 1010), (1150, 900), (1300, 880), (1500, 760), (1700, 720), (2000, 600)]
    d.line(rv, fill=(104, 128, 148), width=6, joint="curve")
    # trail
    pts = {"Nayapul": (300, 1080), "Tikhedhunga": (720, 880), "Ulleri": (930, 720), "Ghorepani": (1320, 470), "Poon Hill": (1460, 330)}
    path = [(300, 1080), (420, 1010), (560, 960), (720, 880), (820, 800), (930, 720), (1060, 650), (1180, 560), (1320, 470), (1400, 400), (1460, 330)]
    for i in range(len(path) - 1):
        (x0, y0), (x1, y1) = path[i], path[i + 1]
        L = int(np.hypot(x1 - x0, y1 - y0))
        for s in range(0, L, 26):
            e = min(s + 16, L)
            d.line([(x0 + (x1 - x0) * s / L, y0 + (y1 - y0) * s / L), (x0 + (x1 - x0) * e / L, y0 + (y1 - y0) * e / L)], fill=(140, 52, 36), width=10)
    lab = font("ibm-plex-sans-latin-600-normal.ttf", 46)
    small = font("ibm-plex-sans-latin-400-normal.ttf", 30)
    for name, (x, y) in pts.items():
        d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(246, 241, 228), outline=(60, 52, 44), width=5)
        dx = 26 if name not in ("Poon Hill",) else -230
        d.text((x + dx, y - 26), name, fill=(40, 36, 32), font=lab)
    d.text((1460 - 230, 330 + 20), "3,210 m", fill=(90, 80, 70), font=small)
    # peaks
    for (x, y, n) in [(1780, 150, "Dhaulagiri"), (1830, 520, "Annapurna South")]:
        d.text((x - 300, y), n, fill=(90, 80, 70), font=small)
    # title block
    d.rectangle([60, 60, 760, 300], fill=(246, 242, 232), outline=(70, 62, 52), width=3)
    d.text((95, 85), "GHOREPANI POON HILL", fill=(34, 30, 28), font=font("ibm-plex-sans-latin-600-normal.ttf", 50))
    d.text((95, 160), "Annapurna region · 4–5 days · Easy", fill=(70, 62, 52), font=small)
    d.text((95, 215), "nepalbuddy  ·  journey map", fill=(120, 104, 88), font=font("ibm-plex-mono-400.ttf", 30))
    # scale bar
    d.rectangle([1600, 1270, 1900, 1284], outline=(60, 52, 44), width=3); d.rectangle([1600, 1270, 1750, 1284], fill=(60, 52, 44))
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img.save(f"{OUT}/map.png")
    for i in range(4):  # four fold panels
        img.crop((i * W // 4, 0, (i + 1) * W // 4, H)).save(f"{OUT}/map_{i}.png")

# ---------- kitchen poster (wording copied from the site's print page) ----------
def poster():
    W, H = 1100, 1556
    img = paper(W, H, (246, 244, 238), grain=3, seed=8)
    d = ImageDraw.Draw(img)
    c = W // 2
    def ctext(y, s, f, fill=(30, 28, 26)):
        w = d.textlength(s, font=f); d.text((c - w / 2, y), s, font=f, fill=fill)
    ctext(110, "NAMASTE KALIKA", font("ibm-plex-sans-latin-600-normal.ttf", 58))
    ctext(200, "宮崎本店", jp(44), (90, 84, 78))
    ctext(290, "本日のカレーを登録", jp(84))
    q = qrcode.QRCode(border=0, box_size=1, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data("SAMPLE-NOT-A-REAL-KITCHEN-CODE-0000000000000000"); q.make()
    m = np.array(q.get_matrix(), bool); n = m.shape[0]
    size = 560; cell = size // n; size = cell * n
    x0, y0 = c - size // 2, 440
    for j in range(n):
        for i in range(n):
            if m[j, i]: d.rectangle([x0 + i * cell, y0 + j * cell, x0 + (i + 1) * cell - 1, y0 + (j + 1) * cell - 1], fill=(22, 22, 22))
    steps = ["1  スマホでスキャン（ログイン不要）", "2  今日のカレーをえらぶ", "3  「本日分として公開」をタップ"]
    for k, s in enumerate(steps): d.text((170, 1080 + k * 78), s, font=jp(46), fill=(40, 38, 36))
    d.line([(120, 1340), (W - 120, 1340)], fill=(200, 194, 184), width=3)
    ctext(1370, "このQRはスタッフエリアに掲示してください。", jp(34), (100, 94, 88))
    ctext(1420, "共有された場合は再発行してください。", jp(34), (100, 94, 88))
    img.filter(ImageFilter.GaussianBlur(0.5)).save(f"{OUT}/poster.png")

# ---------- bank statement printout (invented rows) ----------
def statement():
    W, H = 1240, 1600
    img = paper(W, H, (247, 246, 242), grain=3, seed=21)
    d = ImageDraw.Draw(img)
    mono = font("ibm-plex-mono-400.ttf", 30); monob = font("ibm-plex-mono-600.ttf", 30)
    d.text((90, 90), "statement_nov.csv", font=font("ibm-plex-mono-600.ttf", 44), fill=(30, 30, 30))
    d.text((90, 150), "exported from bank · columns in the bank's own order", font=font("ibm-plex-sans-latin-400-normal.ttf", 28), fill=(110, 110, 110))
    cols = [90, 330, 760, 960]
    hdr = ["Posted Date", "Description", "Debit", "Credit"]
    y = 260
    # soft highlighter marks on the header cells (what the importer matches)
    for i, x in enumerate(cols):
        w = d.textlength(hdr[i], font=monob)
        d.rectangle([x - 8, y - 4, x + w + 8, y + 40], fill=(236, 214, 150))
    for i, x in enumerate(cols): d.text((x, y), hdr[i], font=monob, fill=(25, 25, 25))
    d.line([(80, y + 58), (W - 80, y + 58)], fill=(120, 120, 120), width=2)
    rows = [("11/01/2026", "Rent - Oak St", "650.00", ""), ("11/02/2026", "Grocery store", "48.17", ""),
            ("11/04/2026", "Campus bookstore", "32.50", ""), ("11/07/2026", "Payroll deposit", "", "412.00"),
            ("11/09/2026", "Phone plan", "25.00", ""), ("11/12/2026", "Coffee shop", "4.75", ""),
            ("11/14/2026", "Grocery store", "61.02", ""), ("11/18/2026", "Bus pass", "20.00", ""),
            ("11/21/2026", "Payroll deposit", "", "412.00"), ("11/23/2026", "Streaming", "11.99", ""),
            ("11/26/2026", "Grocery store", "39.84", ""), ("11/28/2026", "Gym", "15.00", "")]
    for k, r in enumerate(rows):
        yy = y + 90 + k * 78
        for i, x in enumerate(cols):
            if r[i]:
                tx = x if i < 2 else x + (150 - d.textlength(r[i], font=mono))
                d.text((tx, yy), r[i], font=mono, fill=(45, 45, 45))
        d.line([(80, yy + 56), (W - 80, yy + 56)], fill=(222, 220, 214), width=1)
    d.text((90, H - 130), "page 1 of 1", font=font("ibm-plex-sans-latin-400-normal.ttf", 26), fill=(140, 140, 140))
    img.filter(ImageFilter.GaussianBlur(0.5)).save(f"{OUT}/statement.png")

# ---------- desk surface: honed dark slate ----------
def slate():
    W = H = 2048
    X, Z = np.meshgrid(np.linspace(0, 8, W), np.linspace(0, 8, H))
    n = fbm(X, Z, oct=6, seed=31, scale=0.7); s = fbm(X * 3, Z * 0.4, oct=4, seed=32, scale=1.0)
    base = np.array([74, 80, 86], float)
    a = base[None, None] * (0.86 + 0.22 * n[..., None] + 0.06 * s[..., None])
    a += np.random.default_rng(3).normal(0, 2.2, (H, W, 1))
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{OUT}/slate.png")

if __name__ == "__main__":
    trek_map(); poster(); statement(); slate(); print("ok")
