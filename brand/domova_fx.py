"""Moteur de montage DOMOVA — vidéos verticales 1080x1920.

Briques réutilisables : caméra (Ken Burns sur photo), transitions signature
(révélation par l'arche, slider doré, filé, fondu zoom, flash crème), textes Jost,
étiquettes AVANT/PENDANT/APRÈS, puces de savoir-faire, écran final.
Les photos ne sont jamais déformées : uniquement recadrage + mise à l'échelle homothétique.
"""
from __future__ import annotations

import math
import subprocess
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Callable

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
BRAND = Path(__file__).resolve().parent
FONTS = BRAND / "fonts"
LOGOS = BRAND / "logos"


def hexc(s):
    return np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


BORDEAUX, BORDEAUX_DARK = hexc("#4A1420"), hexc("#2E0B14")
CREME, CHAMPAGNE, CHAMPAGNE_DARK = hexc("#F3E9DC"), hexc("#C9A46A"), hexc("#AA8348")
NOIR, BLANC_CASSE = hexc("#111111"), hexc("#FEF5E7")

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


# ---------------------------------------------------------------- easing
def clamp01(x):
    return min(max(x, 0.0), 1.0)


def ease_io(x):  # cubic in-out
    x = clamp01(x)
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp01(x)
    return x ** 3


def ease_out_expo(x):
    x = clamp01(x)
    return 1 if x >= 1 else 1 - 2 ** (-10 * x)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- images
def load_photo(path, sharpen=0.35):
    """Charge une photo en float32 RGB [0,1] avec un étalonnage DOMOVA léger (naturel, légèrement chaud)."""
    im = np.asarray(Image.open(path).convert("RGB"), np.float32) / 255
    # légère chaleur + contraste doux (courbe en S), noirs profonds sans écrasement
    im = im * np.array([1.015, 1.0, 0.975], np.float32)
    im = np.clip(im, 0, 1)
    s = im * im * (3 - 2 * im)  # smoothstep
    im = lerp(im, s, 0.18)
    if sharpen:
        blur = cv2.GaussianBlur(im, (0, 0), 1.2)
        im = np.clip(im + sharpen * (im - blur), 0, 1)
    return np.ascontiguousarray(im, dtype=np.float32)


def cam(img, cx, cy, h):
    """Recadrage 9:16 centré (cx, cy) de hauteur h (px source) -> image 1080x1920. Homothétique."""
    ih, iw = img.shape[:2]
    w = h * W / H
    # garde la caméra dans l'image (aucune bordure inventée)
    h = min(h, ih)
    w = h * W / H
    cx = min(max(cx, w / 2), iw - w / 2)
    cy = min(max(cy, h / 2), ih - h / 2)
    s = H / h
    M = np.float32([[s, 0, -(cx - w / 2) * s], [0, s, -(cy - h / 2) * s]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


@dataclass
class Shot:
    """Plan photo animé : caméra interpolée de k0 à k1 = (cx, cy, h)."""
    img: np.ndarray
    k0: tuple
    k1: tuple
    ease: Callable = ease_io
    kick: float = 0.0          # zoom « punch » au début du plan (TikTok)
    kick_dur: float = 0.28

    def frame(self, t, dur):
        p = self.ease(t / dur if dur > 0 else 1)
        cx, cy, h = (lerp(a, b, p) for a, b in zip(self.k0, self.k1))
        if self.kick:
            h *= 1 - self.kick * (1 - ease_out(t / self.kick_dur))
        return cam(self.img, cx, cy, h)


# ---------------------------------------------------------------- photo entière (format « fenêtre »)
WIN_W = W
WIN_H = round(W * 3 / 4)                  # 810 px pour une photo 4:3
WIN_Y = (H - WIN_H) // 2                  # 555 : fenêtre centrée verticalement
WIN_TOP, WIN_BOT = WIN_Y, WIN_Y + WIN_H   # zones texte : au-dessus (titres) et en dessous (puces)


def framed_background(img, dim=0.30, blur=38):
    """Fond plein écran : la même photo, agrandie, très floutée et assombrie (aucun détail inventé)."""
    ih, iw = img.shape[:2]
    s = H / ih
    small = cv2.resize(img, (int(iw * s / 4), int(H / 4)), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), blur / 4)
    big = cv2.resize(small, (int(iw * s), H), interpolation=cv2.INTER_CUBIC)
    x0 = (big.shape[1] - W) // 2
    bg = big[:, x0:x0 + W]
    grey = bg.mean(axis=2, keepdims=True)
    bg = lerp(grey, bg, 0.6) * dim
    return np.ascontiguousarray(bg, dtype=np.float32)


def cam_window(img, cx, cy, w):
    """Recadrage 4:3 (largeur w en px source) -> fenêtre 1080x810. w = largeur image = photo entière."""
    ih, iw = img.shape[:2]
    w = min(w, iw, ih * 4 / 3)
    h = w * 3 / 4
    cx = min(max(cx, w / 2), iw - w / 2)
    cy = min(max(cy, h / 2), ih - h / 2)
    s = WIN_W / w
    M = np.float32([[s, 0, -(cx - w / 2) * s], [0, s, -(cy - h / 2) * s]])
    return cv2.warpAffine(img, M, (WIN_W, WIN_H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


DECOR_WHITE = hexc("#FCFAF7")


@lru_cache(maxsize=2)
def framed_decor():
    """Décor DOMOVA autour de la photo : fond blanc chaud, grande arche au trait champagne
    (proportions du logo) qui encadre la vidéo, logo en haut, baseline en bas."""
    f = np.empty((H, W, 3), np.float32)
    f[:] = DECOR_WHITE
    # grande arche (double filet comme le logo) + ligne de base
    r, cx = 452, W / 2
    yc, yb = 590, 1722
    d_top = np.sqrt((XX - cx) ** 2 + (YY - yc) ** 2) - r
    d_body = np.abs(XX - cx) - r
    sd = np.where(YY < yc, d_top, d_body)
    sd = np.where(YY > yb, 1e3, sd)
    outer = np.clip(1.6 - np.abs(sd), 0, 1)
    inner = np.clip(0.9 - np.abs(sd + 13), 0, 1)
    base = ((np.abs(YY - yb - 2) < 1.6) & (np.abs(XX - cx) < r + 60)).astype(np.float32)
    lines = np.maximum(np.maximum(outer * 0.55, inner * 0.38), base * 0.55)[..., None]
    f = f * (1 - lines) + CHAMPAGNE_DARK * lines
    # logo officiel (homothétique) en haut, dans l'arche
    paste(f, logo_layer("logo-horizontal_bordeaux-sur-creme", 330), W / 2, 250)
    # baseline en bas, au-dessus de la ligne de base de l'arche
    paste(f, text_layer("CONSTRUCTION  ·  RÉNOVATION  ·  AMÉNAGEMENT", 22, "Medium", "#AA8348", 0.28, 0), W / 2, yb - 52)
    # rappel réseaux (Instagram · TikTok · WhatsApp)
    paste(f, socials_layer("#4A1420", SOCIAL_HANDLE, 34), W / 2, yb - 128)
    return f


def restore_decor(f):
    """Remet le décor hors de la fenêtre photo (les transitions ne touchent que la photo) + filets champagne."""
    d = framed_decor()
    f[:WIN_TOP] = d[:WIN_TOP]
    f[WIN_BOT:] = d[WIN_BOT:]
    for y in (WIN_TOP, WIN_BOT - 2):
        f[y:y + 2] = lerp(f[y:y + 2], CHAMPAGNE_DARK, 0.8)
    return f



@dataclass
class FramedShot:
    """Photo montrée en entier (ou presque) dans une fenêtre pleine largeur, sur fond flou de la même photo.
    k0/k1 = (cx, cy, largeur source)."""
    img: np.ndarray
    k0: tuple
    k1: tuple
    ease: Callable = ease_io
    kick: float = 0.0
    kick_dur: float = 0.28
    hairline: bool = True

    def frame(self, t, dur):
        f = framed_decor().copy()
        p = self.ease(t / dur if dur > 0 else 1)
        cx, cy, w = (lerp(a, b, p) for a, b in zip(self.k0, self.k1))
        if self.kick:
            w *= 1 - self.kick * (1 - ease_out(t / self.kick_dur))
        f[WIN_TOP:WIN_BOT] = cam_window(self.img, cx, cy, w)
        return restore_decor(f)


@dataclass
class Clip:
    start: float
    end: float
    render: Callable  # render(t_local, dur) -> frame
    overlays: list = field(default_factory=list)  # callables(frame, t_global) -> frame
    framed: bool = False

    @property
    def dur(self):
        return self.end - self.start


def shot_clip(start, end, shot: Shot, overlays=()):
    return Clip(start, end, shot.frame, list(overlays), framed=isinstance(shot, FramedShot))


# ---------------------------------------------------------------- transitions
def tr_dissolve_zoom(a, b, p):
    p2 = ease_io(p)
    za = 1 + 0.06 * p2
    zb = 1.06 - 0.06 * p2
    return lerp(zoom(a, za), zoom(b, zb), p2)


def zoom(f, z):
    if abs(z - 1) < 1e-4:
        return f
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def tr_dip(color):
    def f(a, b, p):
        c = np.empty_like(a)
        c[:] = color
        if p < .5:
            return lerp(a, c, ease_io(p * 2))
        return lerp(c, b, ease_io(p * 2 - 1))
    return f


def tr_whip(a, b, p, direction=-1):
    """Filé horizontal : A part, B arrive, flou de mouvement proportionnel à la vitesse."""
    e = ease_io(p)
    v = math.sin(math.pi * clamp01(p))
    k = int(1 + 140 * v) | 1
    off = e * W * direction
    out = np.empty_like(a)
    Ma = np.float32([[1, 0, off], [0, 1, 0]])
    Mb = np.float32([[1, 0, off - direction * W], [0, 1, 0]])
    wa = cv2.warpAffine(a, Ma, (W, H), borderMode=cv2.BORDER_CONSTANT)
    wb = cv2.warpAffine(b, Mb, (W, H), borderMode=cv2.BORDER_CONSTANT)
    out = wa + wb
    if k > 1:
        out = cv2.blur(out, (k, 1))
    return out


def _gold_line_layer(x, width=5, glow=18):
    d = np.abs(XX[0] - x)
    core = np.clip(1 - (d - width / 2), 0, 1)
    g = np.exp(-(d / glow) ** 2) * 0.35
    return np.maximum(core, g)  # (W,)


def tr_slider(a, b, p, hold=None, handle=True, labels=True):
    """Slider avant/après doré : la ligne balaie de gauche à droite, B (après) à gauche."""
    if hold is not None:  # p -> position avec pause au centre
        p = hold(p)
    x = lerp(-10, W + 10, p)
    m = np.clip((x - XX[0]), 0, 1)[None, :, None]  # 1 à gauche de la ligne
    out = b * m + a * (1 - m)
    line = _gold_line_layer(x)[None, :, None]
    out = out * (1 - line) + CHAMPAGNE * line
    if handle and 0.02 < p < 0.98:
        out = _draw_handle(out, x, H * 0.5)
    return out


def _draw_handle(f, x, y, r=40):
    d = np.sqrt((XX - x) ** 2 + (YY - y) ** 2)
    ring = np.clip(1 - np.abs(d - r) / 2.5, 0, 1)[..., None]
    disc = np.clip(r - d, 0, 1)[..., None]
    f = f * (1 - disc * 0.55) + NOIR * disc * 0.55
    f = f * (1 - ring) + CHAMPAGNE * ring
    # chevrons ‹ ›
    for sgn in (-1, 1):
        cx = x + sgn * 13
        tri = (np.abs(YY - y) <= 9) & (sgn * (XX - cx) >= -1) & (sgn * (XX - cx) <= 8 - np.abs(YY - y) * 0.85)
        f[tri] = BLANC_CASSE
    return f


def arch_sd(cx, cy_center, r):
    """Distance signée à une arche aux proportions du logo DOMOVA (largeur 2r, hauteur ≈ 2.48r)."""
    yc = cy_center - 0.24 * r
    yb = yc + 1.48 * r
    d_top = np.sqrt((XX - cx) ** 2 + (YY - yc) ** 2) - r
    d_body = np.maximum(np.abs(XX - cx) - r, YY - yb)
    return np.where(YY < yc, d_top, d_body), yb


def tr_arch(a, b, p, cy=960):
    """Signature DOMOVA : le résultat apparaît à travers l'arche qui s'agrandit jusqu'à remplir l'écran."""
    if p < 0.42:
        r = lerp(2, 270, ease_out(p / 0.42))
    else:
        r = lerp(270, 1250, ease_in((p - 0.42) / 0.58))
    sd, yb = arch_sd(W / 2, cy, r)
    m = np.clip(0.5 - sd, 0, 1)[..., None]
    bz = zoom(b, lerp(1.18, 1.0, ease_out(p)))
    az = zoom(a, lerp(1.0, 1.08, ease_io(p)))
    az = az * (1 - 0.28 * ease_io(min(p * 1.6, 1)))
    out = bz * m + az * (1 - m)
    lo = 1 - ease_io((p - 0.72) / 0.28)  # opacité des filets
    if lo > 0:
        s = max(1.0, r / 270)
        outer = np.clip(1 - np.abs(sd) / (2.4 * s ** .3), 0, 1)
        inner = np.clip(1 - np.abs(sd + 14 * s) / (1.1 * s ** .3), 0, 1)
        lines = np.maximum(outer, inner * 0.9)[..., None] * lo
        out = out * (1 - lines) + CHAMPAGNE * lines
        # ligne de base du logo
        if yb < H:
            base = ((np.abs(YY - yb - 3) < 2.5) & (np.abs(XX - W / 2) < r * 1.32))[..., None] * lo
            out = out * (1 - base) + CHAMPAGNE * base
    return out


def tr_flash(a, b, p, color=None):
    """Coupe franche + flash crème qui retombe (TikTok)."""
    color = CREME if color is None else color
    if p < 0.12:
        return lerp(a, color, p / 0.12 * 0.85)
    k = 0.85 * (1 - ease_out((p - 0.12) / 0.88))
    return lerp(b, color, k)


@dataclass
class Transition:
    start: float
    end: float
    fn: Callable

    @property
    def dur(self):
        return self.end - self.start


# ---------------------------------------------------------------- text
@lru_cache(maxsize=256)
def text_layer(text, size=64, weight="Regular", color="#FEF5E7", tracking=0.0, shadow=0.8, max_w=900):
    """Rend un texte en RGBA (float32, prémultiplié) avec ombre douce. tracking en em."""
    font = ImageFont.truetype(str(FONTS / f"Jost-{weight}.ttf"), size)
    lines = text.split("\n")
    sp = tracking * size

    def line_w(s):
        return sum(font.getlength(c) for c in s) + sp * max(len(s) - 1, 0)
    lw = [line_w(s) for s in lines]
    lh = int(size * 1.28)
    pad = int(size * 0.8)
    cw, ch = int(max(lw)) + 2 * pad, lh * len(lines) + 2 * pad
    txt = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(txt)
    for i, s in enumerate(lines):
        x = pad + (max(lw) - lw[i]) / 2
        y = pad + i * lh
        for c in s:
            d.text((x, y), c, font=font, fill=255)
            x += font.getlength(c) + sp
    a = np.asarray(txt, np.float32) / 255
    rgb = hexc(color)
    out = np.zeros((ch, cw, 4), np.float32)
    if shadow:
        sh = np.asarray(txt.filter(ImageFilter.GaussianBlur(size * 0.16)), np.float32) / 255
        sh = np.clip(sh * 1.6, 0, 1)
        sh = np.roll(sh, int(size * 0.05), axis=0) * shadow
        out[..., 3] = sh
        out[..., :3] = 0
    out[..., :3] = out[..., :3] * (1 - a[..., None]) + rgb * a[..., None]
    out[..., 3] = a + out[..., 3] * (1 - a)
    return out


def paste(f, layer, cx, cy, opacity=1.0):
    """Colle un calque RGBA prémultiplié centré en (cx, cy)."""
    if opacity <= 0:
        return f
    lh, lw = layer.shape[:2]
    x0, y0 = int(round(cx - lw / 2)), int(round(cy - lh / 2))
    x1, y1 = x0 + lw, y0 + lh
    sx0, sy0 = max(0, -x0), max(0, -y0)
    x0c, y0c, x1c, y1c = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1c <= x0c or y1c <= y0c:
        return f
    L = layer[sy0:sy0 + (y1c - y0c), sx0:sx0 + (x1c - x0c)]
    a = L[..., 3:4] * opacity
    region = f[y0c:y1c, x0c:x1c]
    f[y0c:y1c, x0c:x1c] = region * (1 - a) + L[..., :3] * opacity
    return f


def anim_in_out(t, t0, t1, fin=0.45, fout=0.30):
    """Opacité et décalage vertical (montée douce) d'un élément visible de t0 à t1."""
    if t < t0 or t > t1:
        return 0.0, 0.0
    pin = ease_out((t - t0) / fin)
    pout = 1 - ease_io((t - (t1 - fout)) / fout) if t > t1 - fout else 1
    return pin * pout, (1 - pin) * 14


def ov_text(text, t0, t1, y=420, size=66, weight="Regular", color="#FEF5E7", tracking=0.0, x=W / 2, shadow=0.8):
    layer = text_layer(text, size, weight, color, tracking, shadow)

    def f(frame, t):
        o, dy = anim_in_out(t, t0, t1)
        return paste(frame, layer, x, y + dy, o)
    return f


def ov_label(word, t0, t1, x=90, y=268, color="#FEF5E7", shadow=0.6):
    """Étiquette AVANT / PENDANT / APRÈS : point champagne + capitales espacées."""
    layer = text_layer(word, 30, "Medium", color, 0.32, shadow)

    def f(frame, t):
        o, dy = anim_in_out(t, t0, t1)
        if o <= 0:
            return frame
        lh, lw = layer.shape[:2]
        pad = int(30 * 0.8)
        paste(frame, layer, x + 26 + lw / 2 - pad, y + dy, o)
        d = np.sqrt((XX[y - 20:y + 20, x - 20:x + 20] - x) ** 2 + (YY[y - 20:y + 20, x - 20:x + 20] - (y + dy - 1)) ** 2)
        dot = np.clip(7.5 - d, 0, 1)[..., None] * o
        reg = frame[y - 20:y + 20, x - 20:x + 20]
        frame[y - 20:y + 20, x - 20:x + 20] = reg * (1 - dot) + CHAMPAGNE * dot
        return frame
    return f


def ov_chip(text, t0, t1, y=1380, size=46, bg=None, alpha=0.62):
    """Puce savoir-faire (version commerciale) : fond noir translucide, barre champagne à gauche."""
    tl = text_layer(text, size, "Medium", "#FEF5E7", 0.04, 0)
    pad = int(size * 0.8)
    tw = tl.shape[1] - 2 * pad
    bw, bh = tw + 76, int(size * 1.9)

    def f(frame, t):
        o, dy = anim_in_out(t, t0, t1)
        if o <= 0:
            return frame
        p = ease_out((t - t0) / 0.5)
        x0 = int(W / 2 - bw / 2)
        yy = int(y + dy - bh / 2)
        reveal = int(bw * p)
        reg = frame[yy:yy + bh, x0:x0 + reveal]
        bgc = NOIR if bg is None else bg
        frame[yy:yy + bh, x0:x0 + reveal] = reg * (1 - alpha * o) + bgc * alpha * o
        bar = frame[yy:yy + bh, x0:x0 + 6]
        frame[yy:yy + bh, x0:x0 + 6] = bar * (1 - o) + CHAMPAGNE * o
        paste(frame, tl, x0 + 40 + tw / 2 + 3, yy + bh / 2 + 1, o * p)
        return frame
    return f


TOP_GRAD = (0.30 * np.clip(1 - YY[:, :1] / 860, 0, 1) ** 1.7)[..., None].astype(np.float32)  # (H,1,1)
BOT_GRAD = (0.22 * np.clip((YY[:, :1] - 1250) / 670, 0, 1) ** 1.5)[..., None].astype(np.float32)
VIGN = (1 - 0.10 * (((XX - W / 2) / (W / 2)) ** 2 + ((YY - H / 2) / (H / 2)) ** 2) / 2)[..., None].astype(np.float32)


def ov_grade(frame, t):
    """Dégradé haut (lisibilité du texte sur murs blancs) + vignettage doux."""
    frame *= VIGN
    frame *= (1 - TOP_GRAD)
    frame *= (1 - BOT_GRAD)
    return frame


# ---------------------------------------------------------------- end card
@lru_cache(maxsize=8)
def logo_layer(name, width):
    im = Image.open(LOGOS / f"{name}.png")
    h = round(im.height * width / im.width)  # homothétique
    im = im.resize((width, h), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    out = a.copy()
    out[..., :3] = a[..., :3] * a[..., 3:4]
    return out


SOCIAL_HANDLE = "@domova.btp"  # confirmé : WhatsApp, Instagram, TikTok


@lru_cache(maxsize=8)
def socials_layer(color="#4A1420", handle=SOCIAL_HANDLE, icon=46):
    """Rangée d'icônes monochromes (Instagram, TikTok, WhatsApp) + identifiant, en RGBA prémultiplié."""
    k = 4  # sur-échantillonnage pour des traits nets
    s = icon * k
    lw = int(3.4 * k)
    gap = int(22 * k)
    font = ImageFont.truetype(str(FONTS / "Jost-Medium.ttf"), 38 * k)
    tw = int(font.getlength(handle) + 0.04 * 38 * k * len(handle))
    Wd = 3 * s + 2 * gap + int(30 * k) + tw
    Hd = int(s * 1.3)
    m = Image.new("L", (Wd, Hd), 0)
    d = ImageDraw.Draw(m)
    y0 = (Hd - s) // 2
    # Instagram : carré arrondi + objectif + point
    x = 0
    d.rounded_rectangle([x + lw, y0 + lw, x + s - lw, y0 + s - lw], radius=int(s * 0.28), outline=255, width=lw)
    r = s * 0.22
    d.ellipse([x + s / 2 - r, y0 + s / 2 - r, x + s / 2 + r, y0 + s / 2 + r], outline=255, width=lw)
    d.ellipse([x + s * 0.72, y0 + s * 0.2, x + s * 0.8, y0 + s * 0.28], fill=255)
    # TikTok : note stylisée (tige, crochet, rond)
    x = s + gap
    cx, cy, rr = x + s * 0.36, y0 + s * 0.72, s * 0.17
    d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=255, width=lw)
    stem = cx + rr - lw / 2
    d.line([(stem, cy), (stem, y0 + s * 0.08)], fill=255, width=lw)
    d.arc([stem - s * 0.02, y0 + s * 0.08 - s * 0.22, stem + s * 0.42, y0 + s * 0.08 + s * 0.22], 90, 180, fill=255, width=lw)
    # WhatsApp : bulle ronde + queue + combiné
    x = 2 * (s + gap)
    d.ellipse([x + lw, y0 + lw, x + s - lw, y0 + s - lw], outline=255, width=lw)
    d.polygon([(x + s * 0.10, y0 + s * 0.95), (x + s * 0.18, y0 + s * 0.66), (x + s * 0.36, y0 + s * 0.84)], fill=255)
    d.arc([x + s * 0.30, y0 + s * 0.28, x + s * 0.72, y0 + s * 0.70], 100, 260, fill=255, width=int(lw * 1.5))
    d.ellipse([x + s * 0.30, y0 + s * 0.28, x + s * 0.42, y0 + s * 0.40], fill=255)
    d.ellipse([x + s * 0.58, y0 + s * 0.58, x + s * 0.70, y0 + s * 0.70], fill=255)
    # identifiant
    x = 3 * s + 2 * gap + int(30 * k)
    sp = 0.04 * 38 * k
    for ch in handle:
        d.text((x, Hd / 2), ch, font=font, fill=255, anchor="lm")
        x += font.getlength(ch) + sp
    m = m.resize((Wd // k, Hd // k), Image.LANCZOS)
    a = np.asarray(m, np.float32)[..., None] / 255
    rgb = hexc(color)
    return np.concatenate([rgb * a, a], axis=2).astype(np.float32)


def ov_socials(t0, t1, y=1500, color="#FEF5E7"):
    """Rappel @domova.btp sur une image (pastille noire translucide)."""
    L = socials_layer(color, SOCIAL_HANDLE, 40)

    def f(frame, t):
        o, dy = anim_in_out(t, t0, t1)
        if o <= 0:
            return frame
        h, w = L.shape[:2]
        x0, yy = int(W / 2 - w / 2 - 28), int(y + dy - h / 2 - 10)
        reg = frame[yy:yy + h + 20, x0:x0 + w + 56]
        frame[yy:yy + h + 20, x0:x0 + w + 56] = reg * (1 - 0.55 * o) + NOIR * 0.55 * o
        return paste(frame, L, W / 2, y + dy, o)
    return f


def endcard(bg="creme", lines=("De l'idée à la réalisation.",), cta="DEMANDEZ VOTRE DEVIS", extra=None,
            socials=True):
    """Écran final DOMOVA animé (logo officiel non déformé, filet champagne, phrase, CTA)."""
    if bg == "creme":
        bgc, logo, txt, gold = CREME, "logo-vertical_bordeaux-sur-creme", "#4A1420", CHAMPAGNE_DARK
        goldhex = "#AA8348"
    else:
        bgc, logo, txt, gold = BORDEAUX, "logo-vertical_creme-sur-bordeaux", "#FEF5E7", CHAMPAGNE
        goldhex = "#C9A46A"
    L = logo_layer(logo, 720)
    ly = 820
    line_y = ly + L.shape[0] // 2 + 70

    def render(t, dur):
        f = np.empty((H, W, 3), np.float32)
        f[:] = bgc
        o = ease_out(t / 0.7)
        sc = lerp(0.965, 1.0, ease_out(t / 1.2))
        Ls = cv2.resize(L, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA) if sc < 1 else L
        paste(f, Ls, W / 2, ly, o)
        lp = ease_io((t - 0.35) / 0.55)
        if lp > 0:
            half = 120 * lp
            f[line_y - 1:line_y + 2, int(W / 2 - half):int(W / 2 + half)] = gold
        y = line_y + 80
        for i, s in enumerate(lines):
            oo, dy = anim_in_out(t, 0.6 + i * 0.15, dur + 1)
            paste(f, text_layer(s, 46, "Regular", txt, 0.0, 0), W / 2, y + dy, oo)
            y += 66
        if cta:
            oo, dy = anim_in_out(t, 0.95, dur + 1)
            paste(f, text_layer(cta, 34, "Medium", goldhex, 0.3, 0), W / 2, y + 26 + dy, oo)
            y += 90
        if extra:
            oo, dy = anim_in_out(t, 1.15, dur + 1)
            paste(f, text_layer(extra, 32, "Regular", txt, 0.06, 0), W / 2, y + 16 + dy, oo)
            y += 60
        if socials:
            oo, dy = anim_in_out(t, 1.3, dur + 1)
            paste(f, socials_layer(txt), W / 2, y + 60 + dy, oo)
        return f
    return render


# ---------------------------------------------------------------- render
def render_timeline(clips, transitions, duration, out_path, audio_path=None, preview_times=None, preview_dir=None):
    def frame_at(t):
        active = [c for c in clips if c.start <= t < c.end]
        tr = next((x for x in transitions if x.start <= t < x.end), None)

        def rc(c):
            f = c.render(t - c.start, c.dur).astype(np.float32, copy=True)
            if c.overlays and c.overlays[0] is ov_grade:
                f = ov_grade(f, t)
            return f

        def with_ov(c, f):
            for o in c.overlays:
                if o is not ov_grade:
                    f = o(f, t)
            return f

        if tr and len(active) >= 2:
            a, b = active[0], active[-1]
            fa, fb = rc(a), rc(b)
            p = (t - tr.start) / tr.dur
            f = tr.fn(fa, fb, p)
            if a.framed and b.framed:
                f = restore_decor(f)
            f = with_ov(a, f) if p < 0.5 else with_ov(b, f)
            return f
        c = active[-1]
        return with_ov(c, rc(c))

    if preview_times:
        Path(preview_dir).mkdir(parents=True, exist_ok=True)
        for t in preview_times:
            f = frame_at(t)
            Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)).save(Path(preview_dir) / f"t{t:05.2f}.jpg", quality=88)
        return

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if audio_path == "silent":  # piste muette (compatibilité apps), musique ajoutée par le client
        cmd += ["-f", "lavfi", "-t", str(duration), "-i", "anullsrc=r=44100:cl=stereo"]
    elif audio_path:
        cmd += ["-i", str(audio_path)]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-r", str(FPS), "-movflags", "+faststart"]
    if audio_path:
        cmd += ["-c:a", "aac", "-b:a", "128k" if audio_path == "silent" else "192k", "-shortest"]
    cmd += [str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(duration * FPS))
    rng = np.random.default_rng(7)
    for i in range(n):
        f = frame_at(i / FPS)
        f = f + rng.normal(0, 0.006, (H, W, 1)).astype(np.float32)  # grain très léger (anti-banding)
        proc.stdin.write((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    return out_path
