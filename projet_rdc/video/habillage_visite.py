"""Habillage DOMOVA de la vidéo de visite (9:16, 1080x1920, sans son)."""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

V = "/home/user/my-first-project/projet_rdc/video"
SRC, OUT = V + "/visite_brute.mp4", V + "/DOMOVA_visite_RDC.mp4"
W, H, FPS = 1080, 1920, 24
BORD, CREME = (74, 20, 32), (243, 233, 220)
GOLD_D, GOLD_L, BLANC = (201, 164, 106), (170, 131, 72), (255, 255, 255)
def F(w, s): return ImageFont.truetype(f"{V}/fonts/Jost-{w}.ttf", s)
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def spaced(d, xy, txt, font, fill, sp, anchor="center"):
    ws = [d.textlength(c, font=font) for c in txt]; tot = sum(ws) + sp * (len(txt) - 1)
    x, y = xy
    if anchor == "center": x -= tot / 2
    for c, w in zip(txt, ws): d.text((x, y), c, font=font, fill=fill); x += w + sp
    return tot

def arch_path(cx, top, w, bottom, n=60):
    r = w / 2; cy = top + r; pts = [(cx - r, bottom)]
    for i in range(n + 1):
        a = math.pi + math.pi * i / n; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts.append((cx + r, bottom)); return pts

def logo(d, cy, fg, accent, s=1.0):
    f = F(500, int(54 * s)); tw = spaced(d, (0, -999), "DOMOVA", f, fg, int(16 * s))
    sym, gap = 44 * s, 22 * s; x0 = W / 2 - (sym + gap + tw) / 2
    d.line(arch_path(x0 + sym / 2, cy - 30 * s, sym, cy + 30 * s), fill=accent, width=max(2, int(4 * s)), joint="curve")
    spaced(d, (x0 + sym + gap, cy - 30 * s), "DOMOVA", f, fg, int(16 * s), anchor="left")

# dégradés fixes haut / bas pour la lisibilité (photo vue en entier, plein cadre)
def gradient(h, top=True, a0=120):
    g = Image.new("L", (1, h))
    for y in range(h):
        t = y / h if top else 1 - y / h
        g.putpixel((0, y), int(a0 * (1 - t) ** 1.6))
    return g.resize((W, h))
TOPG, BOTG = gradient(330, True, 125), gradient(680, False, 185)
SHADE = Image.new("RGB", (W, H), (20, 12, 10))
MASK = Image.new("L", (W, H), 0); MASK.paste(TOPG, (0, 0)); MASK.paste(BOTG, (0, H - 680))

# (début, fin, étiquette, titre)
TITLES = [
    (0.4, 4.6, "VISITE · PROJET 3D", "Le rez-de-chaussée"),
    (8.0, 11.8, "ARCHE & PLAFOND TERRACOTTA", "L'entrée"),
    (15.6, 19.4, "TABLE OVALE EN TRAVERTIN", "La salle à manger"),
    (23.2, 27.0, "CANAPÉ SOUS L'ESCALIER", "Le salon"),
    (29.6, 33.2, "FACE À LA FRAME TV", "Côté canapé"),
    (35.6, 39.0, "GRANDE ARCHE · ÎLOT DE 2,40 M", "La cuisine"),
    (41.4, 44.9, "RANGEMENTS SUR MESURE", "Le couloir"),
]

def overlay(img, t):
    img = Image.composite(SHADE, img, MASK)
    d = ImageDraw.Draw(img, "RGBA")
    logo(d, 120, BLANC, GOLD_D, 0.8)
    d.line([(W / 2 - 200, H - 118), (W / 2 + 200, H - 118)], fill=GOLD_D, width=2)
    spaced(d, (W / 2, H - 102), "@domova.btp", F(500, 34), BLANC, 2)
    spaced(d, (W / 2, H - 58), "INSTAGRAM · TIKTOK · WHATSAPP", F(400, 20), GOLD_D, 4)
    for a, b, lab, tit in TITLES:
        if a - 0.1 <= t <= b + 0.1:
            k = min(ease((t - a) / 0.6), ease((b - t) / 0.5)); A = int(255 * k); dy = int(22 * (1 - ease((t - a) / 0.6)))
            spaced(d, (W / 2 + 2, H - 328 + dy), lab, F(500, 28), (0, 0, 0, A // 2), 6)
            spaced(d, (W / 2, H - 330 + dy), lab, F(500, 28), (222, 190, 132, A), 6)
            tw = d.textlength(tit, font=F(500, 74))
            d.text((W / 2, H - 200 + dy), tit, font=F(500, 74), fill=BLANC + (A,), anchor="ms")
            ln = (tw / 2 + 10) * ease((t - a - 0.3) / 0.6)
            d.line([(W / 2 - ln, H - 172 + dy), (W / 2 + ln, H - 172 + dy)], fill=GOLD_D + (A,), width=3)
    return img

def end_card(t):
    im = Image.new("RGB", (W, H), BORD); d = ImageDraw.Draw(im, "RGBA")
    d.line(arch_path(W / 2, 36, W - 72, H - 150), fill=GOLD_D, width=3, joint="curve")
    A = int(255 * ease(t / 0.7))
    logo(d, 720, CREME, GOLD_D, 1.4)
    d.rectangle([0, 620, W, 820], fill=BORD + (255 - A,))
    spaced(d, (W / 2, 800), "CONSTRUCTION · RÉNOVATION · AMÉNAGEMENT", F(400, 22), GOLD_D + (A,), 5)
    b = ease((t - 0.8) / 0.7); B = int(255 * b); dy = int(20 * (1 - b))
    d.text((W / 2, 1010 + dy), "Votre projet", font=F(500, 72), fill=CREME + (B,), anchor="ms")
    d.text((W / 2, 1095 + dy), "commence ici.", font=F(500, 72), fill=CREME + (B,), anchor="ms")
    C = int(255 * ease((t - 1.5) / 0.7))
    d.line([(W / 2 - 230, H - 112), (W / 2 + 230, H - 112)], fill=GOLD_D + (C,), width=2)
    spaced(d, (W / 2, H - 96), "@domova.btp", F(500, 34), CREME + (C,), 2)
    spaced(d, (W / 2, H - 52), "INSTAGRAM · TIKTOK · WHATSAPP", F(400, 20), GOLD_D + (C,), 4)
    return im

def reveal(a_img, b_img, p):  # signature : révélation par l'arche
    p = ease(p); w = 60 + p * W * 2.4; top = H * 0.55 - p * H * 1.3
    pts = arch_path(W / 2, top, w, H + 10)
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    out = Image.composite(b_img, a_img, m)
    if p < 0.97: ImageDraw.Draw(out).line(pts, fill=GOLD_D, width=4, joint="curve")
    return out

dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", SRC, "-vf", f"scale={W}:{H}:flags=lanczos,fps={FPS}",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
    "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
    "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
    "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
n, last, TR, END = 0, None, 0.8, 4.6
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    last = Image.frombytes("RGB", (W, H), buf)
    enc.stdin.write(overlay(last, n / FPS).tobytes()); n += 1
dur = n / FPS
for k in range(round(END * FPS)):
    t = k / FPS; fr = end_card(t)
    if t < TR: fr = reveal(overlay(last, dur + t), fr, t / TR)
    enc.stdin.write(fr.tobytes())
    if "--preview" in sys.argv and k == round(3 * FPS): fr.save("/tmp/claude-0/s/386280733846/scratchpad/tour/end.jpg")
enc.stdin.close(); enc.wait()
print(f"visite {dur:.1f} s + fin {END} s → {OUT}")
