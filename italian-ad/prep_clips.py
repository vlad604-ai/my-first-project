"""Stage 1: cut, crop to 9:16, grade each source clip -> 1242x2208 @30fps (15% zoom headroom)."""
import subprocess, sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from edl import CLIPS, PRE, FPS
SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
W, H = 1242, 2208
GRADE = ("eq=contrast=1.06:saturation=1.10,"
         "colorbalance=rs=0.035:gs=0.005:bs=-0.04:rm=0.03:gm=0.0:bm=-0.03:rh=0.02:bh=-0.02,"
         "curves=master='0/0.02 0.25/0.23 0.5/0.5 0.75/0.78 1/0.98'")
for cid, a, b, ss, cx, z0, z1, extra in CLIPS:
    f = f"{SRC}/{cid}.mp4"
    w, h = map(int, subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height","-of","csv=p=0",f]).decode().split(","))
    start = max(0.0, ss - PRE)
    length = (b - a) + 2 * PRE + 0.2
    if w > h:
        cw = int(h * 9 / 16) // 2 * 2
        x = int(min(max(cx * w - cw / 2, 0), w - cw))
        crop = f"crop={cw}:{h}:{x}:0,"
    else:
        crop = ""
    vf = f"{crop}scale={W}:{H}:flags=lanczos,fps={FPS},{GRADE}" + (f",{extra}" if extra else "") + ",format=rgb24"
    out = f"{OUT}/{cid}.mov"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{start:.3f}","-i",f,"-t",f"{length:.3f}",
                    "-vf",vf,"-an","-c:v","prores_ks","-profile:v","3","-pix_fmt","yuv422p10le",out], check=True)
    print(cid, "ok", f"start={start:.2f} len={length:.2f}")
