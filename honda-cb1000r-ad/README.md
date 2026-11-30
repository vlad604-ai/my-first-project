# Honda CB1000R Special 2009 — publicité vidéo (Remotion)

Publicité cinématographique de 30 s (+ version 15 s) pour la vente d'une Honda CB1000R Special 2009,
entièrement codée avec **Remotion + React + TypeScript**, bande-son originale synthétisée en Python, export **FFmpeg**.

## Livrables (`out/`)

| Fichier | Format | Usage |
|---|---|---|
| `honda_cb1000r_vertical_30s.mp4` | 1080×1920, 30 fps, H.264 + AAC | Reels, TikTok, Stories |
| `honda_cb1000r_landscape_30s.mp4` | 1920×1080, 30 fps | Facebook, YouTube, annonce |
| `honda_cb1000r_vertical_15s.mp4` | 1080×1920, 15 s | publicité sponsorisée |
| `*_sans_musique.mp4` | idem | voix off + bruitages seulement (pour poser votre propre musique) |
| `honda_cb1000r_miniature_1080x1920.(png/jpg)` / `_1920x1080` | miniatures HD | couverture / vignette |

Audio normalisé à −14 LUFS (−16 LUFS pour les versions sans musique).

## Modifier prix, kilométrage, contact, caractéristiques

Tout se règle dans **`ad.config.json`** — une valeur `null` n'est pas affichée :

```jsonc
"sale":   { "price": "6 490 €", "mileage": "38 000 KM", "location": "LYON" },
"seller": { "cta": "CONTACTEZ-MOI EN MESSAGE PRIVÉ", "contact": "@mon_compte" },
"verifiedSpecs": { "power": "125 CH", "torque": "99 NM" }
```

* **Puissance** : volontairement masquée. Vérifiez la carte grise (case **P.2**) : 92 kW = 125 ch (libre),
  78 kW ≈ 106 ch (version française bridée). Elle s'affiche alors sous « ADN FIREBLADE » et sur le carton final.
* Prix / km / ville s'affichent en pastilles sur le plan final.
* Textes (`copy`), mention légale (`disclaimer`) et volumes (`audio`) sont aussi dans ce fichier.

Puis relancez le rendu :

```bash
npm install
npm run render:all        # tout (≈ 1 h sur 4 cœurs)
npm run render:v30        # une seule version : render:v30 | render:l30 | render:v15 | render:thumbs
npm run studio            # prévisualisation interactive dans le navigateur
```

## Utiliser VOS photos (fortement recommandé)

Les visuels actuels sont des **photos d'illustration** libres de droits du même modèle (or / rouge), pas la moto verte vendue.

1. Remplacez les fichiers de `assets/source/` (mêmes noms, mêmes angles : 3/4 avant, profil 3/4, profil, coque arrière, roue arrière).
2. `pip install "rembg[cpu]" pillow` puis `npm run images` (détourage IA automatique → `public/photos/`).
3. Ajustez si besoin dimensions et points d'intérêt (phare, moteur, collecteurs…) dans `src/photos.ts`.
4. Passez `disclaimer.show` à `false` si toutes les photos sont les vôtres.

## Audio

* `npm run audio` — régénère musique (dark electronic / industrial techno, 120 BPM) et sound design
  (démarreur, ralenti, montées en régime, passages Doppler, whooshs, impacts, coupure musicale avant le slogan).
* `npm run voice` — régénère la voix off (Piper TTS local, voix masculine FR, grave + compression + réverb).
  Pour une vraie voix d'acteur : déposez `vo01.wav … vo08.wav` dans `public/audio/vo/` (le texte de chaque
  fichier est dans `tools/make_voiceover.py`) puis mettez à jour `src/vo-durations.json`.

## Structure

```
ad.config.json            configuration éditable
src/Root.tsx              compositions (Vertical30, Landscape30, Vertical15, miniatures)
src/Ad.tsx                montage, calage voix off, ducking musique
src/scenes/               S1 allumage · S2 révélation · Macro (S3 moteur / S4 détails) · S5 route · S6 héros · S7 final
src/components/           Photo (caméra virtuelle, balayage lumineux, liseré, reflet), FX (hangar, fumée, grain…), City, Type
tools/                    make_audio.py · make_voiceover.py · prepare_images.py · render_all.sh
assets/source/            photos originales · assets/CREDITS.md (licences)
```
