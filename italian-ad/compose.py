"""Stage 2: assemble prepared clips with smooth Ken-Burns zooms, beat-synced dissolves,
animated typography and end card; pipe frames to ffmpeg with the music."""
import subprocess, sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from edl import CLIPS, PRE, FPS, DUR, SCENE_CUTS

PREP, FONTS, MUSIC, OUT = sys.argv[1:5]
PREVIEW = len(sys.argv) > 5 and sys.argv[5] == "preview"
W, H = 1080, 1920
PW, PH = 1242, 2208
NF = int(round(DUR * FPS))

def font(name, size): return ImageFont.truetype(os.path.join(FONTS, name), size)
SERIF_I = "PlayfairDisplay-600i.ttf"; SERIF_I5 = "PlayfairDisplay-500i.ttf"
SANS = "Montserrat-600.ttf"; SANS5 = "Montserrat-500.ttf"; SANS7 = "Montserrat-700.ttf"
GOLD = (222, 184, 120); CREAM = (255, 248, 236)

def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ease_io(x):  x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

# ---------------------------------------------------------------- clip readers
class Reader:
    def __init__(self, path):
        self.p = subprocess.Popen(["ffmpeg","-v","error","-i",path,"-f","rawvideo","-pix_fmt","rgb24","-"],
                                  stdout=subprocess.PIPE, bufsize=PW*PH*3*2)
        self.idx = -1; self.frame = None
    def get(self, i):
        while self.idx < i:
            buf = self.p.stdout.read(PW * PH * 3)
            if len(buf) < PW * PH * 3: break     # hold last frame
            self.frame = np.frombuffer(buf, np.uint8).reshape(PH, PW, 3); self.idx += 1
        return self.frame

readers = {c[0]: Reader(f"{PREP}/{c[0]}.mov") for c in CLIPS}

def clip_frame(c, t):
    cid, a, b, ss, cx, z0, z1, _ = c
    start_out = a - PRE                      # prepared file begins PRE before the cut (or at src 0)
    off = min(PRE, ss)                       # actual handle available
    local = t - a + off
    arr = readers[cid].get(max(0, int(round(local * FPS))))
    # smooth float-precision zoom (ken burns), relative to clip's own on-screen span
    u = ease_io((t - a) / max(b - a, 1e-6))
    z = z0 + (z1 - z0) * u
    # z=1 -> show 1080x1920 region scaled from the 1242x2208 frame at 1/1.15 ; zoom crops further
    # z=1 shows the whole prepared frame (downscaled = sharp); z up to 1.15 stays >= native res
    cw, ch = PW / z, PH / z
    x0 = (PW - cw) / 2; y0 = (PH - ch) / 2
    im = Image.fromarray(arr).resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    return np.asarray(im, dtype=np.float32)

# ---------------------------------------------------------------- static layers
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * 0.48) / (H * 0.68)) ** 2)
VIGNETTE = (1 - 0.42 * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None]
# soft dark band behind titles (lower-middle), used with text alpha
band = np.exp(-((yy - 1270) / 330) ** 2) * 0.55
BAND = band[..., None]
END_SHADE = (0.88 - 0.55 * np.exp(-((yy - 1240) / 430) ** 2))[..., None]
rng = np.random.default_rng(7)
GRAIN = [rng.normal(0, 4.0, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]

# ---------------------------------------------------------------- typography
def text_img(txt, fnt, fill, tracking=0, shadow=True):
    """Render text (with optional letter tracking) into an RGBA image with a soft shadow."""
    asc, desc = fnt.getmetrics()
    widths = [fnt.getlength(ch) for ch in txt]
    tw = int(sum(widths) + tracking * (len(txt) - 1)) + 4
    th = asc + desc + 4
    pad = 40
    im = Image.new("RGBA", (tw + 2 * pad, th + 2 * pad), (0, 0, 0, 0))
    def draw_to(d, col):
        x = pad
        for ch, w in zip(txt, widths):
            d.text((x, pad), ch, font=fnt, fill=col); x += w + tracking
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); draw_to(ImageDraw.Draw(sh), (0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(14)); im = Image.alpha_composite(im, sh)
        sh2 = Image.new("RGBA", im.size, (0, 0, 0, 0)); draw_to(ImageDraw.Draw(sh2), (0, 0, 0, 120))
        sh2 = sh2.filter(ImageFilter.GaussianBlur(3)); im = Image.alpha_composite(im, sh2)
    d = ImageDraw.Draw(im); draw_to(d, fill + (255,))
    return np.asarray(im, dtype=np.float32), pad

class Layer:
    """A text element with in/out timing and a rise+fade+unblur animation."""
    def __init__(self, txt, fnt, fill, cy, t_in, t_out, tracking=0, rise=46, dur_in=0.55, dur_out=0.35, shadow=True):
        self.img, self.pad = text_img(txt, fnt, fill, tracking, shadow)
        self.cy, self.t_in, self.t_out, self.rise, self.di, self.do = cy, t_in, t_out, rise, dur_in, dur_out
    def alpha_off(self, t):
        if t < self.t_in or t > self.t_out + self.do: return 0, 0
        a_in = ease_out((t - self.t_in) / self.di)
        a_out = 1 - ease_io((t - self.t_out) / self.do) if t > self.t_out else 1
        dy = (1 - a_in) * self.rise - (1 - a_out) * 18
        return a_in * a_out, dy
    def draw(self, frame, t):
        a, dy = self.alpha_off(t)
        if a <= 0.001: return 0
        h, w = self.img.shape[:2]
        x0 = (W - w) // 2; y0 = int(round(self.cy - h / 2 + dy))
        ys, ye = max(0, y0), min(H, y0 + h); xs, xe = max(0, x0), min(W, x0 + w)
        src = self.img[ys - y0:ye - y0, xs - x0:xe - x0]
        al = src[..., 3:4] / 255.0 * a
        frame[ys:ye, xs:xe] = frame[ys:ye, xs:xe] * (1 - al) + src[..., :3] * al
        return a

class Rule:
    """Thin gold line that draws outward from the centre."""
    def __init__(self, cy, half, t_in, t_out):
        self.cy, self.half, self.t_in, self.t_out = cy, half, t_in, t_out
    def draw(self, frame, t):
        if t < self.t_in or t > self.t_out + 0.35: return
        g = ease_out((t - self.t_in) / 0.7)
        a = 1 - ease_io((t - self.t_out) / 0.35) if t > self.t_out else 1
        hw = int(self.half * g)
        if hw < 1: return
        y = self.cy
        seg = frame[y - 1:y + 2, W // 2 - hw:W // 2 + hw]
        frame[y - 1:y + 2, W // 2 - hw:W // 2 + hw] = seg * (1 - 0.9 * a) + np.array(GOLD, np.float32) * 0.9 * a

class Button:
    def __init__(self, txt, cy, t_in):
        f = font(SANS7, 40)
        tw = int(sum(f.getlength(c) for c in txt) + 5 * (len(txt) - 1))
        bw, bh = tw + 120, 112
        pad = 40
        im = Image.new("RGBA", (bw + 2 * pad, bh + 2 * pad), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([pad, pad + 8, pad + bw, pad + bh + 8], 56, fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(16)))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([pad, pad, pad + bw, pad + bh], 56, fill=GOLD + (255,))
        asc, desc = f.getmetrics(); x = pad + 60; y = pad + (bh - asc - desc) // 2 + 2
        for c in txt:
            d.text((x, y), c, font=f, fill=(38, 24, 14, 255)); x += f.getlength(c) + 5
        self.img = np.asarray(im, np.float32); self.cy = cy; self.t_in = t_in
    def draw(self, frame, t):
        if t < self.t_in: return
        p = (t - self.t_in) / 0.5
        a = ease_out(p)
        s = 0.86 + 0.14 * (1 - (1 - min(p, 1)) ** 3) + 0.035 * math.sin(min(p, 1) * math.pi)  # pop
        # gentle breathing after it lands
        if p > 1: s = 1 + 0.018 * math.sin((t - self.t_in - 0.5) * 2 * math.pi / 1.0)
        img = self.img
        if abs(s - 1) > 1e-3:
            h, w = img.shape[:2]
            img = np.asarray(Image.fromarray(img.astype(np.uint8), "RGBA").resize((int(w * s), int(h * s)), Image.BICUBIC), np.float32)
        h, w = img.shape[:2]; x0 = (W - w) // 2; y0 = int(self.cy - h / 2)
        al = img[..., 3:4] / 255.0 * a
        frame[y0:y0 + h, x0:x0 + w] = frame[y0:y0 + h, x0:x0 + w] * (1 - al) + img[..., :3] * al

NB = " "  # French narrow no-break space before ? !
TITLE = font(SERIF_I, 104); TITLE_S = font(SERIF_I5, 96)
LABEL = font(SANS, 30)
layers = []
def title(l1, l2, t0, t1, label=None, cy=1230):
    if label:
        layers.append(Layer(label, LABEL, GOLD, cy - 150, t0, t1, tracking=9, rise=20, dur_in=0.6))
        layers.append(Rule(cy - 112, 70, t0 + 0.1, t1))
    layers.append(Layer(l1, TITLE, CREAM, cy - 10, t0 + 0.12, t1, rise=50))
    layers.append(Layer(l2, TITLE, CREAM, cy + 124, t0 + 0.30, t1, rise=50))

title("Et si vous partiez", f"en Italie{NB}?", 0.45, 3.70, label="PARIS")
title("Des saveurs", "qui font voyager", 4.40, 8.75, label="CUCINA ITALIANA")
title("Un moment", "à partager", 9.40, 14.75, label="FATTO A MANO")
# end card
END_T = 15.40
layers.append(Layer("RISTORANTE ITALIANO", LABEL, GOLD, 1010, END_T, 99, tracking=9, rise=20, dur_in=0.6))
layers.append(Rule(1050, 80, END_T + 0.1, 99))
layers.append(Layer("Retrouvez-nous", TITLE, CREAM, 1140, END_T + 0.12, 99, rise=50))
layers.append(Layer("à Paris", TITLE, CREAM, 1266, END_T + 0.30, 99, rise=50))
button = Button("RÉSERVEZ VOTRE TABLE", 1462, 16.15)

def text_strength(t):
    s = 0
    for L in layers:
        if isinstance(L, Layer): s = max(s, L.alpha_off(t)[0])
    return s

# ---------------------------------------------------------------- render loop
enc = None
if not PREVIEW:
    enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),
        "-i","-","-i",MUSIC,"-map","0:v","-map","1:a",
        "-c:v","libx264","-preset","slow","-crf","16","-profile:v","high","-level","4.2","-pix_fmt","yuv420p",
        "-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
        "-c:a","aac","-b:a","256k","-ar","48000","-movflags","+faststart","-t",f"{DUR}",OUT], stdin=subprocess.PIPE)

cuts = [c[1] for c in CLIPS[1:]]
preview_times = [0.3, 1.5, 2.6, 3.2, 4.15, 5.0, 6.2, 7.0, 8.2, 10.0, 12.0, 14.0, 15.9, 16.6, 18.0, 19.8]
frames_to_do = [int(t * FPS) for t in preview_times] if PREVIEW else range(NF)
for fi in frames_to_do:
    t = fi / FPS
    # which clip(s)
    ci = max(i for i, c in enumerate(CLIPS) if c[1] <= t + 1e-9)
    frame = clip_frame(CLIPS[ci], t)
    # dissolve around cuts: centred on the cut
    for k, cut in enumerate(cuts):
        half = 0.22 if cut in SCENE_CUTS else 0.08
        if cut - half <= t < cut + half:
            m = ease_io((t - (cut - half)) / (2 * half))
            prev_c, next_c = CLIPS[k], CLIPS[k + 1]
            fa = clip_frame(prev_c, t) if ci == k + 1 else frame
            fb = frame if ci == k + 1 else clip_frame(next_c, t)
            frame = fa * (1 - m) + fb * m
            if cut in SCENE_CUTS:   # subtle warm light bloom on scene changes
                frame = frame + (1 - abs(2 * m - 1)) * np.array([26, 16, 4], np.float32)
    frame *= VIGNETTE
    s = text_strength(t)
    if t >= END_T - 0.4:
        e = ease_io((t - (END_T - 0.4)) / 0.8)
        frame *= (1 - e * (1 - END_SHADE))
    elif s > 0:
        frame *= (1 - BAND * s)
    for L in layers: L.draw(frame, t)
    button.draw(frame, t)
    # fine film grain
    g = GRAIN[fi % len(GRAIN)]
    frame += np.kron(g, np.ones((2, 2), np.float32))[..., None]
    # fade in from black at the very start
    if t < 0.25: frame *= ease_io(t / 0.25)
    out = np.clip(frame, 0, 255).astype(np.uint8)
    if PREVIEW:
        Image.fromarray(out).save(f"{OUT}_{t:05.2f}.jpg", quality=88)
    else:
        enc.stdin.write(out.tobytes())
        if fi % 60 == 0: print(f"frame {fi}/{NF}", flush=True)
if enc:
    enc.stdin.close(); enc.wait()
print("done")
