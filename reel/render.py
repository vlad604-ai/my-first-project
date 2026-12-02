"""Moteur de rendu des Reels Kaï Bistrot (Python/Pillow -> ffmpeg H.264).

Usage :
  python3 reel/render.py v1        -> kai-reel-v1.mp4   (concept A, ~27 s)
  python3 reel/render.py v15       -> kai-reel-15s.mp4  (concept C, 15 s)
  python3 reel/render.py cover     -> kai-reel-cover.jpg
  python3 reel/render.py v1 --preview 3.0 8.5   -> PNG des instants donnés (contrôle)
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(ROOT, "build")
CLEAN = os.path.join(BUILD, "clean")
FONTS = os.path.join(ROOT, "fonts")
OUTDIR = os.path.join(ROOT, "..", "livrables")
os.makedirs(OUTDIR, exist_ok=True)

W, H, FPS = 1080, 1920, 30

# ---- charte (brand.md) ----
CREAM = (244, 237, 212)
BROWN = (91, 51, 24)
RED = (162, 62, 65)
BORDEAUX = (97, 43, 37)
PAPER = (250, 247, 238)

# zone sûre Instagram : texte entre ces bornes
SAFE_L, SAFE_R, SAFE_T, SAFE_B = 70, W - 140, 260, 1480


TEXT_SCALE = 1.25   # tous les textes +25 %
SPEED = 1.25        # plans 25 % plus rapides (l'écran de fin garde sa durée)


def font(kind, size):
    size = round(size * TEXT_SCALE)
    f = {"jost8": "jost-latin-800-normal.woff", "jost7": "jost-latin-700-normal.woff",
         "jost5": "jost-latin-500-normal.woff", "mono": "courier-prime-latin-400-normal.woff",
         "monob": "courier-prime-latin-700-normal.woff"}[kind]
    return ImageFont.truetype(os.path.join(FONTS, f), size)


def fit_font(kind, size, text, max_w, pad=44):
    """Réduit la taille si le texte dépasse la largeur disponible."""
    f = font(kind, size)
    while f.getlength(text) + pad > max_w and size > 20:
        size -= 2
        f = font(kind, size)
    return f


# ---------- easing ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_io(x):
    x = clamp(x)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_back(x, s=1.7):
    x = clamp(x) - 1
    return 1 + x * x * ((s + 1) * x + s)


# ---------- ressources ----------
_img_cache = {}


def photo(name, upscale_to=None):
    key = (name, upscale_to)
    if key not in _img_cache:
        im = Image.open(os.path.join(CLEAN, name + ".png")).convert("RGB")
        if upscale_to and im.width < upscale_to:
            r = upscale_to / im.width
            im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
            im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
        _img_cache[key] = im
    return _img_cache[key]


def logo(color, height):
    key = ("logo", color, height)
    if key not in _img_cache:
        im = Image.open(os.path.join(BUILD, f"logo_{color}.png"))
        r = height / im.height
        _img_cache[key] = im.resize((round(im.width * r), height), Image.LANCZOS)
    return _img_cache[key]


def make_background():
    rng = np.random.default_rng(7)
    base = np.zeros((H, W, 3), np.float32) + np.array(CREAM, np.float32)
    grain = rng.normal(0, 4.0, (H, W, 1)).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
    vign = (1 - 0.10 * np.clip(d, 0, 1.3) ** 2)[..., None]
    out = np.clip((base + grain) * vign, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB")


BG = None


def kb_crop(src, w, h, zoom, cx, cy):
    """Ken Burns : extrait une fenêtre (aspect w/h) zoomée/décalée, rééchantillonnée en (w,h)."""
    sw, sh = src.size
    ar = w / h
    if sw / sh > ar:
        bh = sh
        bw = sh * ar
    else:
        bw = sw
        bh = sw / ar
    bw /= zoom
    bh /= zoom
    slx, sly = (sw - bw) / 2, (sh - bh) / 2
    x0 = slx + cx * slx
    y0 = sly + cy * sly
    return src.resize((w, h), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh))


def rounded_mask(w, h, r):
    key = ("rmask", w, h, r)
    if key not in _img_cache:
        m = Image.new("L", (w * 2, h * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
        _img_cache[key] = m.resize((w, h), Image.LANCZOS)
    return _img_cache[key]


def shadow(w, h, r, blur=28, alpha=90):
    key = ("shadow", w, h, r, blur, alpha)
    if key not in _img_cache:
        pad = blur * 3
        s = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        ImageDraw.Draw(s).rounded_rectangle((pad, pad, pad + w, pad + h), r, fill=(60, 35, 15, alpha))
        _img_cache[key] = (s.filter(ImageFilter.GaussianBlur(blur)), pad)
    return _img_cache[key]


# ---------- éléments texte ----------
def tape_line(text_segments, fnt, pad=(22, 10), fill=CREAM + (242,), radius=10):
    """Une ligne de texte sur bandeau crème (style étiquette). segments = [(txt, couleur)]"""
    full = "".join(s for s, _ in text_segments)
    asc, desc = fnt.getmetrics()
    tw = fnt.getlength(full)
    th = asc + desc
    im = Image.new("RGBA", (int(tw + 2 * pad[0]), int(th + 2 * pad[1])), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius, fill=fill)
    x = pad[0]
    for s, col in text_segments:
        d.text((x, pad[1]), s, font=fnt, fill=col)
        x += fnt.getlength(s)
    return im


def paste_alpha(dst, im, x, y, alpha=1.0, scale=1.0, anchor="lt"):
    if alpha <= 0.001:
        return
    if scale != 1.0:
        im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.BICUBIC)
    if anchor == "c":
        x, y = x - im.width / 2, y - im.height / 2
    elif anchor == "ct":
        x = x - im.width / 2
    if alpha < 1:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    dst.alpha_composite(im, (int(round(x)), int(round(y))))


class Title:
    """Lignes Jost ExtraBold sur bandeaux, apparition en glissé vers le haut, décalées."""

    def __init__(self, lines, y, t0=0.12, size=86, x=SAFE_L, center=False, stagger=0.12, kind="jost8"):
        segs = [l if isinstance(l, list) else [(l, BROWN)] for l in lines]
        max_w = (W - 120) if center else (SAFE_R - x)
        longest = max(("".join(t for t, _ in sg) for sg in segs), key=len)
        widest = max(segs, key=lambda sg: font(kind, size).getlength("".join(t for t, _ in sg)))
        self.f = fit_font(kind, size, "".join(t for t, _ in widest), max_w)
        self.lines = [tape_line(sg, self.f) for sg in segs]
        self.y, self.t0, self.x, self.center, self.stagger = y, t0, x, center, stagger

    def height(self):
        return sum(im.height + 10 for im in self.lines) - 10

    def draw(self, fr, t):
        y = self.y
        for i, im in enumerate(self.lines):
            p = ease_out((t - self.t0 - i * self.stagger) / 0.32)
            if p > 0:
                x = W / 2 - im.width / 2 if self.center else self.x
                paste_alpha(fr, im, x, y + (1 - p) * 46, alpha=p)
            y += im.height + 10


class Typer:
    """Texte machine à écrire (Courier Prime) qui se tape, avec curseur."""

    def __init__(self, text, y, t0=0.1, size=50, x=SAFE_L, cps=30, center=False, color=BROWN, bold=True):
        max_w = (W - 120) if center else (SAFE_R - x)
        self.f = fit_font("monob" if bold else "mono", size, text + " ", max_w)
        self.text, self.y, self.t0, self.x, self.cps, self.center, self.color = text, y, t0, x, cps, center, color
        self.full_w = tape_line([(text, color)], self.f).width

    def height(self):
        a, d = self.f.getmetrics()
        return a + d + 20

    def draw(self, fr, t):
        if t < self.t0:
            return
        n = min(len(self.text), int((t - self.t0) * self.cps) + 1)
        typing = n < len(self.text)
        shown = self.text[:n]
        cur = "▌" if (typing or int(t * 2.4) % 2 == 0) else " "
        segs = [(shown, self.color)]
        im = tape_line(segs + ([(" ", self.color)] if cur == " " else []), self.f)
        x = W / 2 - self.full_w / 2 if self.center else self.x
        paste_alpha(fr, im, x, self.y)
        if cur != " ":
            asc, desc = self.f.getmetrics()
            cx = x + 22 + self.f.getlength(shown) + 4
            ImageDraw.Draw(fr).rectangle((cx, self.y + 14, cx + 7, self.y + 10 + asc + desc - 4), fill=RED + (255,))


class Chip:
    """Étiquette rouge Kaï (nom du plat) qui « pop »."""

    def __init__(self, text, y, t0=0.15, size=70, x=SAFE_L, center=False, fill=RED, color=CREAM, sub=None):
        f = fit_font("jost8", size, text, (W - 120) if center else (SAFE_R - x), pad=70)
        asc, desc = f.getmetrics()
        tw = f.getlength(text)
        im = Image.new("RGBA", (int(tw + 64), asc + desc + 30), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), im.height // 2, fill=fill + (255,))
        d.text((32, 13), text, font=f, fill=color)
        self.im, self.y, self.t0, self.x, self.center = im, y, t0, x, center
        self.sub = Typer(sub, y + im.height + 14, t0=t0 + 0.25, size=42, x=x, center=center) if sub else None

    def height(self):
        return self.im.height + (14 + self.sub.height() if self.sub else 0)

    def set_y(self, y):
        self.y = y
        if self.sub:
            self.sub.y = y + self.im.height + 14

    def draw(self, fr, t):
        p = (t - self.t0) / 0.38
        if p <= 0:
            return
        s = 0.6 + 0.4 * ease_back(p)
        cx = W / 2 if self.center else self.x + self.im.width / 2
        paste_alpha(fr, self.im, cx, self.y + self.im.height / 2, alpha=clamp(p * 3), scale=s, anchor="c")
        if self.sub:
            self.sub.draw(fr, t)


class BigNum:
    def __init__(self, text, cx, cy, t0=0.0, size=560, color=RED):
        f = font("jost8", size)
        bb = f.getbbox(text)
        im = Image.new("RGBA", (bb[2] + 40, bb[3] + 40), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((20 - bb[0] + 8, 20 + 10), text, font=f, fill=(40, 20, 10, 90))  # ombre portée douce
        d.text((20 - bb[0], 20), text, font=f, fill=color + (255,))
        self.im, self.cx, self.cy, self.t0 = im, cx, cy, t0

    def draw(self, fr, t):
        p = (t - self.t0) / 0.42
        if p <= 0:
            return
        s = 1.6 - 0.6 * ease_back(p, 2.2)
        paste_alpha(fr, self.im, self.cx, self.cy, alpha=clamp(p * 2.5), scale=s, anchor="c")


class Stack:
    """Empile des éléments texte à partir de y ; remonte le tout s'il dépasse la zone sûre."""

    def __init__(self, items, y, gap=10):
        self.items, self.gap = items, gap
        h = sum(it.height() for it in items) + gap * (len(items) - 1)
        y = min(y, SAFE_B - h)
        for it in items:
            set_y(it, y)
            y += it.height() + gap

    def height(self):
        return sum(it.height() for it in self.items) + self.gap * (len(self.items) - 1)

    def draw(self, fr, t):
        for it in self.items:
            it.draw(fr, t)


def set_y(it, y):
    if hasattr(it, "set_y"):
        it.set_y(y)
    else:
        it.y = y


def keep_safe(it):
    if isinstance(it, Stack) or not hasattr(it, "height"):
        return
    if it.y + it.height() > SAFE_B:
        set_y(it, SAFE_B - it.height())


# ---------- plans ----------
class Shot:
    def __init__(self, dur, kind, img=None, z=(1.0, 1.1), c0=(0, 0), c1=(0, 0), texts=(), rot=0.0,
                 stack=(), print_w=780, caption=None, top_logo=True):
        self.dur, self.kind, self.img, self.z, self.c0, self.c1 = dur, kind, img, z, c0, c1
        self.texts, self.rot, self.stack, self.print_w = list(texts), rot, list(stack), print_w
        self.caption, self.top_logo = caption, top_logo
        for it in self.texts:
            keep_safe(it)


CARD = (40, 300, 1000, 1250)  # x, y, w, h  (4:5)


def draw_top_logo(fr, color="red", y=118, h=128, alpha=1.0):
    lg = logo(color, h)
    paste_alpha(fr, lg, W / 2, y, alpha=alpha, anchor="ct")


def draw_footer(fr):
    f = font("mono", 34)
    txt = "85 rue du Faubourg Saint-Denis · Paris 10"
    d = ImageDraw.Draw(fr)
    d.text((W / 2 - f.getlength(txt) / 2, 1598), txt, font=f, fill=BROWN + (170,))


def render_print(name, w, rot, caption=None):
    key = ("print", name, w, rot, caption)
    if key in _img_cache:
        return _img_cache[key]
    src = photo(name, upscale_to=w)
    r = w / src.width
    ph = src.resize((w, round(src.height * r)), Image.LANCZOS)
    b, bb = 22, (96 if caption else 22)
    card = Image.new("RGBA", (w + 2 * b, ph.height + b + bb), PAPER + (255,))
    card.paste(ph, (b, b))
    if caption:
        f = font("mono", 40)
        ImageDraw.Draw(card).text((b + 6, b + ph.height + 24), caption, font=f, fill=BROWN)
    big = Image.new("RGBA", (card.width + 120, card.height + 120), (0, 0, 0, 0))
    sh = Image.new("RGBA", big.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((60 + 6, 60 + 14, 60 + card.width + 6, 60 + card.height + 14), fill=(50, 30, 10, 95))
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    big.alpha_composite(sh)
    big.alpha_composite(card, (60, 60))
    big = big.rotate(rot, resample=Image.BICUBIC, expand=True)
    _img_cache[key] = big
    return big


def draw_shot(fr, shot, t, punch=True):
    p = t / shot.dur
    k = ease_io(p)
    zoom = shot.z[0] + (shot.z[1] - shot.z[0]) * k
    cx = shot.c0[0] + (shot.c1[0] - shot.c0[0]) * k
    cy = shot.c0[1] + (shot.c1[1] - shot.c0[1]) * k
    pin = ease_out(t / 0.22) if punch else 1.0  # entrée : petit « punch »

    if shot.kind == "full":
        z = zoom * (1 + 0.06 * (1 - pin))
        img = kb_crop(photo(shot.img), W, H, z, cx, cy)
        fr.paste(img, (0, 0))
        # léger voile en haut pour le logo
        if shot.top_logo:
            draw_top_logo(fr, "cream", alpha=0.95)
    elif shot.kind == "card":
        x, y, w, h = CARD
        z = zoom * (1 + 0.05 * (1 - pin))
        img = kb_crop(photo(shot.img), w, h, z, cx, cy).convert("RGBA")
        img.putalpha(rounded_mask(w, h, 26))
        sh, pad = shadow(w, h, 26)
        dy = (1 - pin) * 70
        fr.alpha_composite(sh, (x - pad, int(y - pad + 16 + dy)))
        fr.alpha_composite(img, (x, int(y + dy)))
        draw_top_logo(fr, "red")
        draw_footer(fr)
    elif shot.kind == "print":
        draw_top_logo(fr, "red")
        draw_footer(fr)
        for (nm, rot, ox, oy, cap) in shot.stack:
            im = render_print(nm, shot.print_w, rot, cap)
            paste_alpha(fr, im, W / 2 + ox, 880 + oy, anchor="c")
        im = render_print(shot.img, shot.print_w, shot.rot, shot.caption)
        s = (1.0 + 0.035 * k) * (1.18 - 0.18 * ease_back(t / 0.3, 1.4))
        drop = (1 - ease_out(t / 0.3)) * -60
        paste_alpha(fr, im, W / 2 + cx * 30, 880 + drop + cy * 30, alpha=1.0, scale=s, anchor="c")
    elif shot.kind == "end":
        pass
    for el in shot.texts:
        el.draw(fr, t)


class EndCard:
    def __init__(self, dur, lines_mode="full"):
        self.dur, self.kind, self.texts, self.mode = dur, "end", [], lines_mode
        self.logo_h, self.logo_y = 430, 290
        y = self.logo_y + self.logo_h + 30
        self.title = Title([[("Réserve ta table", BROWN)]], y, t0=0.45, size=104, center=True)
        self.line_y = y + self.title.height() + 8
        y = self.line_y + 26
        self.addr1 = Typer("85 rue du Faubourg Saint-Denis", y, t0=0.8, size=44, center=True, cps=44)
        y += self.addr1.height() + 6
        self.addr2 = Typer("Paris 10e · 06 03 06 66 56", y, t0=1.3, size=44, center=True, cps=44)
        y += self.addr2.height() + 6
        self.hours = Typer("Mar–Dim · 11h30–15h · 18h30–23h", y, t0=1.75, size=40, center=True, cps=48, bold=False)
        y += self.hours.height() + 16
        self.closed = Chip("Fermé le lundi", y, t0=2.2, size=52, center=True)
        assert y + self.closed.height() <= SAFE_B + 5, y + self.closed.height()

    def draw(self, fr, t):
        p = ease_back(t / 0.55, 1.3)
        lg = logo("red", self.logo_h)
        paste_alpha(fr, lg, W / 2, self.logo_y + lg.height / 2, alpha=clamp(t / 0.2), scale=0.7 + 0.3 * p, anchor="c")
        self.title.draw(fr, t)
        # trait rouge sous le titre
        q = ease_out((t - 0.7) / 0.45)
        if q > 0:
            lw = 640 * q
            ImageDraw.Draw(fr).rounded_rectangle((W / 2 - lw / 2, self.line_y, W / 2 + lw / 2, self.line_y + 11), 5, fill=RED + (255,))
        for el in (self.addr1, self.addr2, self.hours, self.closed):
            el.draw(fr, t)


# =====================================================================
#  CONCEPT A : « Né à Shanghai, cuisiné rue du Faubourg » (~27 s)
# =====================================================================
def timeline_v1():
    TY = 1200  # ligne de texte basse (au-dessus de la zone légende Instagram)
    rv_stack = []
    shots = [
        Shot(2.0, "full", "morilles_main", z=(1.0, 1.13), c0=(0, -0.2), c1=(0.05, 0.1), texts=[
            Stack([Typer("Il suffit parfois de", 0, t0=0.0, size=54, cps=36),
                   Title([[("3 beaux", BROWN)], [("ingrédients.", RED)]], 0, t0=0.45, size=112)], TY - 120)]),
        Shot(1.4, "print", "ravioli_farce", rot=-4, print_w=720, texts=[
            Title([[("Des ", BROWN), ("morilles.", RED)]], 1330, t0=0.12, size=94)]),
        Shot(1.4, "print", "ravioli_pliage", rot=3, print_w=720,
             stack=[("ravioli_farce", -4, 0, 0, None)], texts=[
            Title(["Une pâte faite main."], 1330, t0=0.12, size=94)]),
        Shot(1.6, "print", "ravioli_plateau", rot=-1.5, print_w=720,
             stack=[("ravioli_farce", -4, 0, 0, None), ("ravioli_pliage", 3, 0, 0, None)], texts=[
            Title([[("Et du ", BROWN), ("temps.", RED)]], 1330, t0=0.12, size=94)]),
        Shot(2.0, "card", "facade", z=(1.22, 1.0), c0=(0.15, -0.35), c1=(0, 0), texts=[
            Stack([Typer("Je suis né à", 0, t0=0.1, size=50, cps=30),
                   Title([[("Shanghai.", RED)]], 0, t0=0.6, size=110)], TY)]),
        Shot(1.7, "print", "porte_saint_denis", rot=2.5, print_w=700, caption="Paris, porte Saint-Denis", texts=[
            Title(["Arrivé à Paris", [("à 20 ans.", RED)]], 1300, t0=0.1, size=94)]),
        Shot(1.4, "card", "mapo_ingredients", z=(1.0, 1.1), c0=(-0.2, -0.2), c1=(0.1, 0.1), texts=[
            Typer("Aujourd'hui, je cuisine…", TY + 60, t0=0.05, size=56, cps=36)]),
        Shot(1.4, "full", "mapo_wok", z=(1.05, 1.2), c0=(0, 0), c1=(0, -0.2), texts=[
            Title(["…ce qu'on mange", [("chez moi.", RED)]], TY, t0=0.08, size=104)]),
        Shot(1.4, "card", "mapo_flatlay", z=(1.12, 1.0), c0=(0, 0), c1=(0, 0), texts=[
            Chip("Mapo tofu", TY + 80, t0=0.1, sub="poivre du Sichuan")]),
        Shot(1.4, "print", "canard_laque", rot=-3, print_w=700, texts=[
            Chip("Canard laqué", 1350, t0=0.1)]),
        Shot(1.4, "card", "poulet_grille", z=(1.0, 1.12), c0=(0, 0.2), c1=(0, -0.1), texts=[
            Chip("Poulet grillé", TY + 80, t0=0.1, sub="sauce nammi aux herbes")]),
        Shot(1.4, "card", "nouilles_froides", z=(1.1, 1.0), c0=(0.2, 0.2), c1=(0, 0), texts=[
            Chip("Nouilles froides", TY + 80, t0=0.1, sub="comme à Shanghai l'été")]),
        Shot(1.4, "print", "cold_brew_tea", rot=2, print_w=700, texts=[
            Chip("Thé infusé à froid", 1350, t0=0.1)]),
        Shot(2.0, "card", "salle", z=(1.0, 1.1), c0=(-0.3, 0), c1=(0.3, 0), texts=[
            Title(["Une petite salle.", [("Comme à la maison.", RED)]], TY, t0=0.1, size=90)]),
        Shot(1.8, "card", "bento_nouilles", z=(1.0, 1.06), c0=(0, -0.1), c1=(0, 0.1), texts=[
            Title(["Le midi : bento", [("maison ", BROWN), ("12,90 €", RED)]], TY, t0=0.08, size=88)]),
        EndCard(3.4),
    ]
    return shots


# =====================================================================
#  CONCEPT C (variante 15 s) : « 3 plats à goûter chez Kaï »
# =====================================================================
def timeline_v15():
    TY = 1200
    return [
        Shot(1.8, "full", "mapo_wok", z=(1.0, 1.15), c0=(0, 0.1), c1=(0, -0.15), texts=[
            BigNum("3", W / 2, 640, t0=0.0),
            Stack([Title(["plats à goûter", [("chez Kaï", RED)]], 0, t0=0.35, size=96, center=True),
                   Typer("(le n°1 est fait main)", 0, t0=0.9, size=42, center=True, cps=40, bold=False)], 1010)]),
        Shot(1.7, "card", "mapo_flatlay", z=(1.12, 1.0), texts=[
            Stack([Typer("N°3", 0, t0=0.0, size=60, cps=20),
                   Chip("Mapo tofu", 0, t0=0.15, sub="tofu soyeux, poivre du Sichuan")], TY)]),
        Shot(1.5, "print", "canard_laque", rot=-3, print_w=700, texts=[
            Stack([Typer("N°2", 0, t0=0.0, size=60, cps=20),
                   Chip("Canard laqué", 0, t0=0.12)], 1270)]),
        Shot(1.4, "full", "morilles_main", z=(1.0, 1.12), c0=(0, -0.1), c1=(0, 0.1), texts=[
            Stack([Typer("N°1", 0, t0=0.0, size=60, cps=20),
                   Chip("Raviolis aux morilles", 0, t0=0.12, size=66)], TY)]),
        Shot(1.1, "print", "ravioli_pliage", rot=3, print_w=720, texts=[
            Title(["pliés un par un"], 1330, t0=0.08, size=94)]),
        Shot(1.4, "print", "ravioli_plateau", rot=-1.5, print_w=720, stack=[("ravioli_pliage", 3, 0, 0, None)], texts=[
            Chip("6 € les 3", 1340, t0=0.1, size=74)]),
        Shot(1.2, "print", "cold_brew_tea", rot=2, print_w=700, texts=[
            Title([[("+ thé glacé ", BROWN), ("maison", RED)]], 1330, t0=0.08, size=94)]),
        Shot(1.6, "card", "bento_nouilles", z=(1.0, 1.06), c0=(0, -0.1), c1=(0, 0.1), texts=[
            Title(["Le midi : bento", [("maison ", BROWN), ("12,90 €", RED)]], TY, t0=0.08, size=88)]),
        Shot(1.5, "card", "facade", z=(1.2, 1.0), c0=(0.15, -0.35), c1=(0, 0), texts=[
            Stack([Typer("Cuisine de Shanghai,", 0, t0=0.05, size=50, cps=40),
                   Title([[("rue du Faubourg.", RED)]], 0, t0=0.4, size=96)], TY)]),
        Shot(1.5, "card", "salle", z=(1.0, 1.1), c0=(-0.3, 0), c1=(0.3, 0), texts=[
            Title(["Une petite salle.", [("Comme à la maison.", RED)]], TY, t0=0.08, size=90)]),
        EndCard(3.24),
    ]


# =====================================================================
def frame_at(shots, t_global):
    t0 = 0.0
    for i, s in enumerate(shots):
        sp = 1.0 if isinstance(s, EndCard) else SPEED
        if t_global < t0 + s.dur / sp or i == len(shots) - 1:
            fr = BG.copy().convert("RGBA")
            t = min((t_global - t0) * sp, s.dur - 1e-6)
            if isinstance(s, EndCard):
                s.draw(fr, t)
            else:
                draw_shot(fr, s, t, punch=i > 0)
            return fr.convert("RGB")
        t0 += s.dur / sp


def total(shots):
    return sum(s.dur / (1.0 if isinstance(s, EndCard) else SPEED) for s in shots)


def render_video(shots, out_name):
    dur = total(shots)
    n = int(round(dur * FPS))
    out = os.path.join(OUTDIR, out_name)
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
           "-shortest", "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-profile:v", "high", "-level", "4.1", "-preset", "slow", "-crf", "17",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-g", str(FPS),
           "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame_at(shots, i / FPS).tobytes())
        if i % 90 == 0:
            print(f"  {out_name}: {i}/{n}", flush=True)
    p.stdin.close()
    p.wait()
    print("OK", out, f"{dur:.1f}s")


def render_cover():
    fr = BG.copy().convert("RGBA")
    # Couverture : la grille Instagram affiche le centre en 3:4 (y 240 → 1680) : tout y tient.
    x, y, w, h = 90, 1080, 900, 570
    img = kb_crop(photo("mapo_flatlay"), w, h, 1.05, 0, 0).convert("RGBA")
    img.putalpha(rounded_mask(w, h, 30))
    sh, pad = shadow(w, h, 30)
    fr.alpha_composite(sh, (x - pad, y - pad + 18))
    fr.alpha_composite(img, (x, y))
    lg = logo("red", 210)
    paste_alpha(fr, lg, W / 2, 255, anchor="ct")
    t = Title([[("De ", BROWN), ("Shanghai", RED)], "au Faubourg", "Saint-Denis"], 495, t0=-5, size=96, center=True)
    t.draw(fr, 1.0)
    f = font("monob", 40)
    s = "cuisine maison · Paris 10e"
    ImageDraw.Draw(fr).text((W / 2 - f.getlength(s) / 2, 1000), s, font=f, fill=BROWN)
    out = os.path.join(OUTDIR, "kai-reel-cover.jpg")
    fr.convert("RGB").save(out, quality=95)
    print("OK", out)


if __name__ == "__main__":
    BG = make_background()
    what = sys.argv[1]
    if what == "cover":
        render_cover()
        sys.exit()
    shots = timeline_v1() if what == "v1" else timeline_v15()
    if "--preview" in sys.argv:
        ts = [float(v) for v in sys.argv[sys.argv.index("--preview") + 1:]]
        for tt in ts:
            path = os.path.join(BUILD, f"preview_{what}_{tt:05.2f}.png")
            frame_at(shots, tt).save(path)
            print(path)
        sys.exit()
    render_video(shots, "kai-reel-v1.mp4" if what == "v1" else "kai-reel-15s.mp4")
