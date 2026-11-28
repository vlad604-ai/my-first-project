"""Extrait les déclinaisons du logo DOMOVA depuis la planche de charte en PNG transparents.

Le logo n'est pas redessiné : chaque pixel est décomposé en (couleur de fond + couleur du logo × alpha),
ce qui retire le fond sans toucher aux formes ni aux proportions.
Usage : python3 extract_logos.py <planche.png> <dossier_sortie>
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

H = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)

CREME, BDX, BDX_DARK = H("#F3E9DC"), H("#4A1420"), H("#2E0B14")
# Colonnes de la planche (400 px chacune) : fond + couleurs du logo
COLUMNS = {
    "bordeaux-sur-creme": (0, CREME, [H("#4A1420"), H("#AA8348")]),
    "creme-sur-bordeaux": (400, BDX, [H("#FEF5E7"), H("#C9A46A")]),
    "or-sur-bordeaux-fonce": (800, BDX_DARK, [H("#C9A46A")]),
    "noir-sur-creme": (1200, CREME, [H("#111111")]),
    "blanc-sur-bordeaux": (1600, BDX, [H("#FFFFFF")]),
}
# Bandes verticales des déclinaisons
ROWS = {
    "logo-vertical": (20, 195),
    "logo-horizontal-baseline": (280, 360),
    "logo-horizontal": (495, 575),
    "arche": (885, 1040),
}


def unmix(rgb, bg, fgs):
    """Retourne (couleur, alpha) en choisissant, par pixel, la couleur de logo qui explique le mieux le mélange."""
    best_a = np.zeros(rgb.shape[:2])
    best_c = np.zeros_like(rgb)
    best_err = np.full(rgb.shape[:2], np.inf)
    d = rgb - bg
    for fg in fgs:
        v = fg - bg
        a = np.clip((d @ v) / (v @ v), 0, 1)
        err = np.linalg.norm(d - a[..., None] * v, axis=-1)
        m = err < best_err
        best_err[m], best_a[m] = err[m], a[m]
        best_c[m] = fg
    best_a[best_a < 0.04] = 0
    return best_c, best_a


def main(sheet, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    img = np.asarray(Image.open(sheet).convert("RGB"), float)
    for cname, (x0, bg, fgs) in COLUMNS.items():
        for rname, (y0, y1) in ROWS.items():
            crop = img[y0:y1, x0 + 5:x0 + 395]
            col, a = unmix(crop, bg, fgs)
            ys, xs = np.nonzero(a > 0.08)
            if not len(ys):
                continue
            pad = 6
            sl = (slice(max(ys.min() - pad, 0), ys.max() + pad + 1),
                  slice(max(xs.min() - pad, 0), xs.max() + pad + 1))
            rgba = np.dstack([col[sl], a[sl] * 255]).round().astype(np.uint8)
            im = Image.fromarray(rgba, "RGBA")
            # Agrandissement 4x homothétique (proportions strictement conservées)
            im = im.resize((im.width * 4, im.height * 4), Image.LANCZOS)
            im.save(out / f"{rname}_{cname}.png")
            print(out / f"{rname}_{cname}.png", im.size)


if __name__ == "__main__":
    main(*sys.argv[1:3])
