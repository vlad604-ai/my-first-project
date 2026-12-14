import os, glob, html
D = "/home/user/my-first-project/projet_rdc"
OUT = D + "/dossier"
BORD = "#4A1420"; GOLD = "#AA8348"; CREME = "#F3E9DC"; INK = "#2A2326"; MUTE = "#7A6F68"

RENDERS = {
 "3d": ("Vue 3D d'ensemble", "https://dnznrvs05pmza.cloudfront.net/gemini/nano_banana_puffin/images/6ec69e55-5d7a-4f3b-97e9-0e45bc8b30c9/a3068b60-50dd-4298-95a2-d7135d94d51a/Edit__input__keep_EVERYTHING_identical__camera__staircase__l.png?_jwt=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJrZXlIYXNoIjoiMmRhZGE4ZjVlNmY3NzUxYSIsImJ1Y2tldCI6InJ1bndheS10YXNrLWFydGlmYWN0cyIsInN0YWdlIjoicHJvZCIsImV4cCI6MTc5NzQ1MzMwMX0.HWXsD7lYFyq72mDDgo7h0-HLuUThshXZhfozuRRTjDI"),
 "entree": ("Entrée", "https://dnznrvs05pmza.cloudfront.net/gemini/nano_banana_puffin/images/870cadae-a48f-4142-a78c-df4d67724652/5ddc490f-887a-4805-a8ef-1919320c605b/Edit__input__change_ONLY_the_floor__Replace_the_wide_plank_f.png?_jwt=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJrZXlIYXNoIjoiMWVjZDllNGFkYzkzYzQ1YiIsImJ1Y2tldCI6InJ1bndheS10YXNrLWFydGlmYWN0cyIsInN0YWdlIjoicHJvZCIsImV4cCI6MTc5NzQxMjY4Mn0.GCX4e7JDoJMiQHLU95wLS06bXNU0dFL_3oFGAHvAWYY"),
 "couloir": ("Vue du séjour vers l'entrée", "https://dnznrvs05pmza.cloudfront.net/gemini/nano_banana_puffin/images/628a113a-5a3b-484c-bb86-84dcfe7338ca/e6dea780-1a05-4bc5-82e8-55b84a419ca9/Photorealistic_eye_level_interior_photograph_taken_from_the_.png?_jwt=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJrZXlIYXNoIjoiZGMxYjlkYWVlYTQxOTE4MyIsImJ1Y2tldCI6InJ1bndheS10YXNrLWFydGlmYWN0cyIsInN0YWdlIjoicHJvZCIsImV4cCI6MTc5NzQ0MDU1OH0.ZopC9INUnbP-pkwzFPGz1Quoazr8PTKi058DSfDuyXc"),
 "cuisine": ("Cuisine", "https://dnznrvs05pmza.cloudfront.net/gemini/nano_banana_puffin/images/12accf5b-754d-472d-9095-4f32502fdf26/0c274b67-356c-478c-ac33-60e733c3044d/Edit__input__keep_the_camera__the_huge_off_white_kitchen_arc.png?_jwt=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJrZXlIYXNoIjoiNGJjZTNjYmM1NzViMDI0NiIsImJ1Y2tldCI6InJ1bndheS10YXNrLWFydGlmYWN0cyIsInN0YWdlIjoicHJvZCIsImV4cCI6MTc5NzM3ODM2NH0.tDI3ddWEHGOcBVsTLTfsCOWjM_YsBi-VqDF1e-jzV48"),
 "sejour": ("Salle à manger & salon", "https://dnznrvs05pmza.cloudfront.net/gemini/nano_banana_puffin/images/3dc26399-bdc8-4324-82c0-24a77e4e1bba/6b6908b6-7f36-4651-a548-532a3298981c/Edit__input__change_ONLY_the_floor__Replace_the_wide_plank_f.png?_jwt=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJrZXlIYXNoIjoiN2I1Yzc1ZmY4Y2ExMDUyZSIsImJ1Y2tldCI6InJ1bndheS10YXNrLWFydGlmYWN0cyIsInN0YWdlIjoicHJvZCIsImV4cCI6MTc5NzQxMDY4N30.cCjqRWT4_FAsWPZwHK0b2gijJuCfgOvBNFX4cG4WpJU"),
 "tv": ("Vue depuis le canapé", "https://dnznrvs05pmza.cloudfront.net/gemini/nano_banana_puffin/images/1af8a936-57fe-4a54-abbc-15cabece843c/50084e35-6e98-4b5b-aaaf-57c53864e183/Photorealistic_eye_level_interior_photograph_INSIDE_the_exac.png?_jwt=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJrZXlIYXNoIjoiZjM4NjMwNmQyOWI1ZmE2NyIsImJ1Y2tldCI6InJ1bndheS10YXNrLWFydGlmYWN0cyIsInN0YWdlIjoicHJvZCIsImV4cCI6MTc5NzQ0MDEwOX0.w_2KxqcVXGF0j9hDWtGXR3RQECxFvajxxfpb8OIOGOc"),
 "salon": ("Salon", "https://dnznrvs05pmza.cloudfront.net/gemini/nano_banana_puffin/images/9f1dd0b7-da35-4cb1-badd-988cb0b97abb/f0e7665e-363a-47ed-8381-a4a229a04dc7/Edit__input___marked_is_a_phone_screenshot_of_the_same_image.png?_jwt=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJrZXlIYXNoIjoiN2Y5ZDg5ZTBlNzZmOWU1ZSIsImJ1Y2tldCI6InJ1bndheS10YXNrLWFydGlmYWN0cyIsInN0YWdlIjoicHJvZCIsImV4cCI6MTc5NzQxODA4MH0.Ixzu7OnkO8onI4kv4tt_RFMklbmvt2R2Tym7FYvag1M"),
}

def local(key):
    for ext in ("png", "jpg", "jpeg", "webp"):
        p = f"{D}/rendus/{key}.{ext}"
        if os.path.exists(p): return p
    return None

missing = []
def render(key, cls=""):
    title, url = RENDERS[key]
    p = local(key)
    if p:
        return f'<div class="shot {cls}"><img src="file://{p}"></div>'
    missing.append(key)
    return (f'<div class="shot ph {cls}"><div><div class="ph-t">Rendu photoréaliste · {html.escape(title)}</div>'
            f'<div class="ph-s">Image à insérer (fichier rendus/{key}.png)</div>'
            f'<a href="{html.escape(url)}">Voir le rendu en ligne</a></div></div>')

def bullets(items): return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"

N = [0]
def page(body, title=None, kicker=None, cls=""):
    N[0] += 1
    head = ""
    if title:
        head = f'<header><div class="k">{kicker or ""}</div><h2>{title}</h2></header>'
    return f'''<section class="page {cls}">{head}{body}
<footer><span>DOMOVA · Rénovation du rez-de-chaussée · Proposition d'aménagement</span><span>{N[0]:02d}</span></footer></section>'''

pages = []
# 1 couverture
pages.append(f'''<section class="page cover">
<div class="cov-l">
 <div class="logo"><svg viewBox="0 0 60 70" width="46"><path d="M5 68 V30 A25 25 0 0 1 55 30 V68" fill="none" stroke="{GOLD}" stroke-width="3"/></svg><span>DOMOVA</span></div>
 <div class="base">CONSTRUCTION · RÉNOVATION · AMÉNAGEMENT</div>
 <div class="cov-title"><div class="k">Dossier client</div><h1>Rénovation du<br>rez-de-chaussée</h1>
 <p class="sub">Proposition d'aménagement · Variante B<br>Grand volume ouvert, grande cuisine avec îlot<br>Style moderne clair, touches marocaines</p></div>
 <div class="cov-foot">Décembre 2026 · @domova.btp</div>
</div>
<div class="cov-r">{render("3d","cover-shot")}</div></section>''')

# 2 le projet
pages.append(page(f'''<div class="cols">
<div><h3>Le logement aujourd'hui</h3>{bullets([
 "Duplex d'environ 100 m², dont 60 à 65 m² au sol au rez-de-chaussée (à confirmer par relevé).",
 "Traversant : entrée et fenêtre de cuisine côté rue, baie coulissante et porte-fenêtre côté jardin.",
 "Pièces en enfilade le long d'un couloir : cuisine fermée, placards, salle d'eau sans fenêtre, séjour.",
 "Toute la lumière est concentrée dans le séjour, sous la double hauteur."])}
<h3>Périmètre</h3><p>Le projet porte <b>uniquement sur le rez-de-chaussée</b>. L'étage n'est pas concerné. L'escalier, les fenêtres, les portes extérieures et la hauteur sous plafond restent inchangés.</p></div>
<div><h3>Le projet</h3>{bullets([
 "Déposer les cloisons de la cuisine, des placards, de la salle d'eau et du WC pour créer <b>un grand volume</b> cuisine, salle à manger et salon.",
 "Une <b>vraie entrée d'environ 4 m</b>, séparée de la cuisine, avec rangements, plafond terracotta et une <b>arche</b> au bout.",
 "Une <b>grande cuisine en L</b> entièrement équipée, avec un <b>îlot d'environ 2,40 m</b>. Tout l'électroménager est intégré, rien n'est apparent.",
 "Une <b>salle à manger</b> au centre, qui relie la cuisine et le salon.",
 "Un <b>salon généreux</b> côté jardin : grand canapé d'angle sous l'escalier, Frame TV en face.",
 "Une ambiance <b>moderne et claire</b>, quelques moulures légères et des <b>touches marocaines</b> discrètes."])}
<div class="zones"><span>1 Entrée</span><span>2 Cuisine + îlot</span><span>3 Salle à manger</span><span>4 Salon</span><span>5 Escalier conservé</span></div></div>
</div>''', "Le projet en bref", "01 · Présentation"))

# 3 existant / démolition
pages.append(page(f'''<div class="cols wide-l">
<div class="imgbox"><img src="file://{OUT}/existant_demolition.png"></div>
<div><h3>Ce qui est déposé</h3>{bullets([
 "Les cloisons de la cuisine et des placards. Le couloir est conservé et devient une vraie entrée, fermée côté cuisine.",
 "La salle d'eau et le WC (les arrivées et évacuations sont réutilisées pour la cuisine).",
 "Le mur entre l'ancienne salle d'eau et le séjour, <b>sous réserve de diagnostic</b>."])}
<h3>Ce qui est conservé</h3>{bullets([
 "Les murs de façade et les murs mitoyens, l'escalier, les fenêtres, les portes extérieures et la hauteur sous plafond.",
 "Le mur du tableau électrique, qui reste accessible et sert d'appui aux colonnes de la cuisine.",
 "Les gaines techniques (chutes et VMC venant de l'étage), intégrées dans un coffrage."])}
<div class="note"><b>Murs porteurs.</b> Aucune démolition n'est considérée comme acquise. Si un mur s'avère porteur, on crée une ouverture avec une poutre acier, dimensionnée par un bureau d'études. Dans un appartement, il faut aussi l'accord de la copropriété (syndic, assemblée générale).</div>
<p class="legend"><i class="l1"></i>Murs conservés <i class="l2"></i>Cloisons à déposer <i class="l3"></i>Mur à vérifier</p></div>
</div>''', "Existant et démolition", "02 · Structure"))

# 4 plan
pages.append(page(f'''<div class="imgbox full"><img src="file://{D}/plan_B_moderne.png"></div>''', "Plan d'aménagement", "03 · Plan", "plan"))
# 5 pièces
pages.append(page(f'''<div class="imgbox full"><img src="file://{D}/plan_B_pieces.png"></div>''', "Pièce par pièce", "04 · Plan", "plan"))
# 6 3D
pages.append(page(f'''{render("3d","big")}''', "Vue 3D d'ensemble", "05 · Rendus"))

def room(key, title, kicker, text, items):
    return page(f'''<div class="cols room">{render(key,"tall")}<div><p class="lead">{text}</p>{bullets(items)}</div></div>''', title, kicker)

pages.append(room("entree", "L'entrée", "06 · Rendus", "Une vraie entrée d'environ 4 m, séparée de la cuisine, qui se termine par une arche ouvrant sur le séjour.", [
 "Plafond peint en orange terracotta sur toute la longueur de l'entrée.",
 "Arche au bout de l'entrée, dans le même terracotta, pour entrer dans la salle à manger et le salon.",
 "Placards toute hauteur sur le côté, portes lisses sans poignée.",
 "Tableau électrique intégré dans un placard, niches éclairées avec céramiques et petite lanterne en laiton.",
 "Tapis de couloir berbère, spots encastrés, quelques moulures légères."]))
pages.append(room("couloir", "Du séjour vers la porte d'entrée", "06 · Rendus", "Depuis le séjour, l'arche terracotta cadre toute la longueur de l'entrée jusqu'à la porte.", [
 "L'arche de l'entrée et la grande arche de la cuisine sont sur la même ligne, côte à côte.",
 "Le plafond terracotta guide le regard jusqu'à la porte d'entrée.",
 "Placards et niches éclairées de chaque côté, tapis berbère, parquet point de Hongrie."]))
pages.append(room("cuisine", "La cuisine et le grand îlot", "07 · Rendus", "Une grande cuisine entièrement équipée, ouverte sur le séjour par une grande arche, où tout est caché : on ne voit que des façades lisses et le plan de travail.", [
 "Pas de cloison : une grande arche toute hauteur et toute largeur, du mur de gauche jusqu'au mur de l'entrée, sur la même ligne que l'arche de l'entrée.",
 "Cuisine en L : linéaire mural avec plaque à induction, évier et lave-vaisselle sous la fenêtre côté rue.",
 "Deux blocs de colonnes : frigo, congélateur, fours, garde-manger et placard à appareils.",
 "Hotte intégrée au plafond, façades greige mat sans poignée, détails en chêne cannelé.",
 "Plan de travail effet travertin, crédence en zellige crème.",
 "Grand îlot d'environ 2,40 m : plateau travertin, base en chêne cannelé, 3 tabourets en rotin, suspensions en albâtre."]))
pages.append(room("sejour", "La salle à manger et le salon", "08 · Rendus", "Le cœur du projet : un seul espace, de la table jusqu'au jardin.", [
 "Table ovale en travertin sur pied sculpté cannelé, 6 chaises arrondies en bouclette.",
 "Suspension sculpturale en globes de verre dépoli.",
 "Grand canapé d'angle sous l'escalier, tourné vers le mur où est installée la Frame TV.",
 "Buffet bas cannelé en chêne, céramiques, olivier."]))
pages.append(room("salon", "Le salon", "09 · Rendus", "Un salon généreux, qui remplit l'espace sous la double hauteur.", [
 "Très grand canapé d'angle modulable en bouclette crème, coussins terracotta, ocre et kilim.",
 "Frame TV : une œuvre d'art quand elle est éteinte, au-dessus d'un long meuble bas cannelé.",
 "Tapis berbère à losanges, poufs en cuir cognac, plateau à thé en laiton.",
 "Lanterne marocaine ajourée, lampe en céramique, lampadaire en papier.",
 "Escalier conservé, rafraîchi : marches en chêne clair et garde-corps fin."]))
pages.append(page(f'''{render("tv","big")}''', "Assis dans le canapé, face à la Frame TV", "09 · Rendus"))

# matériaux
PAL = [("#F6F2EB","Murs","blanc cassé chaud"),("#D9BF98","Sol","parquet chêne clair point de Hongrie"),("#E8E3D9","Cuisine","façades greige mat sans poignée"),
       ("#E6DDCF","Plans","travertin / quartz effet travertin"),("#F1EBDD","Crédence","zellige crème fait main"),("#9FB09A","Touches","vert sauge"),
       ("#C47A57","Touches","terracotta"),("#B07A4A","Cuir","cognac"),("#C9A46A","Détails","laiton brossé")]
sw = "".join(f'<div class="sw"><i style="background:{c}"></i><b>{a}</b><span>{b}</span></div>' for c,a,b in PAL)
pages.append(page(f'''<div class="cols"><div><div class="swg">{sw}</div></div>
<div><h3>Esprit général</h3>{bullets([
 "Moderne et lumineux : une base claire et chaleureuse, sans surcharge.",
 "Moulures : quelques cadres simples et une fine corniche. Pas d'haussmannien complet.",
 "Charme marocain par petites touches seulement : zellige, tapis berbère, poufs en cuir, lanternes en laiton, céramiques.",
 "Mobilier aux formes arrondies et sculpturales : travertin, bouclette, chêne cannelé.",
 "Couleur dans la décoration uniquement : sauge, terracotta, ocre."])}
<h3>Lumière</h3>{bullets(["Suspensions en albâtre au-dessus de l'îlot, suspension sculpturale au-dessus de la table.",
 "Lanterne en laiton dans l'entrée, lampes d'appoint au salon, rubans LED indirects."])}</div></div>''', "Matériaux et ambiance", "10 · Finitions"))

# étapes
pages.append(page(f'''<div class="cols"><div><h3>Points à valider avant chiffrage</h3>{bullets([
 "Relevé coté complet du rez-de-chaussée.",
 "Sondage des murs et nature du mur entre l'ancienne salle d'eau et le séjour.",
 "Plans du constructeur, si disponibles.",
 "Position des chutes et de la VMC venant de l'étage.",
 "Accord de la copropriété avant toute intervention sur un mur porteur."])}
<h3>À noter</h3><p>Le rez-de-chaussée n'aura plus de salle d'eau ni de WC : les sanitaires seront à l'étage.</p></div>
<div><h3>Prochaines étapes</h3><ol class="steps">
<li><b>Validation</b> de l'aménagement et du style par le client.</li>
<li><b>Visite technique</b> : relevé, sondages, diagnostic structure.</li>
<li><b>Devis détaillé</b> par lot : démolition, électricité, plomberie, cuisine, sols, peinture, menuiserie.</li>
<li><b>Planning</b> des travaux.</li></ol>
<div class="note">Les plans sont des schémas de principe non cotés, établis d'après la vidéo de visite. Les rendus sont des images d'ambiance générées par ordinateur : le mobilier et la décoration y sont indicatifs.</div>
<p class="contact">DOMOVA · Construction · Rénovation · Aménagement<br>@domova.btp</p></div></div>''', "Prochaines étapes", "11 · Suite"))

CSS = f'''
@page {{ size: 297mm 210mm; margin: 0 }}
* {{ box-sizing: border-box }}
body {{ margin:0; font-family: Inter, 'DejaVu Sans', sans-serif; color:{INK}; }}
.page {{ width:297mm; height:210mm; padding:16mm 18mm 14mm; position:relative; page-break-after:always; background:#FBF8F3; overflow:hidden; display:flex; flex-direction:column }}
header .k {{ font-size:9pt; letter-spacing:3px; color:{GOLD}; text-transform:uppercase }}
header h2 {{ margin:2mm 0 0; font-size:24pt; font-weight:600; color:{BORD}; letter-spacing:.5px }}
header {{ border-bottom:1px solid #E2D6C6; padding-bottom:4mm; margin-bottom:6mm }}
footer {{ position:absolute; left:18mm; right:18mm; bottom:7mm; display:flex; justify-content:space-between; font-size:7.5pt; color:{MUTE}; letter-spacing:1px }}
h3 {{ font-size:11pt; color:{BORD}; margin:0 0 2mm; letter-spacing:1px; text-transform:uppercase }}
p, li {{ font-size:10pt; line-height:1.5 }}
ul {{ margin:0 0 5mm; padding-left:5mm }} li {{ margin-bottom:1.2mm }} li::marker {{ color:{GOLD} }}
.cols {{ display:grid; grid-template-columns:1fr 1fr; gap:12mm; flex:1; min-height:0 }}
.cols.wide-l {{ grid-template-columns:1.05fr 1fr }}
.cols.room {{ grid-template-columns:auto 1fr; gap:10mm }}
.imgbox {{ min-height:0; display:flex; align-items:center; justify-content:center }}
.imgbox img {{ max-width:100%; max-height:100%; object-fit:contain }}
.imgbox.full {{ flex:1; padding-bottom:6mm }}
.page.plan {{ padding-bottom:12mm }}
.shot {{ border-radius:3mm; overflow:hidden; background:{CREME}; display:flex; align-items:center; justify-content:center }}
.shot img {{ width:100%; height:100%; object-fit:cover }}
.shot.tall {{ height:150mm; width:84.4mm }}
.shot.big {{ flex:1; margin-bottom:6mm }}
.shot.big img {{ object-fit:contain; background:#fff }}
.ph {{ border:1.2px dashed {GOLD}; text-align:center; padding:8mm }}
.ph-t {{ font-size:12pt; color:{BORD}; font-weight:600 }} .ph-s {{ font-size:8.5pt; color:{MUTE}; margin:2mm 0 4mm }}
.ph a {{ font-size:9pt; color:{GOLD} }}
.lead {{ font-size:12pt; color:{BORD}; font-style:italic; margin-top:0 }}
.zones {{ display:flex; flex-wrap:wrap; gap:2mm; margin-top:3mm }} .zones span {{ background:{CREME}; color:{BORD}; font-size:8.5pt; padding:1.5mm 3mm; border-radius:10mm }}
.note {{ background:{CREME}; border-left:3px solid {GOLD}; padding:3mm 4mm; font-size:9pt; line-height:1.45; margin:3mm 0 }}
.legend {{ font-size:8.5pt; color:{MUTE} }} .legend i {{ display:inline-block; width:8mm; height:0; vertical-align:middle; margin:0 2mm 0 4mm }}
.legend .l1 {{ border-top:3px solid #222; margin-left:0 }} .legend .l2 {{ border-top:3px dashed #b3261e }} .legend .l3 {{ border-top:2px dotted #e08a00 }}
.swg {{ display:grid; grid-template-columns:1fr 1fr 1fr; gap:5mm }}
.sw i {{ display:block; height:26mm; border-radius:2mm; border:1px solid #D9CFC2; margin-bottom:2mm }} .sw b {{ display:block; font-size:9.5pt; color:{BORD} }} .sw span {{ font-size:8.5pt; color:{MUTE} }}
.steps li {{ margin-bottom:3mm }}
.contact {{ margin-top:8mm; color:{BORD}; font-weight:600 }}
.cover {{ flex-direction:row; padding:0; background:{BORD} }}
.cov-l {{ width:44%; padding:18mm 16mm; color:{CREME}; display:flex; flex-direction:column }}
.cov-r {{ width:56%; padding:12mm 12mm 12mm 0 }}
.cover-shot {{ height:100%; border-radius:3mm }}
.cover-shot.ph {{ background:#5a1f2c; border-color:{GOLD} }} .cover-shot .ph-t {{ color:{CREME} }}
.logo {{ display:flex; align-items:flex-end; gap:4mm }} .logo span {{ font-size:22pt; letter-spacing:9px; font-weight:500 }}
.base {{ font-size:7pt; letter-spacing:2.5px; color:#C9A46A; margin-top:3mm }}
.cov-title {{ margin-top:auto }} .cov-title .k {{ color:#C9A46A; letter-spacing:4px; text-transform:uppercase; font-size:9pt }}
.cov-title h1 {{ font-size:32pt; font-weight:600; line-height:1.1; margin:3mm 0 5mm }}
.sub {{ font-size:11pt; line-height:1.6; color:#E9DCCB; border-top:1px solid #C9A46A; padding-top:4mm }}
.cov-foot {{ margin-top:10mm; font-size:9pt; letter-spacing:2px; color:#C9A46A }}
'''
doc = f'<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>{CSS}</style></head><body>{"".join(pages)}</body></html>'
open(OUT + "/dossier_client.html", "w").write(doc)
print("missing:", missing)
