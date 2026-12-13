#!/usr/bin/env python3
"""Studio DOMOVA × Runway — préparation, budget, récupération et montage final.

Commandes (tout est local et gratuit ; aucune commande ne dépense de crédit Runway) :
  check                    outils locaux présents (ffmpeg, Pillow, OpenCV, polices, logos)
  prep     PLAN            prépare les photos sources pour l'envoi à Runway (orientation EXIF,
                           <= 2048 px, JPEG) et écrit taille + type MIME pour init_upload
  estimate PLAN [--balance N]
                           coût en crédits de chaque plan Runway du fichier + total, refus si > solde
  fetch    PLAN            télécharge les clips Runway terminés (champ result_url) dans clips/
  preview  PLAN            images de contrôle (JPEG) aux temps clés, sans encoder la vidéo
  assemble PLAN            montage final 1080x1920 30 fps : décor DOMOVA, textes, transitions,
                           écran final, piste muette (la musique est ajoutée par DOMOVA)

Le fichier PLAN (JSON) décrit une publicité : sa liste ordonnée de plans (photo locale animée
gratuitement, ou clip vidéo généré par Runway), les textes, les transitions et l'écran final.
Voir studio/README.md.
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "brand"))

import domova_fx as fx  # noqa: E402

# ------------------------------------------------------------------ coûts (crédits / seconde de vidéo produite)
# Relevés dans les descriptions des outils Runway MCP le 2026-12-13. "default" = modèle laissé au choix
# de Runway (seedance-2.5). Les prix peuvent changer : l'appel réel reste la référence.
COST = {
    ("default", "720p"): 30, ("default", "1080p"): 68,
    ("seedance-2.5", "480p"): 20, ("seedance-2.5", "720p"): 30, ("seedance-2.5", "1080p"): 68,
    ("seedance-2.5-draft", "480p"): 20,
    ("seedance-2.5-flash", "480p"): 13, ("seedance-2.5-flash", "720p"): 20,
    ("kling-4", "720p"): 15.7, ("kling-4", "1080p"): 23.5,
    ("kling-4-flash", "720p"): 9.4,
    ("gemini-omni-1.2-flash", "720p"): 7, ("gemini-omni-1.2-flash", "1080p"): 10,
    ("happywan", "720p"): 10, ("happywan", "1080p"): 20,
    ("ltx-2.5-fast", "720p"): 9, ("ltx-2.5-fast", "1080p"): 13,
    ("ltx-2.5-pro", "720p"): 12, ("ltx-2.5-pro", "1080p"): 17,
    ("minimax-h3-highspeed", "768p"): 6, ("minimax-h3-lite", "768p"): 4,
    ("grok-imagine-1.5-lite", "720p"): 3, ("grok-imagine-1.5-lite", "1080p"): 14,
    ("gen-4-turbo", "720p"): 5, ("gen-4-video", "720p"): 12,
}
EXTRA = {"grok-imagine-1.5-lite": 1}  # crédit fixe par image de départ


def load_plan(path):
    p = Path(path).resolve()
    plan = json.loads(p.read_text(encoding="utf-8"))
    plan["_dir"] = p.parent
    return plan


def save_plan(plan, path):
    data = {k: v for k, v in plan.items() if not k.startswith("_")}
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rel(plan, s):
    return (plan["_dir"] / s).resolve()


def runway_shots(plan):
    return [s for s in plan["shots"] if s.get("kind") == "runway"]


# ------------------------------------------------------------------ check
def cmd_check(_):
    ok = True
    for tool in ("ffmpeg", "ffprobe", "curl"):
        found = shutil.which(tool)
        print(f"{'OK ' if found else 'MANQUE'} {tool:8s} {found or ''}")
        ok &= bool(found)
    for mod in ("cv2", "PIL", "numpy"):
        try:
            __import__(mod)
            print(f"OK  {mod}")
        except ImportError:
            print(f"MANQUE {mod}")
            ok = False
    fonts = sorted(p.name for p in fx.FONTS.glob("*.ttf"))
    logos = sorted(fx.LOGOS.glob("*.png"))
    print(f"{'OK ' if fonts else 'MANQUE'} polices Jost : {', '.join(fonts)}")
    print(f"{'OK ' if logos else 'MANQUE'} logos officiels : {len(logos)} fichiers")
    sys.exit(0 if ok and fonts and logos else 1)


# ------------------------------------------------------------------ prep
def cmd_prep(a):
    plan = load_plan(a.plan)
    out = plan["_dir"] / "runway_inputs"
    out.mkdir(exist_ok=True)
    for s in runway_shots(plan):
        src = s.get("start_frame")
        if not src:
            continue
        im = ImageOps.exif_transpose(Image.open(rel(plan, src))).convert("RGB")
        im.thumbnail((2048, 2048), Image.LANCZOS)  # homothétique : aucune déformation
        dst = out / (Path(src).stem + "_runway.jpg")
        im.save(dst, "JPEG", quality=92)
        s["upload_file"] = str(dst.relative_to(plan["_dir"]))
        s["upload_size"] = dst.stat().st_size
        s["upload_mime"] = "image/jpeg"
        print(f"{s['id']:12s} {dst.name}  {im.size[0]}x{im.size[1]}  {s['upload_size']} o  image/jpeg")
    save_plan(plan, a.plan)


# ------------------------------------------------------------------ estimate
def shot_cost(s):
    model = s.get("model") or "default"
    if s.get("draft"):
        model = "seedance-2.5-draft"
    res = s.get("resolution") or ("480p" if s.get("draft") else
                                  "768p" if model.startswith("minimax") else "720p")
    rate = COST.get((model, res))
    if rate is None:
        return None, model, res
    return math.ceil(rate * float(s["duration"]) + EXTRA.get(model, 0)), model, res


def cmd_estimate(a):
    plan = load_plan(a.plan)
    total, unknown = 0, []
    print(f"{'plan':12s} {'statut':10s} {'modèle':24s} {'résol.':6s} {'durée':>5s} {'crédits':>8s}")
    for s in runway_shots(plan):
        c, model, res = shot_cost(s)
        st = s.get("status", "à faire")
        print(f"{s['id']:12s} {st:10s} {model:24s} {res:6s} {s['duration']:>5}s {c if c is not None else '?':>8}")
        if c is None:
            unknown.append(s["id"])
        elif st not in ("terminé", "done"):
            total += c
    n_clips = len(plan["shots"])
    print(f"\nReste à générer : {total} crédits  (+ éventuel stitch Runway : ~{max(1, math.ceil(plan.get('duration', 30) / 20))} crédit)")
    print(f"Montage final local (assemble) : 0 crédit — {n_clips} plans.")
    if unknown:
        print("Prix inconnu (vérifier avec list_models) :", ", ".join(unknown))
    if a.balance is not None:
        verdict = "OK" if total <= a.balance else "DÉPASSE LE SOLDE"
        print(f"Solde : {a.balance} crédits -> {verdict} (resterait {a.balance - total})")
        if total > a.balance:
            sys.exit(2)


# ------------------------------------------------------------------ fetch
def cmd_fetch(a):
    plan = load_plan(a.plan)
    out = plan["_dir"] / "clips"
    out.mkdir(exist_ok=True)
    for s in runway_shots(plan):
        url = s.get("result_url")
        if not url:
            print(f"{s['id']:12s} pas encore de result_url — ignoré")
            continue
        dst = out / f"{s['id']}.mp4"
        if dst.exists() and dst.stat().st_size > 0:
            print(f"{s['id']:12s} déjà présent")
        else:
            try:
                urllib.request.urlretrieve(url, dst)
            except Exception as e:  # noqa: BLE001
                print(f"{s['id']:12s} ÉCHEC du téléchargement ({e}). Hôte du CDN Runway probablement non autorisé "
                      f"par le réseau de cet environnement : voir studio/README.md, section Réseau.")
                continue
        s["clip"] = str(dst.relative_to(plan["_dir"]))
        print(f"{s['id']:12s} -> {s['clip']}  ({probe_duration(dst):.2f} s)")
    save_plan(plan, a.plan)


def probe_duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


# ------------------------------------------------------------------ plans vidéo (clips Runway) dans le décor
class VideoShot:
    """Clip vidéo lu image par image par ffmpeg, recadré homothétiquement (cover) dans la fenêtre 4:3
    du décor DOMOVA (framing='window') ou en plein écran 9:16 (framing='full'). Si le plan est plus
    long que le clip, la dernière image est tenue (jamais d'étirement ni d'accélération cachée)."""

    def __init__(self, path, framing="window", trim_start=0.0, fit="contain"):
        self.path, self.framing, self.trim, self.fit = str(path), framing, trim_start, fit
        self.W, self.H = (fx.WIN_W, fx.WIN_H) if framing == "window" else (fx.W, fx.H)
        self.w, self.h = self.W, self.H
        if fit == "contain":  # clip entier visible (ex. 16:9 dans la fenêtre 4:3), bandes = clip flouté
            r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                "stream=width,height", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
            vw, vh = map(int, r.stdout.strip().split(",")[:2])
            sc = min(self.W / vw, self.H / vh)
            self.w, self.h = int(vw * sc) // 2 * 2, int(vh * sc) // 2 * 2
        self.n = max(1, int((probe_duration(path) - trim_start) * fx.FPS))
        self.proc, self.cur, self.last = None, -1, None

    def _open(self, idx):
        if self.proc:
            self.proc.kill()
        vf = (f"fps={fx.FPS},scale={self.w}:{self.h}:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop={self.w}:{self.h}")  # en contain, w/h ont déjà le ratio du clip : aucun recadrage
        self.proc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-ss", f"{self.trim + idx / fx.FPS:.3f}", "-i", self.path, "-an", "-vf", vf,
             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.cur = idx - 1

    def _get(self, idx):
        idx = min(idx, self.n - 1)
        if self.proc is None or idx < self.cur or idx > self.cur + 45:
            self._open(idx)
        while self.cur < idx:
            buf = self.proc.stdout.read(self.w * self.h * 3)
            if len(buf) < self.w * self.h * 3:
                self.n = self.cur + 1  # fin réelle du fichier : on tient la dernière image
                break
            self.last = np.frombuffer(buf, np.uint8).reshape(self.h, self.w, 3)
            self.cur += 1
        if self.last is None:
            raise SystemExit(f"Impossible de lire le clip {self.path}")
        return self.last.astype(np.float32) / 255

    def _fill(self, img):
        """Clip entier : en fenêtre, posé sur le décor blanc chaud avec filets champagne ; en plein écran, bandes floutées."""
        if (self.w, self.h) == (self.W, self.H):
            return img
        oy, ox = (self.H - self.h) // 2, (self.W - self.w) // 2
        if self.framing == "window":
            bg = fx.framed_decor()[fx.WIN_TOP:fx.WIN_BOT].copy()
            bg[oy:oy + self.h, ox:ox + self.w] = img
            for y in (oy - 2, oy + self.h):
                bg[y:y + 2, ox:ox + self.w] = fx.lerp(bg[y:y + 2, ox:ox + self.w], fx.CHAMPAGNE_DARK, 0.8)
            return bg
        import cv2
        sc = max(self.W / self.w, self.H / self.h)
        big = cv2.resize(img, (int(self.w * sc) + 2, int(self.h * sc) + 2), interpolation=cv2.INTER_LINEAR)
        y0, x0 = (big.shape[0] - self.H) // 2, (big.shape[1] - self.W) // 2
        bg = cv2.GaussianBlur(big[y0:y0 + self.H, x0:x0 + self.W], (0, 0), 30) * 0.55
        bg[oy:oy + self.h, ox:ox + self.w] = img
        return bg

    def frame(self, t, dur):
        img = self._fill(self._get(int(t * fx.FPS)))
        if self.framing != "window":
            return img
        f = fx.framed_decor().copy()
        f[fx.WIN_TOP:fx.WIN_BOT] = img
        return f if (self.w, self.h) != (self.W, self.H) else fx.restore_decor(f)


def photo_shot(plan, s):
    img = fx.load_photo(rel(plan, s["src"]))
    ih, iw = img.shape[:2]
    cx, cy = s.get("center", [iw / 2, ih / 2])
    cx1, cy1 = s.get("center_end", [cx, cy])  # panoramique / bascule (ex. photo portrait : du haut vers le bas)
    zoom = s.get("zoom", [1.0, 0.93])  # 1.0 = photo entière ; poussée lente <= 10 % par défaut
    k0, k1 = (cx, cy, iw * zoom[0]), (cx1, cy1, iw * zoom[1])
    if s.get("framing", "window") == "window":
        return fx.FramedShot(img, k0, k1)
    return fx.Shot(img, (cx, cy, ih * zoom[0]), (cx1, cy1, ih * zoom[1]))


TRANSITIONS = {
    "dissolve": fx.tr_dissolve_zoom, "arch": fx.tr_arch, "whip": fx.tr_whip, "flash": fx.tr_flash,
    "slider": lambda a, b, p: fx.tr_slider(a, b, p), "dip-creme": fx.tr_dip(fx.CREME),
    "dip-bordeaux": fx.tr_dip(fx.BORDEAUX),
}


def overlays_for(s, t0, t1):
    window = s.get("framing", "window") == "window"
    ovs = [] if window else [fx.ov_grade]
    if s.get("label"):
        if window:
            ovs.append(fx.ov_label(s["label"], t0 + 0.3, t1 - 0.1, y=fx.WIN_TOP - 34, color="#AA8348", shadow=0))
        else:
            ovs.append(fx.ov_label(s["label"], t0 + 0.3, t1 - 0.1))
    if s.get("title"):
        ovs.append(fx.ov_text(s["title"], t0 + 0.35, t1 - 0.1, y=(405 if "\n" in s["title"] else 430) if window else 440,
                              size=s.get("title_size", 60), color="#111111" if window else "#FEF5E7",
                              shadow=0 if window else 0.8, weight=s.get("title_weight", "Regular")))
    chips = s.get("chips", [])
    if chips:
        step = (t1 - t0 - 0.4) / len(chips)
        for i, c in enumerate(chips):
            ovs.append(fx.ov_chip(c, t0 + 0.4 + i * step, t0 + 0.4 + (i + 1) * step - 0.05,
                                  y=fx.WIN_BOT + 85 if window else 1380,
                                  bg=fx.BORDEAUX if window else None, alpha=0.95 if window else 0.62))
    return ovs


def build_timeline(plan):
    clips, trs, t = [], [], 0.0
    for i, s in enumerate(plan["shots"]):
        tr = s.get("transition_in", "cut") if i else "cut"
        td = float(s.get("transition_dur", 0.6)) if tr != "cut" else 0.0
        start = max(0.0, t - td)
        end = start + float(s["duration"])
        if s["kind"] == "photo":
            shot = photo_shot(plan, s)
            render, framed = shot.frame, isinstance(shot, fx.FramedShot)
        elif s["kind"] == "runway":
            if not s.get("clip"):
                if s.get("placeholder_photo"):
                    print(f"[{s['id']}] clip Runway absent -> aperçu avec la photo de départ (Ken Burns local)")
                    shot = photo_shot(plan, {**s, "src": s["placeholder_photo"]})
                    render, framed = shot.frame, isinstance(shot, fx.FramedShot)
                else:
                    raise SystemExit(f"[{s['id']}] clip Runway absent : lancer la génération puis `fetch`.")
            else:
                vs = VideoShot(rel(plan, s["clip"]), s.get("framing", "window"), s.get("trim_start", 0.0), s.get("fit", "contain"))
                render, framed = vs.frame, s.get("framing", "window") == "window"
        else:
            raise SystemExit(f"type de plan inconnu : {s['kind']}")
        clips.append(fx.Clip(start, end, render, overlays_for(s, start, end), framed=framed))
        if td:
            trs.append(fx.Transition(start, start + td, TRANSITIONS[tr]))
        t = end
    e = plan.get("endcard", {})
    ed = float(e.get("duration", 2.6))
    start = t - 0.6
    clips.append(fx.Clip(start, start + ed, fx.endcard(e.get("bg", "creme"), tuple(e.get("lines", ["Votre projet commence ici."])),
                                                     e.get("cta", "DEMANDEZ VOTRE DEVIS"))))
    trs.append(fx.Transition(start, t, fx.tr_dip(fx.CREME if e.get("bg", "creme") == "creme" else fx.BORDEAUX)))
    return clips, trs, start + ed


def cmd_preview(a):
    plan = load_plan(a.plan)
    clips, trs, dur = build_timeline(plan)
    times = [round(c.start + c.dur / 2, 2) for c in clips]
    out = plan["_dir"] / "preview"
    fx.render_timeline(clips, trs, dur, None, preview_times=times, preview_dir=out)
    print(f"{len(times)} images de contrôle dans {out}  (durée totale {dur:.1f} s)")


def cmd_assemble(a):
    plan = load_plan(a.plan)
    clips, trs, dur = build_timeline(plan)
    out = plan["_dir"] / "exports" / plan.get("output", "DOMOVA_pub.mp4")
    out.parent.mkdir(exist_ok=True)
    fx.render_timeline(clips, trs, dur, out, audio_path=plan.get("audio", "silent"))
    print(f"Export : {out}  ({probe_duration(out):.2f} s, 1080x1920, 30 fps, piste muette)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    for name in ("prep", "fetch", "preview", "assemble"):
        sub.add_parser(name).add_argument("plan")
    e = sub.add_parser("estimate")
    e.add_argument("plan")
    e.add_argument("--balance", type=float)
    a = ap.parse_args()
    {"check": cmd_check, "prep": cmd_prep, "estimate": cmd_estimate, "fetch": cmd_fetch,
     "preview": cmd_preview, "assemble": cmd_assemble}[a.cmd](a)


if __name__ == "__main__":
    main()
