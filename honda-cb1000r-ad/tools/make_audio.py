"""Bande-son originale 100 % synthétisée (aucun sample tiers, donc libre de droits).

Génère dans public/audio/ :
  music_30.wav / music_15.wav  -> dark electronic / industrial techno / cinematic bass (120 BPM)
  sfx_30.wav   / sfx_15.wav    -> moteur 4 cylindres (démarreur, ralenti, montées en régime,
                                   passage en travelling), whooshs, impacts synchronisés aux coupes
Usage : python3 tools/make_audio.py
"""
import pathlib
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public/audio"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(2009)
BPM = 120
BEAT = 60 / BPM


# ----------------------------------------------------------------- utilitaires
def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def place(buf, x, at, gain=1.0, pan=0.0):
    """Ajoute le son mono/stéréo x dans buf (stéréo) à t=at secondes."""
    i = int(at * SR)
    if i >= buf.shape[0]:
        return
    if x.ndim == 1:
        l = np.cos((pan + 1) * np.pi / 4)
        r = np.sin((pan + 1) * np.pi / 4)
        x = np.stack([x * l * 1.4142, x * r * 1.4142], axis=1)
    n = min(len(x), buf.shape[0] - i)
    buf[i:i + n] += x[:n] * gain


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0)


def lp(x, f, order=2):
    sos = signal.butter(order, f, btype="low", fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0)


def hp(x, f, order=2):
    sos = signal.butter(order, f, btype="high", fs=SR, output="sos")
    return signal.sosfilt(sos, x, axis=0)


def noise(dur):
    return rng.standard_normal(int(dur * SR))


def env_exp(dur, decay):
    return np.exp(-t_axis(dur) / decay)


def adsr(n, a, r):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    if na:
        e[:na] = np.linspace(0, 1, na)
    if nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def make_ir(dur=2.4, decay=0.7):
    n = int(dur * SR)
    t = np.arange(n) / SR
    ir = np.stack([rng.standard_normal(n), rng.standard_normal(n)], 1) * np.exp(-t / decay)[:, None]
    ir = lp(ir, 6000)
    ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))[:, None]
    return ir / np.abs(ir).sum(0).max() * 6


IR = make_ir()
IR_LONG = make_ir(4.5, 1.5)


def reverb(x, wet=0.3, ir=IR):
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    y = np.stack([signal.fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in range(2)], 1)
    return x * (1 - wet) + y * wet


def saw(f, t):
    return 2 * ((f * t) % 1.0) - 1


def note(n):  # MIDI -> Hz
    return 440 * 2 ** ((n - 69) / 12)


# --------------------------------------------------------------- instruments
def kick(dur=0.45):
    t = t_axis(dur)
    f = 45 + 120 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t / 0.18)
    x += 0.4 * hp(noise(dur), 2000) * np.exp(-t / 0.004)
    return np.tanh(x * 1.6)


def hat(dur=0.08, open_=False):
    t = t_axis(dur if not open_ else 0.3)
    return hp(noise(len(t) / SR), 7000, 4) * np.exp(-t / (0.018 if not open_ else 0.09)) * 0.5


def clap(dur=0.6):
    t = t_axis(dur)
    x = bp(noise(dur), 900, 4000) * (np.exp(-t / 0.05) + 0.4 * np.exp(-np.maximum(t - 0.012, 0) / 0.08))
    return reverb(x * 0.7, 0.45)


def metal_hit(f0=180, dur=1.6):
    t = t_axis(dur)
    x = sum(np.sin(2 * np.pi * f0 * r * t + 2 * np.sin(2 * np.pi * f0 * r * 1.41 * t) * np.exp(-t / 0.08))
            * np.exp(-t / (0.5 / (1 + i * 0.6))) / (1 + i)
            for i, r in enumerate([1, 2.76, 5.40, 8.93, 11.3]))
    return reverb(x * 0.35, 0.5)


def impact(dur=3.5, big=1.0):
    t = t_axis(dur)
    f = 32 + 60 * np.exp(-t / 0.12)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (0.9 * big))
    crack = lp(noise(dur), 3500) * np.exp(-t / 0.06)
    # "braam" : grappe de dents de scie désaccordées, filtrée
    br = sum(saw(note(n) * (1 + d), t) for n in [26, 38, 45] for d in (-0.004, 0.0, 0.005))
    br = lp(br, 700) * np.exp(-t / 1.2) * np.minimum(t / 0.02, 1) * 0.12 * big
    x = np.tanh((boom * 1.2 + crack * 0.5 + br) * 1.3)
    return reverb(x, 0.35, IR_LONG)


def riser(dur=2.0):
    t = t_axis(dur)
    p = t / dur
    nz = noise(dur)
    out = np.zeros_like(nz)
    # balayage de filtre passe-bande par blocs
    blk = 1024
    for i in range(0, len(nz), blk):
        c = 300 + 7000 * p[i] ** 2
        out[i:i + blk] = bp(nz[max(0, i - 4096):i + blk], c * 0.7, min(c * 1.4, 20000))[-len(nz[i:i + blk]):]
    tone = np.sin(2 * np.pi * np.cumsum(80 + 600 * p ** 2.5) / SR) * 0.25
    return (out * 0.5 + tone) * p ** 1.8


def whoosh(dur=0.7, up=True):
    t = t_axis(dur)
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    nz = noise(dur)
    lo = bp(nz, 400, 2500)
    return lo * e * 0.6


def pad(notes, dur, cutoff=900):
    t = t_axis(dur)
    x = sum(saw(note(n) * (1 + d), t + rng.random()) for n in notes for d in (-0.006, 0, 0.007))
    x = lp(x, cutoff) / (len(notes) * 3)
    return reverb(x * adsr(len(t), dur * 0.35, dur * 0.3), 0.5, IR_LONG)


def bass_note(n, dur, cutoff=260, drive=1.0):
    t = t_axis(dur)
    f = note(n)
    x = 0.6 * saw(f, t) + 0.4 * np.sign(np.sin(2 * np.pi * f * t))
    x = lp(x, cutoff, 2) * adsr(len(t), 0.004, 0.03)
    return np.tanh(x * 2.2 * drive) * 0.5


def drone(dur, n=26):
    t = t_axis(dur)
    x = np.sin(2 * np.pi * note(n) * t) + 0.5 * np.sin(2 * np.pi * note(n) * 1.5 * t + np.sin(0.3 * t))
    x += 0.3 * lp(saw(note(n + 12) * 1.003, t), 300)
    return x * 0.25


# -------------------------------------------------------------------- moteur
def engine(rpm_curve, throttle=None, starter=False):
    """Synthèse additive d'un 4 cylindres en ligne 4 temps : fréquence d'allumage = régime/30.
    rpm_curve : tableau de régimes (tr/min) échantillon par échantillon."""
    n = len(rpm_curve)
    if throttle is None:
        throttle = np.full(n, 0.5)
    f = rpm_curve / 30.0
    jitter = 1 + 0.015 * lp(rng.standard_normal(n), 30) * 8
    ph = 2 * np.pi * np.cumsum(f * jitter) / SR
    x = np.zeros(n)
    for k in range(1, 26):
        a = 1 / k ** 0.75
        if k % 2 == 0:
            a *= 1.25  # accent des harmoniques paires, typique du 4-en-ligne
        x += a * np.sin(k * ph + rng.random() * 6.28)
    # demi-ordres (irrégularité de combustion, rondeur)
    x += 0.35 * np.sin(0.5 * ph) + 0.2 * np.sin(1.5 * ph)
    # variabilité cycle à cycle
    cyc = 1 + 0.18 * lp(rng.standard_normal(n), 60) * 6
    x *= cyc
    # bruit d'admission modulé par l'allumage
    intake = bp(rng.standard_normal(n), 600, 3500) * (0.5 + 0.5 * np.sin(ph)) * (0.15 + 0.5 * throttle)
    x = x * (0.6 + 0.6 * throttle) + intake
    x = np.tanh(x * (0.6 + 1.2 * throttle))
    # résonances d'échappement
    x = 0.6 * x + 0.5 * bp(x, 90, 260) + 0.35 * bp(x, 700, 1600)
    # filtre dynamique : plus clair à haut régime
    bright = lp(x, 1800) * (1 - throttle * 0.6) + x * throttle * 0.6
    return bright / (np.abs(bright).max() + 1e-9)


def starter_and_catch(total=3.0):
    """0–0.9 s démarreur, allumage à 0.9 s, ralenti, coup de gaz à 2.2 s."""
    n = int(total * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    # démarreur : moteur électrique + compressions
    sd = 0.95
    ns = int(sd * SR)
    ts = t[:ns]
    whine = saw(420 + 60 * np.minimum(ts / 0.2, 1), ts) * 0.12
    whine = bp(whine, 300, 3000)
    comp = (0.5 + 0.5 * np.sin(2 * np.pi * 9.5 * ts)) ** 3
    crank = lp(rng.standard_normal(ns), 400) * comp * 2.0
    out[:ns] += (whine + crank * 0.6) * adsr(ns, 0.02, 0.05)
    # moteur
    rpm = np.full(n, 0.0)
    catch = int(0.9 * SR)
    tt = t[catch:] - 0.9
    r = 1250 + 2600 * np.exp(-tt / 0.18)  # pic à l'allumage puis ralenti
    blip = np.exp(-((tt - 1.55) / 0.22) ** 2) * 6500  # coup de gaz
    r = r + blip
    thr = np.clip(0.25 + blip / 6500 * 0.75 + 0.5 * np.exp(-tt / 0.15), 0, 1)
    e = engine(r, thr)
    e *= np.minimum(tt / 0.03, 1)
    out[catch:] += e * 0.9
    return out


def rev_sequence(dur, segments, base_thr=0.85):
    """segments : liste (t0, t1, rpm0, rpm1) — passages de rapports."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rpm = np.full(n, 1300.0)
    thr = np.full(n, 0.3)
    for (a, b, r0, r1) in segments:
        m = (t >= a) & (t < b)
        p = (t[m] - a) / (b - a)
        rpm[m] = r0 + (r1 - r0) * (1 - (1 - p) ** 1.6)
        thr[m] = base_thr
    rpm = lp(rpm, 25, 1)
    thr = lp(thr, 30, 1)
    return engine(rpm, thr)


def passby(dur=4.0, center=2.0):
    """Passage latéral : montée sur 2 rapports + Doppler + panoramique."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    rpm = np.where(t < 1.9, 6200 + 3300 * (t / 1.9) ** 0.8, 7000 + 2600 * (np.clip(t - 1.9, 0, None) / 2.1) ** 0.8)
    rpm = lp(rpm, 18, 1)
    v, c, d0 = 25.0, 343.0, 4.0
    x = v * (t - center)
    dist = np.sqrt(x ** 2 + d0 ** 2)
    vr = v * x / dist
    dop = c / (c + vr)
    e = engine(rpm * dop, np.full(n, 0.9))
    amp = (d0 / dist) ** 1.1
    pan = np.clip(x / 12, -1, 1)
    l = np.cos((pan + 1) * np.pi / 4) * 1.41
    r = np.sin((pan + 1) * np.pi / 4) * 1.41
    # absorption de l'air : plus sourd au loin
    far = lp(e, 1200)
    e = far + (e - far) * amp
    return np.stack([e * amp * l, e * amp * r], 1) * 0.9


# --------------------------------------------------------------------- pistes
def master(buf, peak_db=-1.0):
    buf = np.tanh(buf * 0.9)
    pk = np.abs(buf).max()
    return buf / pk * 10 ** (peak_db / 20)


def save(name, buf):
    wavfile.write(OUT / name, SR, (np.clip(buf, -1, 1) * 32767).astype(np.int16))
    print("écrit", OUT / name, f"{len(buf) / SR:.2f}s")


def music_30():
    D = 30.0
    m = np.zeros((int(D * SR), 2))
    # 0–3 : nappe sombre + sub qui gonfle
    dr = drone(7.0) * adsr(int(7 * SR), 2.5, 2.0)
    place(m, reverb(dr, 0.4), 0.0, 0.8)
    place(m, impact(4.0, 1.0), 3.0, 0.9)
    # 3–7 : basse pulsée en croches, kick léger
    seq = [26, 26, 38, 26, 29, 26, 33, 26]
    for i in range(int(4 / (BEAT / 2))):
        tt = 3.0 + i * BEAT / 2
        place(m, bass_note(seq[i % 8], BEAT / 2 * 0.9, 200 + i * 10), tt, 0.55)
    for b in range(8):
        place(m, kick(), 3.0 + b * BEAT, 0.55)
    place(m, metal_hit(150), 5.0, 0.35, -0.5)
    # 7–15 : techno industrielle complète
    for b in range(16):
        tt = 7.0 + b * BEAT
        place(m, kick(), tt, 0.85)
        if b % 2 == 1:
            place(m, clap(), tt, 0.45)
        for s in range(4):
            place(m, hat(open_=(s == 2)), tt + s * BEAT / 4, 0.32 if s % 2 else 0.18, 0.3)
    seq2 = [26, 26, 38, 26, 29, 41, 26, 33]
    for i in range(32):
        tt = 7.0 + i * BEAT / 2
        place(m, bass_note(seq2[i % 8], BEAT / 2 * 0.85, 320 + 140 * np.sin(i / 5), 1.2), tt, 0.6)
    for tt in (7.0, 8.5, 10.0, 11.0, 12.5, 14.0):
        place(m, metal_hit(140 + 20 * (tt % 3)), tt, 0.3, rng.uniform(-0.6, 0.6))
    place(m, pad([38, 41, 45], 8.0, 700), 7.0, 0.35)
    place(m, riser(1.5), 13.5, 0.55)
    # 15–21 : drop, basse saturée
    place(m, impact(3.0, 1.2), 15.0, 0.85)
    for b in range(12):
        tt = 15.0 + b * BEAT
        place(m, kick(), tt, 0.95)
        if b % 2 == 1:
            place(m, clap(), tt, 0.5)
        for s in range(4):
            place(m, hat(), tt + s * BEAT / 4, 0.3 if s % 2 else 0.2, -0.3)
    seq3 = [26, 38, 26, 36, 26, 38, 29, 31]
    for i in range(24):
        place(m, bass_note(seq3[i % 8], BEAT / 2 * 0.8, 520, 1.8), 15.0 + i * BEAT / 2, 0.62)
    place(m, pad([38, 41, 45, 48], 6.0, 1200), 15.0, 0.3)
    # 21–26 : retour studio, montée progressive
    place(m, impact(4.0, 0.8), 21.0, 0.7)
    place(m, pad([34, 38, 41, 45], 5.2, 600), 21.0, 0.6)
    place(m, reverb(drone(5.0, 22), 0.4), 21.0, 0.7)
    for b in range(5):
        place(m, kick(), 23.5 + b * BEAT, 0.5 + b * 0.08)
    for i in range(8):
        place(m, hat(), 24.0 + i * BEAT / 4, 0.12 + i * 0.03)
    place(m, riser(2.2), 23.8, 0.75)
    # 26.0 : coupure musicale franche (silence) puis impact final à 26.9
    cut = int(26.0 * SR)
    m[cut:] = 0
    place(m, impact(3.2, 1.3), 26.9, 1.0)
    place(m, reverb(drone(3.2, 26), 0.5) * adsr(int(3.2 * SR), 0.4, 1.6)[:, None], 26.9, 0.6)
    fade = int(1.2 * SR)
    m[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
    return master(m, -1.5)


def sfx_30():
    D = 30.0
    s = np.zeros((int(D * SR), 2))
    # Scène 1 : démarrage
    st = starter_and_catch(5.0)
    st *= adsr(len(st), 0.0, 2.2)  # le ralenti se fond sous la scène 2
    place(s, st, 0.25, 0.9)
    # transitions synchronisées aux coupes
    for tt, p in ((2.75, -0.6), (6.7, 0.6), (10.7, -0.6), (14.7, 0.6), (20.75, -0.4)):
        place(s, whoosh(0.6), tt, 0.35, p)
    # Scène 3/4 : mécanique subtile (cliquetis, passage de rapport)
    for tt in (7.0, 8.5, 10.0):
        place(s, reverb(hp(noise(0.06), 3000) * env_exp(0.06, 0.01), 0.3), tt, 0.25)
    shift = reverb(lp(noise(0.12), 900) * env_exp(0.12, 0.025) + 0.3 * np.sin(2 * np.pi * 95 * t_axis(0.12)) * env_exp(0.12, 0.03), 0.25)
    place(s, shift, 11.05, 0.5)
    place(s, shift, 12.55, 0.4)
    # léger ralenti sous la scène 4
    idle = engine(np.full(int(3.8 * SR), 1250.0) + 40 * np.sin(2 * np.pi * 0.7 * t_axis(3.8)), np.full(int(3.8 * SR), 0.22))
    place(s, idle * adsr(len(idle), 0.5, 0.8), 11.0, 0.25)
    # Scène 5 : deux passages en régime
    place(s, rev_sequence(1.0, [(0.0, 0.9, 2500, 8800)]), 14.2, 0.35)
    place(s, passby(4.0, 2.2), 15.0, 0.85)
    place(s, passby(3.6, 1.7), 17.6, 0.75)
    # Scène 6 : moteur qui s'éteint au ralenti
    tail = engine(np.full(int(2.0 * SR), 1200.0), np.full(int(2.0 * SR), 0.2)) * np.linspace(1, 0, int(2.0 * SR)) ** 2
    place(s, tail, 21.0, 0.25)
    # Final : dernier coup de gaz
    final = rev_sequence(1.6, [(0.05, 0.5, 1300, 9800)], 0.95) * adsr(int(1.6 * SR), 0.01, 0.9)
    place(s, reverb(final, 0.3), 28.75, 0.75)
    return master(s, -2.0)


def music_15():
    D = 15.0
    m = np.zeros((int(D * SR), 2))
    place(m, reverb(drone(2.5) * adsr(int(2.5 * SR), 0.3, 1.2), 0.4), 0.0, 0.8)
    place(m, impact(3.0, 1.0), 1.0, 0.9)
    seq2 = [26, 26, 38, 26, 29, 41, 26, 33]
    for b in range(16):  # 2.0 → 10.0
        tt = 2.0 + b * BEAT
        place(m, kick(), tt, 0.85)
        if b % 2 == 1:
            place(m, clap(), tt, 0.45)
        for k in range(4):
            place(m, hat(), tt + k * BEAT / 4, 0.3 if k % 2 else 0.18, 0.3)
    for i in range(32):
        place(m, bass_note(seq2[i % 8], BEAT / 2 * 0.85, 360 + 160 * np.sin(i / 4), 1.4), 2.0 + i * BEAT / 2, 0.6)
    place(m, pad([38, 41, 45], 8.0, 900), 2.0, 0.3)
    place(m, impact(2.5, 1.1), 5.0, 0.6)
    place(m, riser(1.4), 9.6, 0.6)
    cut = int(11.0 * SR)
    m[cut:] = 0
    place(m, impact(3.5, 1.3), 11.6, 1.0)
    place(m, reverb(drone(3.4, 26), 0.5) * adsr(int(3.4 * SR), 0.3, 1.5)[:, None], 11.6, 0.6)
    fade = int(1.0 * SR)
    m[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 2
    return master(m, -1.5)


def sfx_15():
    D = 15.0
    s = np.zeros((int(D * SR), 2))
    st = starter_and_catch(3.6)[int(0.65 * SR):]  # allumage à 0.25 s
    st *= adsr(len(st), 0.0, 1.2)
    place(s, st, 0.0, 0.9)
    for tt, p in ((1.75, -0.6), (4.75, 0.6), (7.75, -0.6), (10.75, 0.5)):
        place(s, whoosh(0.6), tt, 0.35, p)
    place(s, passby(3.6, 1.8), 8.0, 0.8)
    final = rev_sequence(1.6, [(0.05, 0.5, 1300, 9800)], 0.95) * adsr(int(1.6 * SR), 0.01, 0.9)
    place(s, reverb(final, 0.3), 13.85, 0.7)
    return master(s, -2.0)


if __name__ == "__main__":
    save("music_30.wav", music_30())
    save("sfx_30.wav", sfx_30())
    save("music_15.wav", music_15())
    save("sfx_15.wav", sfx_15())
