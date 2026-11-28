"""Synthèse audio DOMOVA : musiques originales libres de droits et effets sonores synchronisés.

Tout est généré mathématiquement (aucun échantillon externe) : pads, piano, plucks, batterie,
basse, whoosh, riser, impact, carillon. Mixage stéréo + normalisation -14 LUFS (ffmpeg loudnorm).
"""
from __future__ import annotations

import subprocess

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

SR = 44100
RNG = np.random.default_rng(11)

NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}


def hz(name):
    """'A4' -> 440 Hz ; accepte les dièses ('F#3')."""
    n, o = name[:-1], int(name[-1])
    m = NOTE[n] + 12 * (o + 1)
    return 440.0 * 2 ** ((m - 69) / 12)


def tt(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=0.05, sustain_curve=None):
    e = np.ones(n)
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    if nr < n:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def lp(x, fc, order=2):
    sos = butter(order, min(fc, SR / 2 - 100), "low", fs=SR, output="sos")
    return sosfilt(sos, x)


def hp(x, fc, order=2):
    sos = butter(order, fc, "high", fs=SR, output="sos")
    return sosfilt(sos, x)


def bp(x, lo, hi, order=2):
    sos = butter(order, [lo, hi], "band", fs=SR, output="sos")
    return sosfilt(sos, x)


# ---------------------------------------------------------------- instruments
def piano(f, d, vel=0.6, bright=1.0):
    t = tt(d)
    out = np.zeros_like(t)
    for k in range(1, 9):
        fk = f * k * (1 + 0.0004 * k * k)
        if fk > 12000:
            break
        amp = (1 / k ** 1.25) * (bright if k > 2 else 1)
        out += amp * np.sin(2 * np.pi * fk * t + RNG.random() * 0.3) * np.exp(-t * (1.1 + 0.85 * k))
    out *= env(len(t), 0.004, 0.08)
    return out * vel * 0.5


def pluck(f, d, vel=0.6, cutoff=3500):
    t = tt(d)
    saw = sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 14) if f * k < 9000)
    sig = saw * np.exp(-t * 7.5) * env(len(t), 0.002, 0.04)
    return lp(sig, cutoff) * vel * 0.35


def supersaw(f, t, detune=(0.994, 1.0, 1.006), maxf=5000):
    out = np.zeros_like(t)
    for dt in detune:
        ph = RNG.random() * 6.28
        for k in range(1, 40):
            if f * dt * k > maxf:
                break
            out += np.sin(2 * np.pi * f * dt * k * t + ph * k) / k
    return out / len(detune)


def pad(freqs, d, cutoff=1800, a=0.9, r=1.2, vel=0.25):
    t = tt(d + r)
    sig = sum(supersaw(f, t) for f in freqs) / max(len(freqs), 1)
    sig = lp(sig, cutoff, 2)
    e = np.minimum(1, t / a) * np.where(t > d, np.maximum(0, 1 - (t - d) / r), 1)
    return sig * e * vel


def sub(f, d, vel=0.5):
    t = tt(d)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    return np.tanh(1.4 * s) * env(len(t), 0.01, 0.08) * vel * 0.6


def kick(vel=1.0, punch=1.0):
    t = tt(0.45)
    f = 45 + 95 * np.exp(-t * 28 * punch)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 7.5)
    click = hp(RNG.standard_normal(len(t)), 3000) * np.exp(-t * 300) * 0.25
    return np.tanh(1.6 * (body + click)) * vel * 0.9


def snare(vel=0.7):
    t = tt(0.25)
    n = bp(RNG.standard_normal(len(t)), 1500, 7500) * np.exp(-t * 18)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 30)
    return (0.8 * n + 0.5 * tone) * vel * 0.6


def clap(vel=0.6):
    t = tt(0.3)
    n = bp(RNG.standard_normal(len(t)), 900, 5000)
    e = np.zeros_like(t)
    for k, off in enumerate((0, 0.011, 0.022)):
        e += (t >= off) * np.exp(-np.maximum(t - off, 0) * (140 if k < 2 else 16))
    return n * e * vel * 0.45


def hat(vel=0.3, open_=False):
    t = tt(0.25 if open_ else 0.06)
    n = hp(RNG.standard_normal(len(t)), 7500) * np.exp(-t * (12 if open_ else 70))
    return n * vel * 0.35


def shaker(vel=0.15):
    t = tt(0.08)
    n = bp(RNG.standard_normal(len(t)), 5000, 12000) * np.sin(np.pi * np.minimum(t / 0.08, 1)) ** 2
    return n * vel * 0.4


# ---------------------------------------------------------------- sfx
def _sweep_filter(x, f0, f1, q=1.2, curve=None):
    """Passe-bande à fréquence centrale variable, traité par blocs."""
    out = np.zeros_like(x)
    blk = 256
    n = len(x)
    zi = None
    for i in range(0, n, blk):
        p = i / max(n - 1, 1)
        p = curve(p) if curve else p
        fc = f0 * (f1 / f0) ** p
        bw = fc / q
        lo, hi = max(30, fc - bw / 2), min(SR / 2 - 200, fc + bw / 2)
        b, a = butter(2, [lo, hi], "band", fs=SR)
        if zi is None or len(zi) != max(len(a), len(b)) - 1:
            zi = np.zeros(max(len(a), len(b)) - 1)
        out[i:i + blk], zi = lfilter(b, a, x[i:i + blk], zi=zi)
    return out


def whoosh(d=0.6, f0=250, f1=4500, vel=0.7):
    t = tt(d)
    n = RNG.standard_normal(len(t))
    s = _sweep_filter(n, f0, f1, 0.8, curve=lambda p: np.sin(np.pi * p / 2))
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
    peak = 0.55
    e = np.where(t / d < peak, (t / d / peak) ** 2, np.exp(-((t / d - peak) / 0.22) ** 2))
    return s * e * vel * 1.6


def riser(d=1.6, vel=0.5):
    t = tt(d)
    n = _sweep_filter(RNG.standard_normal(len(t)), 300, 8000, 1.5, curve=lambda p: p ** 2)
    f = 200 * (8 ** (t / d))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15
    e = (t / d) ** 2.2
    return (n + tone) * e * vel


def impact(vel=0.9):
    t = tt(2.2)
    f = 32 + 40 * np.exp(-t * 6)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    n = lp(RNG.standard_normal(len(t)), 900) * np.exp(-t * 9) * 0.6
    return np.tanh(1.5 * (boom + n)) * vel * 0.85


def chime(f=1318.5, vel=0.35):
    t = tt(2.5)
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dcy)
            for r, a, dcy in ((1, 1, 1.6), (2.76, 0.45, 3.2), (5.4, 0.25, 5.0), (8.93, 0.12, 7)))
    return s * env(len(t), 0.002, 0.3) * vel * 0.4


def reverse_cymbal(d=1.0, vel=0.4):
    t = tt(d)
    n = hp(RNG.standard_normal(len(t)), 5000) * (t / d) ** 3
    return n * vel


def tick(vel=0.25):
    t = tt(0.03)
    return np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 200) * vel


# ---------------------------------------------------------------- mixer
class Mix:
    def __init__(self, dur):
        self.n = int(dur * SR)
        self.dry = np.zeros((self.n, 2))
        self.wet = np.zeros((self.n, 2))

    def add(self, sig, at, gain=1.0, pan=0.0, verb=0.15):
        i = int(at * SR)
        if i >= self.n:
            return
        sig = sig[: self.n - i] * gain
        l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
        st = np.stack([sig * l, sig * r], 1) * 1.414
        self.dry[i:i + len(sig)] += st
        if verb:
            self.wet[i:i + len(sig)] += st * verb

    def render(self, path, rt=2.4, fade_out=0.8, target_lufs=-14):
        t = tt(rt)
        irs = []
        for ch in range(2):
            ir = RNG.standard_normal(len(t)) * np.exp(-t * 6.9 / rt)
            ir = lp(ir, 6000)
            ir[: int(0.012 * SR)] = 0
            irs.append(ir / np.sqrt(np.sum(ir ** 2)))
        wet = np.stack([fftconvolve(self.wet[:, c], irs[c])[: self.n] for c in range(2)], 1)
        out = self.dry + wet * 0.9
        out = np.stack([hp(out[:, c], 28) for c in range(2)], 1)
        if fade_out:
            k = int(fade_out * SR)
            out[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
        out = out / (np.max(np.abs(out)) + 1e-9) * 0.9
        out = np.tanh(out * 1.3) / np.tanh(1.3)
        raw = str(path) + ".raw.wav"
        wavfile.write(raw, SR, (out * 32767 * 0.9).astype(np.int16))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-af",
                        f"loudnorm=I={target_lufs}:TP=-1.0:LRA=11", "-ar", str(SR), str(path)], check=True)
        return path
