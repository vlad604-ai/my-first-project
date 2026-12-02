"""Prépare la matière du Reel Kaï :
- efface les pastilles Instagram (« 1/4 », icônes son/carrousel) incrustées dans les photos,
- retire les textes magenta hors charte (recadrage),
- vectorise proprement le logo à partir de l'avatar (masque lissé, recoloré aux couleurs de la marque).
Sortie : reel/build/clean/*.png et reel/build/logo_*.png
"""
import os
import cv2
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "..", "assets", "photos")
OUT = os.path.join(ROOT, "build", "clean")
os.makedirs(OUT, exist_ok=True)

# zones à effacer (x0, y0, x1, y1) en pixels de la photo recadrée ; crop = (x0,y0,x1,y1) final
BADGE_TR = (1040, 30, 1180, 125)        # pastille « n/N » en haut à droite (photos pleine largeur)
MUTE_BR = (1070, 1470, 1180, 1575)      # icône son en bas à droite
JOBS = {
    "morilles_main": dict(erase=[BADGE_TR]),
    "ravioli_farce": dict(erase=[(440, 30, 575, 125)]),
    "ravioli_pliage": dict(),
    "ravioli_plateau": dict(),
    "ravioli_morilles": dict(),
    "facade": dict(),
    "porte_saint_denis": dict(erase=[(315, 16, 390, 84)]),
    "mapo_ingredients": dict(erase=[BADGE_TR, MUTE_BR]),
    "mapo_wok": dict(erase=[BADGE_TR, MUTE_BR]),
    "mapo_flatlay": dict(erase=[BADGE_TR], crop=(0, 0, 1206, 1300)),   # retire « Mapo Dofu » magenta
    "canard_laque": dict(erase=[(318, 16, 384, 82)], crop=(0, 0, 394, 425)),   # retire la légende incrustée
    "poulet_grille": dict(crop=(0, 0, 1206, 1430)),                     # retire la légende magenta
    "nouilles_froides": dict(erase=[BADGE_TR]),
    "cold_brew_tea": dict(erase=[(315, 16, 382, 80)]),
    "salle": dict(),
    "bento_nouilles": dict(),
    "bento_mapo": dict(erase=[(1035, 32, 1165, 125)]),
    "bento_boeuf": dict(erase=[(1035, 32, 1165, 125)]),
}

for name, job in JOBS.items():
    img = cv2.imread(os.path.join(SRC, name + ".jpg"))
    if job.get("erase"):
        mask = np.zeros(img.shape[:2], np.uint8)
        for x0, y0, x1, y1 in job["erase"]:
            cv2.rectangle(mask, (x0, y0), (x1, y1), 255, -1)
        img = cv2.inpaint(img, mask, 9, cv2.INPAINT_TELEA)
    if job.get("crop"):
        x0, y0, x1, y1 = job["crop"]
        img = img[y0:y1, x0:x1]
    cv2.imwrite(os.path.join(OUT, name + ".png"), img)
    print("ok", name, img.shape[1], "x", img.shape[0])

# ---------- logo ----------
av = Image.open(os.path.join(SRC, "logo_profil.jpg")).convert("RGB")
a = np.asarray(av).astype(np.int16)
red = ((a[..., 0] - a[..., 1]) > 45) & ((a[..., 0] - a[..., 2]) > 40)
m = Image.fromarray((red * 255).astype(np.uint8))
# on garde le carré utile du lettrage
bbox = m.getbbox()
m = m.crop((bbox[0] - 2, bbox[1] - 2, bbox[2] + 2, bbox[3] + 2))
S = 8
m = m.resize((m.width * S, m.height * S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(S * 1.7))
m = m.point(lambda v: 255 if v > 122 else 0).filter(ImageFilter.GaussianBlur(1.6))
for nm, col in {"red": (162, 62, 65), "cream": (244, 237, 212), "brown": (91, 51, 24)}.items():
    lay = Image.new("RGBA", m.size, col + (0,))
    lay.putalpha(m)
    lay.save(os.path.join(ROOT, "build", f"logo_{nm}.png"))
print("logo", m.size)
