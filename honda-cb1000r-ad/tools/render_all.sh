#!/usr/bin/env bash
# Rendu de tous les livrables dans out/ :
#   honda_cb1000r_vertical_30s.mp4   1080x1920
#   honda_cb1000r_landscape_30s.mp4  1920x1080
#   honda_cb1000r_vertical_15s.mp4   1080x1920
#   miniatures (vertical + paysage)
#   variantes « sans musique » (voix + sound design) : *_sans_musique.mp4
# Usage : bash tools/render_all.sh [Vertical30|Landscape30|Vertical15|thumbs]   (sans argument = tout)
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out
ONLY="${1:-all}"

render() { # composition fichier
  local comp="$1" name="$2"
  if [[ "$ONLY" != "all" && "$ONLY" != "$comp" ]]; then return; fi
  echo "== $comp -> out/$name.mp4"
  npx remotion render src/index.ts "$comp" "out/$name.raw.mp4" --codec=h264 --crf=17 \
    --pixel-format=yuv420p --audio-codec=aac --audio-bitrate=320k --log=error
  # normalisation du volume pour les réseaux sociaux (-14 LUFS, crête -1.5 dBTP), vidéo copiée sans ré-encodage
  ffmpeg -y -loglevel error -i "out/$name.raw.mp4" -c:v copy -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 \
    -c:a aac -b:a 320k -movflags +faststart "out/$name.mp4"
  # variante sans musique (piste audio seule re-rendue, puis remplacée)
  npx remotion render src/index.ts "$comp" "out/$name.nomusic.wav" --codec=wav --props='{"music":false}' --timeout=120000 --log=error
  ffmpeg -y -loglevel error -i "out/$name.mp4" -i "out/$name.nomusic.wav" -map 0:v -map 1:a -c:v copy \
    -af loudnorm=I=-16:TP=-1.5 -ar 48000 -c:a aac -b:a 320k -movflags +faststart "out/${name}_sans_musique.mp4"
  rm -f "out/$name.raw.mp4" "out/$name.nomusic.wav"
}

render Vertical30 honda_cb1000r_vertical_30s
render Landscape30 honda_cb1000r_landscape_30s
render Vertical15 honda_cb1000r_vertical_15s

if [[ "$ONLY" == "all" || "$ONLY" == "thumbs" ]]; then
  npx remotion still src/index.ts ThumbnailVertical out/honda_cb1000r_miniature_1080x1920.png --frame=95 --log=error
  npx remotion still src/index.ts ThumbnailLandscape out/honda_cb1000r_miniature_1920x1080.png --frame=95 --log=error
  ffmpeg -y -loglevel error -i out/honda_cb1000r_miniature_1080x1920.png -q:v 2 out/honda_cb1000r_miniature_1080x1920.jpg
  ffmpeg -y -loglevel error -i out/honda_cb1000r_miniature_1920x1080.png -q:v 2 out/honda_cb1000r_miniature_1920x1080.jpg
fi
ls -la out
