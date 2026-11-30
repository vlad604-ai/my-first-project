"""Prépare les photos pour le montage.
- Détourage IA (rembg / BiRefNet) des photos de moto entière -> PNG transparent
- Floutage des plaques d'immatriculation, étalonnage sombre des plans de détail.
Usage : python3 tools/prepare_images.py
Pour utiliser VOS photos : remplacez les fichiers de assets/source/ (mêmes noms) ou
modifiez la table JOBS ci-dessous, puis relancez ce script.
Modèle : ~/.u2net/birefnet-general.onnx (téléchargé automatiquement par rembg,
ou depuis https://github.com/danielgatis/rembg/releases)."""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC, DST = ROOT / "assets/source", ROOT / "public/photos"
DST.mkdir(parents=True, exist_ok=True)

# nom de sortie : (fichier source, détourage ?, zones à flouter [polygones en px])
JOBS = {
    "bike_front34": ("commons_cb1000r_front34_gold.jpg", True, []),
    "bike_side34": ("commons_cb1000r_side34_gold.jpg", True, []),
    "bike_side": ("commons_cb1000r_side_red.jpg", True, []),
    "detail_tail": ("commons_cb1000r_tail_red.jpg", True,
                    [[(985, 470), (1185, 410), (1250, 760), (1110, 815), (965, 590)]]),
    "detail_wheel": ("commons_cb1000r_wheel.jpg", True, []),
}

def blur_zones(im, zones):
    for poly in zones:
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).polygon(poly, fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(6))
        im = Image.composite(im.filter(ImageFilter.GaussianBlur(28)), im, mask)
    return im

def grade_detail(im):
    """Étalonnage 'studio sombre' : contraste fort, noirs denses, vignette."""
    lut = [int(255 * (i / 255) ** 1.9) for i in range(256)]  # écrase les gris moyens (sol) vers le noir
    im = im.point(lut * 3)
    im = ImageEnhance.Contrast(im).enhance(1.15)
    im = ImageEnhance.Color(im).enhance(1.1)
    w, h = im.size
    vig = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vig).ellipse((-w * 0.15, -h * 0.2, w * 1.15, h * 1.2), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(min(w, h) / 5))
    return Image.composite(im, Image.new("RGB", im.size, (4, 6, 5)), vig)

session = None
only = set(sys.argv[1:])
for name, (src, cut, zones) in JOBS.items():
    if only and name not in only:
        continue
    im = Image.open(SRC / src).convert("RGB")
    im = blur_zones(im, zones)
    if cut:
        from rembg import remove, new_session
        session = session or new_session("birefnet-general")
        out = remove(im, session=session)
        bbox = out.getbbox()
        out = out.crop(bbox)
        out.save(DST / f"{name}.png", optimize=True)
    else:
        grade_detail(im).save(DST / f"{name}.jpg", quality=92)
    print("ok", name)
