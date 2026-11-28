# DOMOVA — Modèle de montage vidéo

Référence permanente pour toutes les vidéos DOMOVA (TikTok, Instagram Reels, Facebook Reels).
Objectif de chaque vidéo : que le spectateur se dise **« Je veux que DOMOVA réalise mes travaux. »**

---

## 1. Identité visuelle (valeurs relevées sur la charte officielle)

| Rôle | Couleur | Hex | Usage |
|---|---|---|---|
| Principale | Bordeaux / lie-de-vin | `#4A1420` | Logo, petites touches, titres, écran final |
| Principale sombre | Bordeaux profond | `#2E0B14` | Fond d'écran final premium (avec logo or) |
| Secondaire | Beige crème | `#F3E9DC` | Fonds de cartons, écran final clair |
| Accent | Doré champagne | `#C9A46A` | Filets fins, détails (sur fond sombre) |
| Accent sur fond clair | Doré champagne foncé | `#AA8348` | Filets et détails sur fond crème |
| Contraste | Noir | `#111111` | Fonds, ombres de texte |
| Lisibilité | Blanc cassé | `#FEF5E7` | Texte principal à l'écran |

**Règle d'or du bordeaux** : jamais dominant. Maximum ~10 % de la surface sur une séquence chantier.
Les images réelles (matériaux, lumière naturelle, finitions) restent la star.

**Logo** : symbole de l'arche + « DOMOVA » en capitales très espacées + baseline « CONSTRUCTION · RÉNOVATION · AMÉNAGEMENT ».
Fichiers officiels uniquement (`brand/logos/`), mise à l'échelle homothétique, jamais déformé, recoloré hors déclinaisons officielles, ni recadré.
Déclinaisons officielles : bordeaux sur crème · crème/or sur bordeaux · or sur bordeaux profond · noir sur crème · blanc sur bordeaux.
Sur vidéo de chantier : version **blanche** ou **crème/or**, avec une ombre très douce si le fond est clair.

**Typographie** : **Jost** (`brand/fonts/`, licence libre OFL), la même famille géométrique que le logo.
- Titres courts : Jost Regular/Medium en capitales, interlettrage large (≈ 0,3 em).
- Textes : Jost Regular, casse normale.
- Petites étiquettes (AVANT / APRÈS, CTA) : Jost Medium, capitales espacées, en doré.

**Réseaux (confirmé)** : **@domova.btp** sur Instagram, TikTok et WhatsApp — présent sur chaque écran final (icônes + identifiant) et dans chaque description / appel à l'action.
**À confirmer** : site `domova.fr`, mention « Tous corps d'état ».

## 2. Signature DOMOVA (éléments récurrents qui rendent les vidéos reconnaissables)

1. **La révélation par l'arche** (signature principale, tirée du logo) : le résultat APRÈS apparaît à travers une arche aux proportions du logo qui s'agrandit jusqu'à remplir l'écran, cernée d'un fin contour doré. À utiliser une fois par vidéo, au moment de la révélation.
2. **Le filet champagne** : une fine ligne dorée (2–3 px) qui se trace horizontalement pour introduire un titre ou séparer des informations (repris de la charte : van, panneau de chantier, devis).
3. **Le volet bordeaux** : transition secondaire, un volet vertical bordeaux très fin (≈ 6 px) qui balaie l'écran.
4. **Étiquettes AVANT / APRÈS** : petites capitales espacées, en doré, coin supérieur gauche, comme sur la grille Instagram de la charte.
5. **Texte** : apparition en fondu + légère montée (8–12 px, 300–400 ms), ombre douce, jamais d'effets « néon » ou rebonds.
6. **Écran final (2 s)** : fond crème `#F3E9DC` (logo bordeaux) ou bordeaux `#4A1420` (logo crème/or) ; logo vertical centré, filet champagne, « Votre projet commence ici. », « DEMANDEZ VOTRE DEVIS » en doré, rangée d'icônes Instagram · TikTok · WhatsApp + @domova.btp. Aperçus : `brand/apercus/`.
7. **Étalonnage** : naturel, légèrement chaud, contraste doux, noirs profonds sans écrasement. Aucune modification du résultat réel.

## Ressources de marque (`brand/`)

- `charte_logos.png`, `charte_applications.jpg` : charte d'origine.
- `logos/` : 20 PNG transparents (4 formes × 5 déclinaisons) extraits de la charte par `extract_logos.py`, sans redessiner le logo.
  Formes : `logo-vertical`, `logo-horizontal-baseline`, `logo-horizontal`, `arche`.
- `fonts/` : Jost Light / Regular / Medium / SemiBold.
- À remplacer par les fichiers sources vectoriels (SVG / AI / PDF) dès réception pour une netteté maximale.

## Cadrage et son (retours client)

- **Photos entières par défaut** : les photos de chantier sont en grand angle, il faut tout voir. Mise en page « fenêtre » : la photo occupe toute la largeur (1080 × 810 pour du 4:3), centrée, avec un filet champagne en haut et en bas. Zooms de détail modérés uniquement.
- **Décor DOMOVA autour de la photo (validé)** : fond blanc chaud `#FCFAF7` ; grande arche au double filet champagne (proportions du logo) qui encadre l'écran, avec sa ligne de base ; logo horizontal bordeaux en haut dans l'arche ; titres en noir sous le logo ; étiquette AVANT / PENDANT / APRÈS en doré juste au-dessus de la photo ; puces de savoir-faire bordeaux sous la photo ; rangée Instagram · TikTok · WhatsApp @domova.btp et baseline « CONSTRUCTION · RÉNOVATION · AMÉNAGEMENT » en bas. Le décor reste fixe : seules les photos bougent et les transitions restent dans la fenêtre photo (`framed_decor()` dans `brand/domova_fx.py`).
- **Pas de musique** : export avec une piste muette, la musique est ajoutée par DOMOVA dans l'application. Pas d'effets sonores sauf demande.
- **Formats préférés** : TikTok rythmé (15 s) et publicité commerciale (30 s).

## 3. Format technique

- 1080 × 1920 (9:16), 30 fps, H.264 High, CRF 18, yuv420p, AAC 192 kbps, `+faststart`.
- Durées : 15 s, 20 s ou 30 s.
- Zones de sécurité : garder textes et logo hors des 220 px du haut et des 380 px du bas (interfaces TikTok/Reels), marges latérales 90 px.
- Photos fixes animées par un zoom lent très léger dans la fenêtre (≤ 10 %), jamais d'extrapolation d'image.

## 4. Structure de base (20 s — indicative)

| Temps | Séquence | Contenu |
|---|---|---|
| 0–3 s | Accroche | Plan le plus fort + texte court (ex. « Vous n'allez pas reconnaître cet appartement. ») |
| 3–7 s | Avant | État initial, étiquette AVANT |
| 7–13 s | Travaux | Étapes en montage rythmé (calé sur le tempo) |
| 13–18 s | Révélation | Révélation par l'arche → résultat, ralenti / zoom lent sur les finitions |
| 18–20 s | Signature | Logo + CTA |

À adapter selon les images reçues (15 s : accroche/avant 4 s, travaux 4 s, révélation 5 s, fin 2 s ; 30 s : séquence détails/finitions en plus).

## 5. Les trois versions par chantier

| | A — Cinématique premium | B — TikTok viral | C — Publicité commerciale |
|---|---|---|---|
| Rythme | Lent, plans 2–3 s | Rapide, plans 0,3–0,8 s sur les beats | Moyen, plans 1–1,5 s |
| Musique | Ambient / piano / cordes immersives | Son tendance, drop au moment de la révélation | Corporate moderne, positif |
| Transitions | Fondus, révélation par l'arche, zooms lents | Coupes sur le beat, whip pans, match cuts | Coupes nettes, volet bordeaux |
| Texte | 2–3 mots max par carton | Accroche forte + 1 punchline | Savoir-faire listé (ex. « Électricité · Plomberie · Menuiserie ») |
| Fin | Logo + baseline | Logo + « Abonne-toi pour la suite » | Logo + « Demandez votre devis » + domova.fr |

## 6. Livrables pour chaque vidéo

1. Accroche (premières secondes)
2. Textes intégrés au montage (avec timecodes)
3. Phrase de conclusion avec logo
4. Description TikTok
5. Description Instagram
6. Hashtags
7. Appel à l'action
8. Fichier MP4 final

Banque d'accroches / CTA :
- « Vous avez un projet de rénovation ? Confiez-le à DOMOVA. »
- « De l'idée à la réalisation, nous donnons vie à vos projets. »
- « Un espace repensé, un résultat transformé. »
- « Chaque détail compte. Chaque finition aussi. »
- « Votre projet commence ici. »

## 7. Règles impératives

- Ne jamais inventer de travaux absents des images ; ne jamais retoucher artificiellement un résultat.
- Respecter proportions et architecture des pièces (pas d'étirement, pas de recadrage déformant).
- Peu de texte. Qualité visuelle > quantité d'effets. Pas de transitions datées (étoiles, cube 3D, page qui tourne…).
- Bordeaux jamais dominant. Logo jamais déformé.
- Toujours adapter le montage aux images reçues ; si une image manque pour un effet, changer d'effet plutôt que générer du faux chantier.

## 8. Workflow à chaque nouvel envoi

1. Analyser toutes les images / vidéos.
2. Repérer les plans les plus forts (avant spectaculaire, détails de finition, lumière).
3. Choisir l'angle marketing.
4. Proposer les 3 concepts (A / B / C).
5. Choisir transitions et musiques.
6. Monter.
7. Rédiger textes et descriptions.
8. Exporter les MP4.

## 9. Musique

Les musiques doivent être libres de droits ou issues des bibliothèques intégrées de TikTok / Instagram.
Pour les sons tendance protégés : livrer la vidéo avec une piste libre de droits calée au même tempo, puis remplacer le son directement dans l'application au moment de la publication.
