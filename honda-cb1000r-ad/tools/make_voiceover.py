"""Génère la voix off (Piper TTS local, voix FR masculine 'gilles', licence CC0)
puis la traite : grave (-2 demi-tons), EQ chaleur, compression, légère réverb, 48 kHz.
Usage : python3 tools/make_voiceover.py
Pour remplacer par une vraie voix : déposez vos fichiers dans public/audio/vo/ avec les mêmes noms."""
import json, subprocess, pathlib, wave
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "public/audio/vo"; OUT.mkdir(parents=True, exist_ok=True)
MODEL = ROOT / "models/fr-gilles-low.onnx"
if not MODEL.exists():  # modèle (61 Mo) non versionné : téléchargement depuis les releases Piper
    import tarfile, urllib.request, io
    url = "https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-fr-gilles-low.tar.gz"
    with tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(url).read())) as t:
        t.extractall(MODEL.parent, filter="data")
# texte affiché -> texte phonétique envoyé au moteur TTS
LINES = {
  "vo01": "Certaines machines ne vieillissent pas.",
  "vo02": "Elles gagnent en caractère.",
  "vo03": "Honda, C B mille R Spécial. Deux mille neuf.",
  "vo04": "Un quatre cylindres de neuf cent quatre-vingt-dix-huit centimètres cubes, directement dérivé de la Faïeur-blèïde.",
  "vo05": "Une boîte six rapports, une silhouette radicale, et des sensations authentiques.",
  "vo06": "Le temps passe.",
  "vo07": "Le caractère reste.",
  "vo08": "À vous, de prendre le guidon.",
}
durations = {}
def wav_len(p):
    with wave.open(str(p)) as w: return w.getnframes() / w.getframerate()

def trimmed_len(p):
    r = subprocess.run(["ffmpeg", "-i", str(p), "-af",
        "silenceremove=start_periods=1:start_threshold=-28dB,areverse,silenceremove=start_periods=1:start_threshold=-28dB",
        "-f", "wav", "-"], capture_output=True)
    return len(r.stdout)

for k, txt in LINES.items():
    raw = OUT / f"{k}_raw.wav"
    # Piper est stochastique : on génère plusieurs prises et on garde la plus nette
    # (le modèle 'low' produit parfois un murmure parasite en début de phrase courte).
    best = None
    for take in range(8):
        cand = OUT / f"{k}_take{take}.wav"
        subprocess.run(["python3", "-m", "piper", "-m", str(MODEL), "-f", str(cand),
                        "--length-scale", "1.1", "--noise-scale", "0.5", "--noise-w-scale", "0.6",
                        "--sentence-silence", "0.2"], input=txt.encode(), check=True, capture_output=True)
        score = trimmed_len(cand)
        if best is None or score < best[0]:
            best = (score, cand)
    best[1].rename(raw)
    for c in OUT.glob(f"{k}_take*.wav"): c.unlink()
    out = OUT / f"{k}.wav"
    # 16 kHz -> pitch -2 demi-tons (asetrate) en conservant le tempo, puis traitement voix "trailer"
    af = ("silenceremove=start_periods=1:start_threshold=-28dB,areverse,silenceremove=start_periods=1:start_threshold=-30dB,areverse,"
          "aresample=48000,asetrate=48000*0.8909,aresample=48000,atempo=1.1225,"
          "highpass=f=70,equalizer=f=140:t=q:w=1:g=4,equalizer=f=3200:t=q:w=1.2:g=2.5,equalizer=f=6500:t=q:w=2:g=-3,"
          "acompressor=threshold=-20dB:ratio=4:attack=5:release=120:makeup=4,"
          "aecho=0.8:0.25:38|71:0.12|0.07,alimiter=limit=0.89,apad=pad_dur=0.05")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", af, "-ac", "2", str(out)], check=True)
    raw.unlink()
    with wave.open(str(out)) as w: durations[k] = round(w.getnframes() / w.getframerate(), 3)
    print(k, durations[k], "s")
(ROOT / "src/vo-durations.json").parent.mkdir(exist_ok=True)
(ROOT / "src/vo-durations.json").write_text(json.dumps(durations, indent=2))
