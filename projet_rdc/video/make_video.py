"""Vidéo de présentation du projet RDC — DOMOVA (9:16, 1080x1920, 30 fps, sans musique)."""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = "/home/user/my-first-project/projet_rdc"
FONTS = sys.argv[1] if len(sys.argv) > 1 else "fonts"
OUT = R + "/video/DOMOVA_presentation_RDC.mp4"
W, H, FPS = 1080, 1920, 30
BORD, BORD2 = (74, 20, 32), (46, 11, 20)
CREME, BLANC = (243, 233, 220), (254, 245, 231)
GOLD_L, GOLD_D, NOIR = (170, 131, 72), (201, 164, 106), (17, 17, 17)
TR = 0.7  # durée de la transition "révélation par l'arche"

def F(w, s): return ImageFont.truetype(f"{FONTS}/Jost-{w}.ttf", s)

def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def spaced(d, xy, txt, font, fill, sp, anchor="center"):
    ws = [d.textlength(c, font=font) for c in txt]
    tot = sum(ws) + sp * (len(txt) - 1)
    x, y = xy
    if anchor == "center": x -= tot / 2
    for c, w in zip(txt, ws):
        d.text((x, y), c, font=font, fill=fill); x += w + sp
    return tot

def arch_path(cx, top, w, bottom, n=60):
    r = w / 2; cy = top + r
    pts = [(cx - r, bottom)]
    for i in range(n + 1):
        a = math.pi + math.pi * i / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts.append((cx + r, bottom))
    return pts

def logo(d, cy, fg, accent, scale=1.0):
    s = scale
    f = F(500, int(54 * s))
    tw = spaced(d, (0, -999), "DOMOVA", f, fg, int(16 * s))  # mesure
    sym_w = 44 * s; gap = 22 * s
    x0 = W / 2 - (sym_w + gap + tw) / 2
    pts = arch_path(x0 + sym_w / 2, cy - 30 * s, sym_w, cy + 30 * s)
    d.line(pts, fill=accent, width=max(2, int(4 * s)), joint="curve")
    spaced(d, (x0 + sym_w + gap, cy - 30 * s), "DOMOVA", f, fg, int(16 * s), anchor="left")

# ---------- décor fixe (crème, grande arche champagne, logo, réseaux) ----------
def decor():
    im = Image.new("RGB", (W, H), BLANC); d = ImageDraw.Draw(im)
    d.line(arch_path(W / 2, 36, W - 72, H - 150), fill=GOLD_D, width=3, joint="curve")
    logo(d, 140, NOIR, GOLD_L, 0.8)
    d.line([(W / 2 - 230, H - 112), (W / 2 + 230, H - 112)], fill=GOLD_D, width=2)
    spaced(d, (W / 2, H - 96), "@domova.btp", F(500, 34), BORD, 2)
    spaced(d, (W / 2, H - 52), "INSTAGRAM · TIKTOK · WHATSAPP", F(400, 20), GOLD_L, 4)
    return im
DECOR = decor()

# ---------- photo dans sa fenêtre, montrée entière, léger zoom ----------
TOP, BOT = 300, 1760
def load_fit(path, maxw, maxh):
    im = Image.open(path).convert("RGB")
    k = min(maxw / im.width, maxh / im.height)
    size = (round(im.width * k), round(im.height * k))
    big = im.resize((round(size[0] * 1.06), round(size[1] * 1.06)), Image.LANCZOS)
    return big, size

def rounded_mask(size, r):
    m = Image.new("L", size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], r, fill=255); return m

class Shot:
    def __init__(self, path, title, label, chips=(), dur=4.0, maxw=840, zoom_in=True):
        self.big, self.size = load_fit(path, maxw, BOT - TOP - (150 if chips else 0))
        self.mask = rounded_mask(self.size, 18)
        self.title, self.label, self.chips, self.dur, self.zin = title, label, chips, dur, zoom_in
    def frame(self, t):
        im = DECOR.copy(); d = ImageDraw.Draw(im, "RGBA")
        p = min(1, t / self.dur)
        z = 1.0 + 0.05 * (p if self.zin else 1 - p)
        bw, bh = self.big.size; cw, ch = bw / z, bh / z
        x0, y0 = (bw - cw) / 2, (bh - ch) / 2
        ph = self.big.resize(self.size, Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        area_h = BOT - TOP - (150 if self.chips else 0)
        px = (W - self.size[0]) // 2; py = TOP + (area_h - self.size[1]) // 2
        im.paste(ph, (px, py), self.mask)
        d.rounded_rectangle([px - 1, py - 1, px + self.size[0], py + self.size[1]], 18, outline=GOLD_D + (255,), width=2)
        a = ease((t - 0.25) / 0.6)
        dy = int(18 * (1 - a)); A = int(255 * a)
        spaced(d, (W / 2, 186 + dy), self.label, F(500, 24), GOLD_L + (A,), 5)
        d.text((W / 2, 278 + dy), self.title, font=F(500, 52), fill=NOIR + (A,), anchor="ms")
        if self.chips:
            cy = py + self.size[1] + 60; f = F(400, 26)
            ws = [d.textlength(c, font=f) + 44 for c in self.chips]
            rows, row = [], []
            for c, w in zip(self.chips, ws):
                if row and sum(x[1] for x in row) + 14 * len(row) + w > 900: rows.append(row); row = []
                row.append((c, w))
            rows.append(row)
            for ri, row in enumerate(rows):
                x = W / 2 - (sum(w for _, w in row) + 14 * (len(row) - 1)) / 2
                for ci, (c, w) in enumerate(row):
                    aa = int(255 * ease((t - 0.6 - 0.15 * (ci + ri * 2)) / 0.5))
                    d.rounded_rectangle([x, cy + ri * 66, x + w, cy + ri * 66 + 50], 25, fill=BORD + (aa,))
                    d.text((x + w / 2, cy + ri * 66 + 25), c, font=f, fill=CREME + (aa,), anchor="mm")
                    x += w + 14
        return im

class Intro:
    dur = 3.6
    def frame(self, t):
        im = DECOR.copy(); d = ImageDraw.Draw(im, "RGBA")
        # masque le logo du décor pour le grand logo central
        d.rectangle([150, 90, 930, 190], fill=BLANC)
        a = ease(t / 0.8)
        logo(d, 700, NOIR, GOLD_L, 1.4)
        d.rectangle([0, 600, W, 800], fill=BLANC + (int(255 * (1 - a)),))
        b = ease((t - 0.7) / 0.7); A = int(255 * b); dy = int(24 * (1 - b))
        spaced(d, (W / 2, 880 + dy), "PROPOSITION D'AMÉNAGEMENT", F(500, 26), GOLD_L + (A,), 6)
        d.text((W / 2, 1010 + dy), "Rénovation du", font=F(500, 76), fill=NOIR + (A,), anchor="ms")
        d.text((W / 2, 1100 + dy), "rez-de-chaussée", font=F(500, 76), fill=NOIR + (A,), anchor="ms")
        c = ease((t - 1.3) / 0.7); C = int(255 * c)
        d.line([(W / 2 - 160 * c, 1160), (W / 2 + 160 * c, 1160)], fill=GOLD_D + (C,), width=2)
        d.text((W / 2, 1230), "Moderne · lumineux · touches marocaines", font=F(400, 34), fill=BORD + (C,), anchor="ms")
        return im

class End:
    dur = 4.6
    def frame(self, t):
        im = Image.new("RGB", (W, H), BORD); d = ImageDraw.Draw(im, "RGBA")
        d.line(arch_path(W / 2, 36, W - 72, H - 150), fill=GOLD_D, width=3, joint="curve")
        a = ease(t / 0.7); A = int(255 * a)
        logo(d, 720, CREME, GOLD_D, 1.4)
        d.rectangle([0, 620, W, 820], fill=BORD + (255 - A,))
        spaced(d, (W / 2, 800), "CONSTRUCTION · RÉNOVATION · AMÉNAGEMENT", F(400, 22), GOLD_D + (A,), 5)
        b = ease((t - 0.8) / 0.7); B = int(255 * b); dy = int(20 * (1 - b))
        d.text((W / 2, 1010 + dy), "Votre projet", font=F(500, 72), fill=CREME + (B,), anchor="ms")
        d.text((W / 2, 1095 + dy), "commence ici.", font=F(500, 72), fill=CREME + (B,), anchor="ms")
        c = ease((t - 1.5) / 0.7); C = int(255 * c)
        d.line([(W / 2 - 230, H - 112), (W / 2 + 230, H - 112)], fill=GOLD_D + (C,), width=2)
        spaced(d, (W / 2, H - 96), "@domova.btp", F(500, 34), CREME + (C,), 2)
        spaced(d, (W / 2, H - 52), "INSTAGRAM · TIKTOK · WHATSAPP", F(400, 20), GOLD_D + (C,), 4)
        return im

RD = R + "/rendus/"
scenes = [
    Intro(),
    Shot(R + "/plan_B_moderne.png", "Le plan", "AMÉNAGEMENT DU REZ-DE-CHAUSSÉE",
         ["Entrée", "Cuisine & îlot", "Salle à manger", "Salon"], 4.2, maxw=940),
    Shot(RD + "3d.jpg", "Vue d'ensemble", "UN SEUL GRAND VOLUME",
         ["Parquet point de Hongrie", "Deux arches alignées"], 4.2, maxw=940),
    Shot(RD + "entree.jpg", "L'entrée", "ARCHE & PLAFOND TERRACOTTA", dur=4.0),
    Shot(RD + "couloir.jpg", "Du séjour vers l'entrée", "RANGEMENTS SUR MESURE", dur=3.8, zoom_in=False),
    Shot(RD + "cuisine.jpg", "La cuisine", "GRANDE ARCHE · ÎLOT DE 2,40 M", dur=4.0),
    Shot(RD + "sejour.jpg", "La salle à manger", "TABLE OVALE EN TRAVERTIN", dur=4.0, zoom_in=False),
    Shot(RD + "salon.jpg", "Le salon", "CANAPÉ SOUS L'ESCALIER", dur=4.0),
    Shot(RD + "tv.jpg", "Côté canapé", "FACE À LA FRAME TV",
         ["Moulures légères", "Touches marocaines", "Lumière du jardin"], 4.2, maxw=940),
    End(),
]

# ---------- transition : la scène suivante se révèle par une arche qui s'ouvre ----------
def reveal(a_img, b_img, p):
    p = ease(p)
    w = 60 + p * (W * 2.4); top = H * 0.55 - p * H * 1.3
    pts = arch_path(W / 2, top, w, H + 10)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    out = Image.composite(b_img, a_img, m)
    if p < 0.97: ImageDraw.Draw(out).line(pts, fill=GOLD_D, width=4, joint="curve")
    return out

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
    "-shortest", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
total = 0
for i, s in enumerate(scenes):
    n = round(s.dur * FPS)
    for k in range(n):
        t = k / FPS
        img = s.frame(t)
        if i > 0 and t < TR:
            prev = scenes[i - 1]
            img = reveal(prev.frame(prev.dur + t), img, t / TR)
        ff.stdin.write(img.tobytes()); total += 1
    if "--preview" in sys.argv:
        s.frame(min(2.5, s.dur - 0.1)).save(f"/tmp/claude-0/s/386280733846/scratchpad/vid/preview_{i:02d}.jpg", quality=80)
ff.stdin.close(); ff.wait()
print("frames", total, "durée", total / FPS, "s →", OUT)
