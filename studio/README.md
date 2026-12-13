# Studio vidéo DOMOVA × Runway

Pipeline de production des publicités DOMOVA : **Runway** génère les plans animés (connecteur MCP),
le **studio local** (`studio/studio.py` + `brand/domova_fx.py`) assemble la pub finale aux couleurs
DOMOVA (décor arche champagne, logo officiel, textes Jost, AVANT/PENDANT/APRÈS, écran final, @domova.btp).
Le montage local est gratuit : seuls les plans générés par Runway consomment des crédits.

## 1. Diagnostic de la connexion Runway (13/12/2026)

| Point | Résultat |
|---|---|
| Authentification MCP | OK, connecté |
| Espace de travail | « Vladislav » (personnel, admin), un seul espace |
| Forfait / crédits | Standard, **625 crédits** (0 acheté) |
| Modèles bloqués par le forfait | aucun (`modelUpgradeRequirements` vide) |
| Brand Kit Runway | aucun (le forfait en autorise 1) |
| Workflows Runway | aucun |
| Assets | uniquement les exemples Runway par défaut |
| Dépréciation | GPT Image 2 arrêté le 10/02/2027 (on ne s'en sert pas) |

**Réseau de cet environnement** : l'envoi à Runway passe par `*.amazonaws.com`. Les vidéos générées sont
servies par `dnznrvs05pmza.cloudfront.net`, autorisé le 13/12/2026 avec l'accord de l'utilisateur
(environnement personnel « my-first-project (images) »). Les autres hôtes CloudFront de Runway restent fermés.

**Format des clips** : Gemini Omni Flash ne propose pas le 4:3 et rend du 16:9 (1280×720) à partir d'une
photo 4:3. Le studio pose alors le clip **entier** dans la fenêtre, sur le décor blanc chaud (`fit: contain`,
par défaut) ; `"fit": "cover"` remplit la fenêtre en recadrant les côtés.

## 2. Outils Runway réellement disponibles

Génération
- `generate_video` — texte→vidéo, **photo→vidéo** (`startFrame`), vidéo→vidéo. 9:16, 4:3, 16:9… 34 modèles disponibles sur ce compte (Seedance 2.5 par défaut, Kling 4, Veo 3.1, Gen-4.5…).
- `generate_multishot_video` — 3 à 5 scènes enchaînées en un seul rendu (Kling 3.0), 5/10/15 s, 9:16 possible.
- `generate_image` — création/retouche d'images (Nano Banana 3, GPT Image 2.6, Seedream…).
- `generate_3d_model` — objet 3D GLB (pas une animation de rendu 3D existant).
- `generate_talking_video`, `create_character`, `list_characters` — personnage/porte-parole qui parle.
- `generate_speech`, `generate_music`, `generate_sound_effect` — voix off, musique, bruitages.
- `create_ad` (+ `get_agent_run`, `answer_agent_run`, `show_agent_run`) — **Ad Director** : Runway planifie, génère et assemble une pub complète pour Meta/TikTok/Google/LinkedIn en posant des questions ; facturé au fur et à mesure.

Retouche / finition
- `edit_video` — retouche ciblée (Aleph 2.0, 28 cr/s) ; `mediakit-reframe-vertical` = recadrage 16:9 → 9:16 qui suit le sujet (~31,5 cr/min).
- `expand_video` — agrandir le cadre (ex. 16:9 → 9:16) en générant les bords (28 cr/s).
- `upscale_video` (4K), `enhance_frame_rate`, `convert_video_to_hdr`, `remove_video_background`, `upscale_image`, `remove_image_background`.
- `stitch_videos` — coller 2–20 clips (coupe ou fondu), 1 crédit / 20 s.
- `add_audio_to_video` — poser voix/musique sur une vidéo, 1 crédit / 20 s.
- `localize_ad`, `translate_video_audio`, `separate_audio`.

Organisation / automatisation
- `init_upload` → `complete_upload` — envoyer photos/vidéos/rendus 3D (gratuit).
- `list_recent`, `get_task`, `list_models`, `get_model`, `whoami`, `show_plans_and_credits`.
- `list_workflows`, `get_workflow`, `create_workflow`, `validate_workflow_graph`, `save_workflow_version`, `run_workflow` — pipelines Runway réutilisables (nœuds).
- `list_brand_kits`, `get_brand_kit` — lecture seule : un Brand Kit se crée dans l'app Runway.

**Ce que Runway MCP ne fait pas** : pas de calques texte/titres, pas de découpe (trim), pas de split-screen,
pas de modèle de montage. D'où le studio local pour la finition DOMOVA.

## 3. Coûts indicatifs (photo → vidéo)

| Option | Crédits / s | Clip 5 s | Remarque |
|---|---|---|---|
| Défaut Runway (Seedance 2.5, 720p) | 30 | 150 | meilleure qualité, choix automatique |
| Seedance 2.5, 1080p | 68 | 340 | |
| Seedance 2.5 Flash 720p | 20 | 100 | même famille, plus rapide |
| Kling 4 Flash 720p | 9,4 | 47 | |
| Gemini Omni 1.2 Flash 720p | 7 | 35 | |
| MiniMax H3 Lite 768p | 4 | 20 | entrée de gamme |
| Gen-4 Turbo 720p | 5 | 25 | |
| Multi-plans (Kling 3.0) | — | — | prix non publié dans l'outil : vérifier avant |
| Ad Director (`create_ad`) | variable | — | messages + générations facturés en cours de route |

Avec 625 crédits : ~4 plans de 5 s au défaut, ou ~30 plans de 5 s en Gemini Omni Flash.
`python3 studio/studio.py estimate PLAN --balance 625` calcule le budget d'un projet avant tout lancement.

## 4. Fichier de projet (plan JSON)

Un fichier par publicité, dans le dossier du chantier (exemple : `chantiers/comptoir-accueil/plan_runway_B15.json`).

```jsonc
{
  "output": "DOMOVA_<chantier>_B_tiktok_15s.mp4",
  "audio": "silent",                 // piste muette : la musique est ajoutée par DOMOVA
  "shots": [
    { "id": "hook", "kind": "runway",          // plan animé par Runway
      "start_frame": "sources/3_apres.jpg",    // photo de départ
      "placeholder_photo": "sources/3_apres.jpg", // aperçu tant que le clip n'existe pas
      "ratio": "4:3", "duration": 4,           // 4:3 = photo entière dans la fenêtre DOMOVA
      "model": null, "resolution": "720p",     // null = choix Runway (défaut)
      "prompt": "Slow dolly-in… camera movement only, nothing added or changed…",
      "framing": "window",                     // "window" (décor DOMOVA) ou "full" (plein écran 9:16)
      "title": "CE COMPTOIR ?", "label": "RÉALISATION DOMOVA", "chips": ["…"],
      "status": "à faire", "task_id": null, "result_url": null, "clip": null },
    { "id": "avant", "kind": "photo", "src": "sources/1_avant.jpg", "duration": 3.2,
      "transition_in": "whip", "transition_dur": 0.3, "label": "AVANT", "zoom": [1.0, 0.93] }
  ],
  "endcard": { "bg": "bordeaux", "lines": ["Votre projet commence ici."], "cta": "DEMANDEZ VOTRE DEVIS" }
}
```

Transitions : `cut`, `dissolve`, `arch` (révélation signature), `whip`, `flash`, `slider`, `dip-creme`, `dip-bordeaux`.

## 5. Déroulé d'une production

1. **Analyse** des photos/vidéos/rendus 3D reçus → angle marketing → versions B (15 s) et C (30 s) en priorité.
2. **Plan JSON** : quels plans restent des photos (gratuit) et lesquels sont animés par Runway.
3. `studio.py preview PLAN` → images de contrôle avec les photos en attente (gratuit).
4. `studio.py estimate PLAN --balance <solde>` → **budget soumis à ton accord**.
5. Après accord : `studio.py prep PLAN`, envoi des photos (`init_upload` → curl → `complete_upload`), puis `generate_video` par plan (`startFrame` + prompt). `task_id` / `result_url` sont notés dans le plan.
6. `studio.py fetch PLAN` → clips locaux ; contrôle visuel de chaque clip (aucun élément inventé).
7. `studio.py assemble PLAN` → MP4 final 1080×1920, 30 fps, H.264, piste muette, dans `exports/`.
8. Textes réseaux (accroche, descriptions TikTok/Instagram, hashtags, CTA) dans `TEXTES_RESEAUX.md`.

## 6. Règles de prompt pour photos de chantier

Le chantier réel ne doit jamais être modifié. Chaque prompt :
- décrit **uniquement un mouvement de caméra** (dolly-in lent, travelling latéral, légère orbite, révélation verticale) ;
- précise « architecture, matériaux et finitions identiques à la photo, rien d'ajouté ni de retiré » ;
- pas de personnes ajoutées, pas de changement de lumière ou de saison ;
- format 4:3 pour la fenêtre DOMOVA (photo entière visible), 9:16 seulement si demandé ;
- chaque clip est vérifié image par image avant d'entrer dans le montage ; un clip qui invente est rejeté.

Rendus 3D : même logique (startFrame = rendu, mouvement de caméra cinématographique) ; le rendu étant
déjà une projection, on peut tolérer un mouvement plus ample (orbite, survol), en le signalant comme
« projet » dans les textes et jamais comme réalisation terminée.
