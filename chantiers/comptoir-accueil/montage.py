"""Chantier « Comptoir d'accueil sur mesure » — 3 versions DOMOVA (A cinématique, B TikTok, C commerciale).

Usage : python3 montage.py [A|B|C|B2|C2 ...] [--preview]
V2 = version retenue : photos montrées en entier, export sans musique (ajoutée par le client).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "brand"))

import domova_audio as au  # noqa: E402
from domova_fx import (CREME, BORDEAUX, restore_decor, Clip, Shot, FramedShot, WIN_TOP, WIN_BOT, Transition, W, H, cam, ease_io, ease_out, endcard, ov_chip,  # noqa: E402
                       ov_grade, ov_label, ov_text, load_photo, render_timeline, shot_clip, tr_arch, tr_dip,
                       tr_dissolve_zoom, tr_flash, tr_slider, tr_whip, text_layer, paste, anim_in_out)

SRC = HERE / "sources"
OUT = HERE / "exports"
OUT.mkdir(exist_ok=True)

IMG1 = load_photo(SRC / "1_avant.jpg")      # 2576x1932 : ossature métallique, pose des moulures
IMG2 = load_photo(SRC / "2_pendant.jpg")    # 2576x1932 : moulures posées, comptoir en plaque + plan
IMG3 = load_photo(SRC / "3_apres.jpg")      # 1600x1200 : résultat — moulures peintes, tasseaux bois, LED


# Calage pendant/après (même échelle, prises électriques superposées, aucune déformation)
def map23(cx3, cy3, h3):
    s = 0.976
    x2 = ((cx3 - 875) * s + 970) * 1.288
    y2 = ((cy3 - 490) * s + 817) * 1.288
    return (x2, y2, h3 * s * 1.288)


A3 = (860, 595, 1170)              # cadrage « après » de référence
A3_PUSH = (860, 600, 1060)
A2 = map23(*A3)
A2_PUSH_FROM = (A2[0] + 60, A2[1] - 20, A2[2] * 1.06)

# Plans de détail (coordonnées source)
D_LED = ((640, 800, 640), (820, 800, 600))
D_CURVE = ((1100, 820, 660), (1080, 830, 600))
D_SHELF = ((1300, 400, 700), (1300, 430, 640))
D_MOUL = ((640, 380, 700), (660, 390, 640))
I1_WIDE = ((1080, 966, 1932), (1450, 966, 1800))
I1_LASER = (1470, 1560, 820)
I1_BACK = (990, 1150, 920)
I2_WIDE = ((1180, 966, 1932), (1236, 966, 1820))


def G(*ovs):
    return [ov_grade, *ovs]


# ================================================================== VERSION A
def version_a():
    D = 20.0
    clips = [
        shot_clip(0.0, 5.2, Shot(IMG1, *I1_WIDE), G(ov_label("AVANT", 0.5, 4.6),
                  ov_text("Tout commence\npar la structure.", 0.6, 4.5, y=440))),
        shot_clip(4.4, 10.8, Shot(IMG2, A2_PUSH_FROM, A2), G(ov_label("PENDANT", 5.4, 9.1),
                  ov_text("Puis les détails\nprennent forme.", 5.6, 9.0, y=440))),
        shot_clip(9.2, 14.0, Shot(IMG3, A3, A3_PUSH), G(ov_label("APRÈS", 10.8, 13.5),
                  ov_text("Un accueil\nsur mesure.", 11.0, 13.5, y=440))),
        shot_clip(13.4, 16.0, Shot(IMG3, *D_LED), G(ov_text("Chaque détail compte.", 13.9, 15.7, y=440))),
        shot_clip(15.4, 18.0, Shot(IMG3, *D_SHELF), G(ov_text("Chaque finition aussi.", 15.9, 17.6, y=440))),
        Clip(17.4, D, endcard("creme", ("De l'idée à la réalisation.",), "DEMANDEZ VOTRE DEVIS")),
    ]
    trs = [Transition(4.4, 5.2, tr_dissolve_zoom), Transition(9.2, 10.8, tr_arch),
           Transition(13.4, 14.0, tr_dissolve_zoom), Transition(15.4, 16.0, tr_dissolve_zoom),
           Transition(17.4, 18.0, tr_dip(CREME))]
    return D, clips, trs


def audio_a(path):
    D = 20.0
    m = au.Mix(D)
    bar = 60 / 72 * 4
    prog = [["B2", "D4", "F#4", "A4", "C#5"], ["G2", "B3", "D4", "F#4", "A4"], ["E2", "G3", "B3", "D4", "F#4"],
            ["D2", "F#3", "A3", "C#4", "E4"], ["G2", "B3", "D4", "F#4", "A4"], ["D2", "A3", "D4", "F#4", "E5"]]
    for i, ch in enumerate(prog):
        t0 = i * bar
        after = t0 >= 10.0 - 1e-6
        fr = [au.hz(n) for n in ch[1:]]
        m.add(au.pad(fr, bar if i < 5 else 3.4, cutoff=2600 if after else 1300, vel=0.22), t0, 0.9, 0, 0.5)
        if after:
            m.add(au.sub(au.hz(ch[0]), bar, 0.5), t0, 0.8, 0, 0)
        # arpège piano (croches), plus dense après la révélation
        notes = ch[1:] + [ch[2][:-1] + str(int(ch[2][-1]) + 1)]
        step = bar / 8
        for k in range(8):
            if not after and k % 2:
                continue
            if i == 5 and k > 4:
                break
            n = notes[(k * 2 + i) % len(notes)]
            n = n[:-1] + str(int(n[-1]) + 1)
            m.add(au.piano(au.hz(n), 2.5, 0.42 if after else 0.32), t0 + k * step, 0.8, (-0.3 if k % 2 else 0.3), 0.45)
    # effets
    m.add(au.whoosh(0.9, vel=0.35), 4.35, 0.8, -0.2, 0.3)
    m.add(au.riser(1.5, 0.35), 8.4, 0.8, 0, 0.4)
    m.add(au.whoosh(1.2, 180, 3500, 0.45), 9.2, 0.9, 0.2, 0.3)
    m.add(au.impact(0.8), 9.95, 0.9, 0, 0.35)
    m.add(au.chime(au.hz("F#6"), 0.35), 9.95, 0.8, 0.2, 0.6)
    m.add(au.whoosh(0.7, vel=0.25), 13.35, 0.8, 0.3, 0.3)
    m.add(au.whoosh(0.7, vel=0.25), 15.35, 0.8, -0.3, 0.3)
    m.add(au.chime(au.hz("D6"), 0.4), 18.0, 0.9, 0, 0.7)
    m.add(au.chime(au.hz("A6"), 0.25), 18.12, 0.8, 0.3, 0.7)
    return m.render(path, rt=3.0, fade_out=1.2)


# ================================================================== VERSION B
def slider_swipes(t0):
    """Plan « avant/après » interactif : l'après glisse vers l'avant puis revient."""
    s2, s3 = Shot(IMG2, A2, A2), Shot(IMG3, A3, A3)

    def pos(t):
        if t < 0.5:
            return 1 - ease_io(t / 0.5) * 0.98          # après -> avant
        if t < 0.9:
            return 0.02
        if t < 1.5:
            return 0.02 + 0.98 * ease_io((t - 0.9) / 0.6)  # avant -> après
        return 1.0

    def render(t, dur):
        fa, fb = s2.frame(0, 1), s3.frame(0, 1)
        p = pos(t)
        f = tr_slider(fa, fb, p, handle=0.03 < p < 0.97)
        return ov_grade(f, 0)
    return render


def version_b():
    D = 15.0
    hook = ov_text("CE COMPTOIR ?", 0.05, 1.0, y=430, size=84, weight="Medium", tracking=0.08)
    was = ov_text("C'ÉTAIT ÇA.", 1.05, 2.0, y=430, size=84, weight="Medium", tracking=0.08)
    lab1 = ov_label("AVANT", 1.0, 3.9)
    det = ov_text("Sur mesure,\njusqu'au moindre détail.", 8.05, 9.95, y=440, size=60)
    clips = [
        shot_clip(0.0, 1.15, Shot(IMG3, A3, A3_PUSH, kick=0.06), G(hook)),
        shot_clip(1.0, 2.0, Shot(IMG1, I1_WIDE[0], (1150, 966, 1850), kick=0.07), G(was, lab1)),
        shot_clip(2.0, 2.5, Shot(IMG1, I1_LASER, (1470, 1560, 760), kick=0.08), G(lab1)),
        shot_clip(2.5, 3.0, Shot(IMG1, I1_BACK, (990, 1150, 860), kick=0.08), G(lab1)),
        shot_clip(3.0, 4.15, Shot(IMG1, (1250, 966, 1900), (1550, 966, 1750), kick=0.06), G(lab1)),
        shot_clip(3.85, 6.4, Shot(IMG2, A2_PUSH_FROM, A2), G(ov_label("PENDANT", 4.15, 5.55),
                  ov_text("MOULURES.\nPLAN DE TRAVAIL.", 4.2, 5.55, y=440, size=64, weight="Medium", tracking=0.06))),
        shot_clip(5.6, 8.0, Shot(IMG3, A3, A3_PUSH), G(ov_label("APRÈS", 6.4, 7.95),
                  ov_text("LE RÉSULTAT.", 6.45, 7.95, y=430, size=84, weight="Medium", tracking=0.08))),
        shot_clip(8.0, 8.5, Shot(IMG3, *D_LED, kick=0.07), G(det)),
        shot_clip(8.5, 9.0, Shot(IMG3, *D_CURVE, kick=0.07), G(det)),
        shot_clip(9.0, 9.5, Shot(IMG3, *D_SHELF, kick=0.07), G(det)),
        shot_clip(9.5, 10.0, Shot(IMG3, *D_MOUL, kick=0.07), G(det)),
        Clip(10.0, 12.65, slider_swipes(10.0), [ov_label("APRÈS", 11.5, 12.6),
             ov_text("AVANT  ·  APRÈS", 10.05, 12.6, y=430, size=70, weight="Medium", tracking=0.1)]),
        Clip(12.5, D, endcard("bordeaux", ("Votre projet commence ici.",), "DEMANDEZ VOTRE DEVIS",
                              "Abonnez-vous pour le prochain chantier")),
    ]
    trs = [Transition(1.0, 1.15, tr_flash), Transition(3.85, 4.15, tr_whip),
           Transition(5.6, 6.4, lambda a, b, p: tr_slider(a, b, p)), Transition(12.5, 12.65, tr_flash)]
    return D, clips, trs


def audio_b(path):
    D = 15.0
    m = au.Mix(D)
    beat = 0.5
    prog = [("A2", ["A3", "C4", "E4", "G4"]), ("F2", ["F3", "A3", "C4", "E4"]),
            ("C3", ["C4", "E4", "G4", "B4"]), ("G2", ["G3", "B3", "D4", "F#4"])]

    def chord_at(t):
        return prog[int(t // 2) % 4]
    # intro : pad filtré + cymbale inversée vers la coupe
    m.add(au.pad([au.hz(n) for n in prog[0][1]], 1.0, 900, 0.05, 0.2, 0.25), 0, 1, 0, 0.4)
    m.add(au.reverse_cymbal(0.95, 0.35), 0.05, 1, 0, 0.2)
    m.add(au.impact(0.75), 1.0, 0.9, 0, 0.3)

    def groove(t0, t1, heavy=False):
        k = 0
        t = t0
        while t < t1 - 1e-6:
            root, ch = chord_at(t)
            m.add(au.kick(1.0, 1.2 if heavy else 1.0), t, 0.9, 0, 0)
            if k % 2 == 1:
                m.add(au.clap(0.7), t, 0.8, 0.05, 0.25)
            m.add(au.hat(0.35), t + beat / 2, 0.7, 0.35, 0.05)
            if heavy:
                m.add(au.hat(0.2), t + beat / 4, 0.6, -0.35, 0.05)
                m.add(au.hat(0.2), t + 3 * beat / 4, 0.6, -0.35, 0.05)
            m.add(au.sub(au.hz(root), beat * 0.45, 0.65 if heavy else 0.5), t, 0.9, 0, 0)
            m.add(au.sub(au.hz(root), beat * 0.4, 0.4), t + beat / 2, 0.8, 0, 0)
            if k % 4 == 0:
                for n in ch:
                    m.add(au.pluck(au.hz(n), 0.6, 0.45, 4200 if heavy else 2800), t, 0.55, 0.2, 0.35)
            if k % 2 == 1:
                for n in ch:
                    m.add(au.pluck(au.hz(n[:-1] + str(int(n[-1]) + 1)), 0.35, 0.3, 3500), t + beat / 2, 0.4, -0.2, 0.35)
            t += beat
            k += 1
    groove(1.0, 4.0)
    # montée : roulement de caisse claire qui accélère, riser, puis silence avant le drop
    for t0, t1, div in ((4.0, 5.0, 2), (5.0, 5.5, 4), (5.5, 5.75, 8)):
        n = int((t1 - t0) / (beat / div))
        for i in range(n):
            tt = t0 + i * beat / div
            m.add(au.snare(0.35 + 0.5 * (tt - 4.0) / 1.75), tt, 0.7, 0, 0.2)
    for n in prog[1][1]:
        m.add(au.pad([au.hz(n)], 1.75, 1500, 0.3, 0.1, 0.22), 4.0, 1, 0, 0.4)
    m.add(au.whoosh(0.5, vel=0.55), 3.8, 0.9, -0.3, 0.2)
    m.add(au.riser(1.75, 0.5), 4.0, 0.9, 0, 0.3)
    m.add(au.whoosh(0.5, 300, 6000, 0.6), 5.75, 0.9, 0.3, 0.2)
    # drop
    m.add(au.impact(1.0), 6.0, 1.0, 0, 0.35)
    m.add(au.hat(0.5, True), 6.0, 0.6, 0, 0.3)
    groove(6.0, 12.5, heavy=True)
    m.add(au.whoosh(0.45, vel=0.45), 10.05, 0.8, 0.4, 0.2)
    m.add(au.whoosh(0.5, vel=0.45), 10.95, 0.8, -0.4, 0.2)
    # fin
    m.add(au.impact(0.8), 12.5, 0.9, 0, 0.4)
    m.add(au.pad([au.hz(n) for n in prog[0][1]], 2.0, 2200, 0.05, 1.0, 0.25), 12.5, 1, 0, 0.6)
    m.add(au.chime(au.hz("E6"), 0.4), 12.9, 0.9, 0, 0.7)
    m.add(au.chime(au.hz("A6"), 0.25), 13.02, 0.8, 0.3, 0.7)
    return m.render(path, rt=2.0, fade_out=1.0)


# ================================================================== VERSION C
def version_c():
    D = 30.0
    clips = [
        shot_clip(0.0, 4.0, Shot(IMG3, A3, A3_PUSH), G(ov_label("RÉALISATION DOMOVA", 0.3, 3.5),
                  ov_text("Un accueil qui\nmarque les esprits.", 0.4, 3.5, y=440))),
        shot_clip(3.6, 9.2, Shot(IMG1, *I1_WIDE), G(ov_label("AVANT", 4.2, 8.6),
                  ov_chip("Ossature métallique", 4.7, 8.5))),
        shot_clip(8.6, 15.0, Shot(IMG2, I2_WIDE[0], A2), G(ov_label("PENDANT", 9.4, 13.3),
                  ov_chip("Moulures murales", 9.7, 11.6), ov_chip("Plan de travail", 11.8, 13.3))),
        shot_clip(13.4, 18.3, Shot(IMG3, A3, A3_PUSH), G(ov_label("APRÈS", 15.0, 17.7),
                  ov_chip("Comptoir d'accueil sur mesure", 15.2, 17.7))),
        shot_clip(17.8, 20.9, Shot(IMG3, *D_LED), G(ov_chip("Éclairage LED intégré", 18.3, 20.3))),
        shot_clip(20.4, 23.5, Shot(IMG3, *D_CURVE), G(ov_chip("Habillage bois arrondi", 20.9, 22.9))),
        shot_clip(23.0, 25.8, Shot(IMG3, *D_SHELF), G(ov_chip("Étagères et moulures", 23.5, 25.1))),
        Clip(25.2, D, endcard("creme", ("Vous avez un projet ?", "Confiez-le à DOMOVA."), "DEMANDEZ VOTRE DEVIS")),
    ]
    trs = [Transition(3.6, 4.0, tr_whip), Transition(8.6, 9.2, tr_dissolve_zoom), Transition(13.4, 15.0, tr_arch),
           Transition(17.8, 18.3, tr_dissolve_zoom), Transition(20.4, 20.9, tr_dissolve_zoom),
           Transition(23.0, 23.5, tr_dissolve_zoom), Transition(25.2, 25.8, tr_dip(CREME))]
    return D, clips, trs


def audio_c(path):
    D = 30.0
    m = au.Mix(D)
    beat = 0.6
    bar = beat * 4
    prog = [("C3", ["C4", "E4", "G4", "B4"]), ("G2", ["B3", "D4", "G4", "A4"]),
            ("A2", ["A3", "C4", "E4", "G4"]), ("F2", ["A3", "C4", "F4", "G4"])]
    nb = int(25.2 / bar) + 1
    for i in range(nb):
        t0 = i * bar
        root, ch = prog[i % 4]
        m.add(au.pad([au.hz(n) for n in ch], bar, 1600 if t0 < 14.4 else 2400, 0.4, 0.6, 0.16), t0, 1, 0, 0.45)
        arp = ch + [ch[1][:-1] + str(int(ch[1][-1]) + 1)]
        div = 2 if t0 < 3.6 else 4
        for k in range(4 * div):
            tt = t0 + k * beat / div
            if tt >= 25.2:
                break
            n = arp[(k * 3) % len(arp)]
            n = n[:-1] + str(int(n[-1]) + 1)
            m.add(au.pluck(au.hz(n), 0.4, 0.32 if k % div else 0.45, 3800), tt, 0.5, (0.35 if k % 2 else -0.35), 0.3)
        if t0 >= 3.6 - 1e-6:
            for b in range(4):
                tb = t0 + b * beat
                if tb >= 25.2 or 13.6 <= tb < 14.4:
                    continue
                m.add(au.kick(0.75, 0.9), tb, 0.75, 0, 0)
                if b % 2 == 1:
                    m.add(au.clap(0.55), tb, 0.6, 0.1, 0.3)
                m.add(au.sub(au.hz(root), beat * 0.8, 0.45), tb, 0.8, 0, 0)
                for s in range(4):
                    m.add(au.shaker(0.12 if s % 2 else 0.2), tb + s * beat / 4, 0.6, 0.4, 0.05)
    m.add(au.whoosh(0.5, vel=0.5), 3.45, 0.9, -0.3, 0.2)
    m.add(au.whoosh(0.8, vel=0.3), 8.5, 0.8, 0.3, 0.3)
    m.add(au.riser(1.2, 0.4), 13.2, 0.9, 0, 0.3)
    m.add(au.whoosh(1.1, 180, 3500, 0.4), 13.5, 0.9, 0.2, 0.3)
    m.add(au.impact(0.8), 14.4, 0.9, 0, 0.35)
    m.add(au.chime(au.hz("E6"), 0.3), 14.4, 0.8, 0.2, 0.6)
    for tw in (17.75, 20.35, 22.95):
        m.add(au.whoosh(0.6, vel=0.22), tw, 0.8, 0, 0.3)
    m.add(au.pad([au.hz(n) for n in ["C4", "E4", "G4", "B4", "D5"]], 3.6, 2400, 0.3, 1.2, 0.2), 25.2, 1, 0, 0.6)
    m.add(au.sub(au.hz("C2"), 3.0, 0.4), 25.2, 0.8, 0, 0)
    m.add(au.chime(au.hz("G6"), 0.4), 25.85, 0.9, 0, 0.7)
    m.add(au.chime(au.hz("C7"), 0.25), 25.97, 0.8, 0.3, 0.7)
    return m.render(path, rt=2.6, fade_out=1.5)


# ================================================================== V2 : photos entières, sans musique
# Cadrages (cx, cy, largeur source) : largeur = largeur de l'image -> photo entière
I1_FULL, I1_PUSH = (1288, 966, 2576), (1330, 990, 2400)
I1_LASER_F = ((1420, 1400, 1500), (1440, 1420, 1400))
I1_BACK_F = ((1060, 1150, 1500), (1060, 1150, 1400))
I2_FULL = (1288, 966, 2576)
I3_FULL, I3_PUSH = (800, 600, 1600), (790, 610, 1460)
A3F = (800, 595, 1580)          # après, calé sur…
A2F = map23(*A3F)               # …pendant (prises électriques superposées)
DF_LED = ((660, 820, 1000), (800, 820, 940))
DF_CURVE = ((1000, 780, 1000), (980, 790, 940))
DF_SHELF = ((1150, 470, 1000), (1170, 480, 940))
DF_MOUL = ((800, 400, 1150), (810, 410, 1080))

TXT_Y = 388                     # titres au-dessus de la photo (sous le logo)
LAB = dict(x=150, y=WIN_TOP - 40, color="#AA8348", shadow=0)  # étiquette dorée au-dessus de la photo
INK = dict(color="#1A1A1A", shadow=0)  # titres noirs sur fond blanc
CHIP_Y = WIN_BOT + 90           # puces sous la photo


def F(img, k0, k1=None, kick=0.0):
    return FramedShot(img, k0, k1 or k0, kick=kick)


def lab(word, t0, t1):
    return ov_label(word, t0, t1, **LAB)


def slider_swipes_f():
    s2, s3 = F(IMG2, A2F), F(IMG3, A3F)

    def pos(t):
        if t < 0.5:
            return 1 - ease_io(t / 0.5) * 0.98
        if t < 0.9:
            return 0.02
        if t < 1.5:
            return 0.02 + 0.98 * ease_io((t - 0.9) / 0.6)
        return 1.0

    def render(t, dur):
        p = pos(t)
        return restore_decor(tr_slider(s2.frame(0, 1), s3.frame(0, 1), p, handle=0.03 < p < 0.97))
    return render


def version_b2():
    D = 15.0
    big = dict(size=84, weight="Medium", tracking=0.08, y=TXT_Y, **INK)
    hook = ov_text("CE COMPTOIR ?", 0.05, 1.0, **big)
    was = ov_text("C'ÉTAIT ÇA.", 1.05, 2.0, **big)
    lab1 = lab("AVANT", 1.0, 3.9)
    det = ov_text("Sur mesure,\njusqu'au moindre détail.", 8.05, 9.95, y=TXT_Y, size=60, **INK)
    clips = [
        shot_clip(0.0, 1.15, F(IMG3, I3_FULL, I3_PUSH, kick=0.05), [hook]),
        shot_clip(1.0, 2.0, F(IMG1, I1_FULL, I1_PUSH, kick=0.06), [was, lab1]),
        shot_clip(2.0, 2.5, F(IMG1, *I1_LASER_F, kick=0.06), [lab1]),
        shot_clip(2.5, 3.0, F(IMG1, *I1_BACK_F, kick=0.06), [lab1]),
        shot_clip(3.0, 4.15, F(IMG1, I1_FULL, I1_PUSH, kick=0.05), [lab1]),
        shot_clip(3.85, 6.4, F(IMG2, I2_FULL, A2F), [lab("PENDANT", 4.15, 5.55),
                  ov_text("MOULURES.\nPLAN DE TRAVAIL.", 4.2, 5.55, y=TXT_Y, size=64, weight="Medium", tracking=0.06, **INK)]),
        shot_clip(5.6, 8.0, F(IMG3, A3F, I3_PUSH), [lab("APRÈS", 6.4, 7.95), ov_text("LE RÉSULTAT.", 6.45, 7.95, **big)]),
        shot_clip(8.0, 8.5, F(IMG3, *DF_LED, kick=0.06), [det]),
        shot_clip(8.5, 9.0, F(IMG3, *DF_CURVE, kick=0.06), [det]),
        shot_clip(9.0, 9.5, F(IMG3, *DF_SHELF, kick=0.06), [det]),
        shot_clip(9.5, 10.0, F(IMG3, *DF_MOUL, kick=0.06), [det]),
        Clip(10.0, 12.65, slider_swipes_f(), framed=True, overlays=[lab("APRÈS", 11.5, 12.6),
             ov_text("AVANT  ·  APRÈS", 10.05, 12.6, y=TXT_Y, size=70, weight="Medium", tracking=0.1, **INK)]),
        Clip(12.5, D, endcard("bordeaux", ("Votre projet commence ici.",), "DEMANDEZ VOTRE DEVIS",
                              "Abonnez-vous pour le prochain chantier")),
    ]
    trs = [Transition(1.0, 1.15, tr_flash), Transition(3.85, 4.15, tr_whip),
           Transition(5.6, 6.4, lambda a, b, p: tr_slider(a, b, p)), Transition(12.5, 12.65, tr_flash)]
    return D, clips, trs


def version_c2():
    D = 30.0
    clips = [
        shot_clip(0.0, 4.0, F(IMG3, I3_FULL, I3_PUSH), [lab("RÉALISATION DOMOVA", 0.3, 3.5),
                  ov_text("Un accueil qui\nmarque les esprits.", 0.4, 3.5, y=TXT_Y, **INK)]),
        shot_clip(3.6, 9.2, F(IMG1, I1_FULL, I1_PUSH), [lab("AVANT", 4.2, 8.6), ov_chip("Ossature métallique", 4.7, 8.5, y=CHIP_Y, bg=BORDEAUX, alpha=0.96)]),
        shot_clip(8.6, 15.0, F(IMG2, I2_FULL, A2F), [lab("PENDANT", 9.4, 13.3),
                  ov_chip("Moulures murales", 9.7, 11.6, y=CHIP_Y, bg=BORDEAUX, alpha=0.96), ov_chip("Plan de travail", 11.8, 13.3, y=CHIP_Y, bg=BORDEAUX, alpha=0.96)]),
        shot_clip(13.4, 18.3, F(IMG3, A3F, I3_PUSH), [lab("APRÈS", 15.0, 17.7),
                  ov_chip("Comptoir d'accueil sur mesure", 15.2, 17.7, y=CHIP_Y, bg=BORDEAUX, alpha=0.96)]),
        shot_clip(17.8, 20.9, F(IMG3, *DF_LED), [ov_chip("Éclairage LED intégré", 18.3, 20.3, y=CHIP_Y, bg=BORDEAUX, alpha=0.96)]),
        shot_clip(20.4, 23.5, F(IMG3, *DF_CURVE), [ov_chip("Habillage bois arrondi", 20.9, 22.9, y=CHIP_Y, bg=BORDEAUX, alpha=0.96)]),
        shot_clip(23.0, 25.8, F(IMG3, *DF_SHELF), [ov_chip("Étagères et moulures", 23.5, 25.1, y=CHIP_Y, bg=BORDEAUX, alpha=0.96)]),
        Clip(25.2, D, endcard("creme", ("Vous avez un projet ?", "Confiez-le à DOMOVA."), "DEMANDEZ VOTRE DEVIS")),
    ]
    trs = [Transition(3.6, 4.0, tr_whip), Transition(8.6, 9.2, tr_dissolve_zoom), Transition(13.4, 15.0, tr_arch),
           Transition(17.8, 18.3, tr_dissolve_zoom), Transition(20.4, 20.9, tr_dissolve_zoom),
           Transition(23.0, 23.5, tr_dissolve_zoom), Transition(25.2, 25.8, tr_dip(CREME))]
    return D, clips, trs


VERSIONS = {
    "A": ("DOMOVA_comptoir_A_cinematique_20s", version_a, audio_a),
    "B": ("DOMOVA_comptoir_B_tiktok_15s", version_b, audio_b),
    "C": ("DOMOVA_comptoir_C_commerciale_30s", version_c, audio_c),
    # V2 (retours client) : photos entières, sans musique
    "B2": ("DOMOVA_comptoir_B_tiktok_15s_v2", version_b2, None),
    "C2": ("DOMOVA_comptoir_C_commerciale_30s_v2", version_c2, None),
}

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")] or list(VERSIONS)
    preview = "--preview" in sys.argv
    for v in args:
        name, vf, af = VERSIONS[v]
        D, clips, trs = vf()
        if preview:
            times = [x / 2 for x in range(int(D * 2))]
            render_timeline(clips, trs, D, None, preview_times=times, preview_dir=OUT / "preview" / v)
            print("preview", v)
            continue
        wav = af(OUT / f"{name}.wav") if af else "silent"
        render_timeline(clips, trs, D, OUT / f"{name}.mp4", audio_path=wav)
        print("ok", OUT / f"{name}.mp4")
