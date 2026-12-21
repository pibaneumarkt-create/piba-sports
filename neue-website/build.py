#!/usr/bin/env python3
"""Baut die statische Piba-Neumarkt-Website. Aufruf: python3 build.py"""
import re, json, pathlib, html, os
LIGA_ENDPOINT = os.environ.get("LIGA_ENDPOINT", "")  # leer = Interesse-Formular öffnet das E-Mail-Programm; mit Adresse = speichert in Tabelle
SRC = pathlib.Path(__file__).parent
OUT = SRC / "public"   # fertige Seite: dieser Ordner wird veröffentlicht
import shutil
shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir()
shutil.copytree(SRC / "assets", OUT / "assets")
for _f in ("_redirects", "_headers"):
    if (SRC / _f).exists(): shutil.copy(SRC / _f, OUT / _f)

# Versions-Hash an CSS/JS-Links, damit Browser nach Aenderungen sofort die neue Datei laden
import hashlib
ASSET_V = {k: hashlib.md5((SRC/"assets"/f).read_bytes()).hexdigest()[:8] for k, f in (("css","style.css"),("js","site.js"))}

# ───────── KONFIGURATION (hier pflegen) ─────────
C = dict(
    domain="https://www.pibaneumarkt.de",
    name="Piba Neumarkt",
    street="Dreiangelweg 2a", zip="92318", city="Neumarkt in der Oberpfalz",
    email="play@pibaneumarkt.de",
    google_reviews_url="https://share.google/21ZyN032xtSU8R9o0",  # vom Kunden geliefert, nicht geprueft
    phone="+49 151 68126520",       # Annahme: +49 (Deutschland), vom Kunden bestaetigen
    instagram="https://www.instagram.com/pibaneumarkt/",
    whatsapp_group="https://chat.whatsapp.com/KkPwEzR2aiM0sXCNG4aWZj",
    booking_open=False,            # True setzen, sobald Plätze in Circle Square offen sind
    booking_open_text="Buchungen starten im neuen Jahr",
    circle_club_id="5065280c-2e1c-4e52-a499-8928ce00213b",
    app_store="https://apps.apple.com/de/app/circlesquare-racketsport/id1624463814",
    gutschein_url="/gutschein",
    # Gutschein-Checkout (CircleSquare, öffentlicher Publishable-Key wie auf der bisherigen Seite)
    gs_base="https://merchant-api.circlesquare.app/v1/public/merchant/5065280c-2e1c-4e52-a499-8928ce00213b/checkout-session-redirect?x-api-key=pk_live_7GmQ2vL9xN4pTzR8KcD1HyF6WuJ3SaEbYqM5LnVrXp&successPath=%2F&itemId=",
    gs_items={25:"5d900bb7-7cac-4e87-90c4-ead124ca8b7e",50:"13e253a6-e5e1-4021-b716-29843651a5e7"},
    price_open=14, price_court=22,
    youtube_id="RawM8smk6Bs",
    # (Name, Logo, Link zum Bericht oder None)
    press=[("Bayern 3","press-bayern3.jpg",None),
           ("Sat.1","press-sat1.jpg","https://www.joyn.de/play/clip/bayernsport-pickleball-in-neumarkt-in-der-oberpfalz"),
           ("BR24","press-br24.jpg",None),
           ("NN Neumarkt","press-nn.jpg","https://www.nn.de/region/neumarkt/trendsportart-aus-den-usa-neumarkter-eroffnen-pickleball-platze-und-so-wird-gespielt-1.14300495"),
           ("Mittelbayerische","press-mittelbayerische.jpg",None)],
    # Turniere 2027 (name/date/info leer lassen, bis bekannt; url = Anmeldeseite)
    tournaments=[dict(name="Altstadtfest Open", date="Juni 2027", info="", img="team-pokale", url="https://pickleball-tournament.de/de/tournament/d7994660-6f20-4157-b68f-cd81ab418343"),
                 dict(name="Volksfest Open", date="August 2027", info="", img="turnier-zuschauer", url="https://pickleball-tournament.de/de/tournament/a6b820eb-10c6-4142-bdce-066691e5a92a")],
    # Presseberichte (Titel aus der Adresse abgeleitet, bitte prüfen)
    articles=[("Joyn / Sat.1 Bayern","Bayern Sport: Pickleball in Neumarkt in der Oberpfalz","https://www.joyn.de/play/clip/bayernsport-pickleball-in-neumarkt-in-der-oberpfalz"),
              ("Heimatsport","Pickleball: Der US-Trendsport, der auch Agassi und Graf begeistert","https://www.heimatsport.de/sportmix/oberpfalz/mit-video-pickleball-das-ist-der-us-trendsport-der-auch-agassi-und-graf-begeistert-16140852"),
              ("Nürnberger Nachrichten","Trendsportart aus den USA: Neumarkter eröffnen Pickleball-Plätze","https://www.nn.de/region/neumarkt/trendsportart-aus-den-usa-neumarkter-eroffnen-pickleball-platze-und-so-wird-gespielt-1.14300495")],
)
HOURS = [("Montag – Samstag", "08:00 – 21:00 Uhr"), ("Sonntag", "08:00 – 20:00 Uhr")]
NAV = [("Platz buchen", "/platz-buchen"), ("Training", "/training"), ("Pickleball lernen", "/pickleball-lernen"),
       ("Über uns", "/ueber-uns"), ("Kontakt", "/kontakt")]
EVENTS = [("🏢","Firmenevents","Teambuilding & Firmenfeiern","/firmenevents"),
          ("🎂","Geburtstage","Feiern auf den Courts","/geburtstage"),
          ("🏆","Turniere","Turniere & Anmeldung","/turniere"),
          ("☀️","Feriencamps","Pickleball-Camps für Kinder","/feriencamps"),
          ("🥐","Pickleball & Brunch","Spielen und gemeinsam genießen","/pickleball-brunch"),
          ("🏅","Liga 2027","Doppel- und Einzelliga mit DUPR","/liga")]
e = html.escape
ADDR = f'{C["street"]}, {C["zip"]} {C["city"]}'

COURT_SVG = '''<svg viewBox="0 0 400 480" role="img" aria-label="Pickleball-Court Illustration mit Kitchen-Zone und Netz">
<rect width="400" height="480" fill="#1c6b4a"/><rect x="30" y="30" width="340" height="420" fill="#2a8a60" stroke="#fff" stroke-width="4"/>
<rect x="30" y="150" width="340" height="90" fill="#2da0ff" fill-opacity=".9" stroke="#fff" stroke-width="4"/>
<rect x="30" y="240" width="340" height="90" fill="#2da0ff" fill-opacity=".9" stroke="#fff" stroke-width="4"/>
<line x1="200" y1="30" x2="200" y2="150" stroke="#fff" stroke-width="4"/><line x1="200" y1="330" x2="200" y2="450" stroke="#fff" stroke-width="4"/>
<line x1="14" y1="240" x2="386" y2="240" stroke="#0a0a0a" stroke-width="7"/>
<text x="200" y="200" text-anchor="middle" font-family="Arial" font-weight="900" font-size="20" fill="#0a0a0a" letter-spacing="3">KITCHEN</text>
<text x="200" y="295" text-anchor="middle" font-family="Arial" font-weight="900" font-size="20" fill="#0a0a0a" letter-spacing="3">KITCHEN</text>
<circle cx="276" cy="388" r="17" fill="#fff" stroke="#0a0a0a" stroke-width="3"/><g fill="#0a0a0a"><circle cx="270" cy="382" r="2.5"/><circle cx="282" cy="382" r="2.5"/><circle cx="270" cy="394" r="2.5"/><circle cx="282" cy="394" r="2.5"/><circle cx="276" cy="388" r="2.5"/></g></svg>'''

FAQ = [
 ("Was kostet Pickleball in Neumarkt?", f"Open Play gibt es ab {C['price_open']} € pro Person (Schläger-Verleih inklusive). Ein kompletter Court kostet ab {C['price_court']} € pro Stunde für bis zu 4 Spieler. Für Firmenevents und die exklusive Buchung der gesamten Anlage erstellen wir ein individuelles Angebot."),
 ("Brauche ich eigene Ausrüstung?", "Nein. Schläger und Bälle kannst du bei uns leihen – beim Open Play ist das im Preis enthalten. Wir empfehlen Sportschuhe mit heller Sohle."),
 ("Was ist der Unterschied zwischen Open Play und Platzbuchung?", "Beim Open Play kommst du allein oder mit Freunden und spielst gemeinsam mit anderen Teilnehmern – ideal zum Einsteigen und Leute kennenlernen. Bei der Platzbuchung hast du den gesamten Court exklusiv für deine Gruppe."),
 ("Kann ich als kompletter Anfänger kommen?", "Unbedingt. Pickleball ist eine der einsteigerfreundlichsten Racketsportarten. Nach ca. 10 Minuten Einweisung spielst du mit – Anfänger sind bei jedem Open Play ausdrücklich willkommen. Im Buchungskalender findest du Open Plays für verschiedene Level (Anfänger, Intermediate, Pro) und monatlich ein Anfängertraining."),
 ("Wie buche ich einen Platz?", "Online über unseren Buchungskalender (CircleSquare) oder in der CircleSquare-App. Dort siehst du alle freien Zeiten in Echtzeit."),
 ("Was passiert bei Regen oder schlechtem Wetter?", "Regnet es zu Beginn oder während des Spielens, kannst du deine Buchung komplett kostenlos stornieren. Schreib uns dazu eine E-Mail mit deiner Buchung. Du bekommst dein Geld zurück oder einen Gutschein zum Neubuchen. Auch vorab geht das: Wenn du im Wetterbericht siehst, dass das Wetter schlecht werden könnte, schreib uns kurz und frag nach einer Sonderkündigung. Dann erstatten wir die Buchung."),
 ("Wo finde ich die Courts?", f"Unsere 3 Outdoor-Courts liegen in {ADDR}."),
 ("Kann ich Firmenevent, Geburtstag oder Teamausflug buchen?", "Ja. Wir vermieten die gesamte Anlage exklusiv – auf Wunsch mit Trainer und eigenem Barbetrieb. Schreib uns am besten mindestens eine Woche vorher."),
 ("Gibt es Gutscheine?", "Ja – Pickleball-Gutscheine sind ein perfektes Geschenk für Geburtstag, Jubiläum oder als Dankeschön fürs Team."),
]

def link(h):  # relative to root, works on any static host
    return h

REVIEWS = [
 ("Luisa J.","Die Pickleball-Plätze in Neumarkt sind wirklich super! Die Anlage ist super gepflegt und modern – da macht es einfach Spaß, direkt loszuspielen. … Man findet total leicht Anschluss und Spielpartner, egal ob man alleine kommt oder mit Freunden."),
 ("Markus M.","Habe letztens das erste Mal gespielt und nicht das letzte Mal. Buchung funktioniert über die Webseite problemlos und es gibt sehr viele und unterschiedliche Angebote an Termin und Levels der Spielklassen, sodass für jeden was dabei ist."),
 ("Rico B.","Wunderschöne Plätze, eine super unterstützende Pickleball-Community und mega freundliche Inhaber mit richtig kreativen Event-Ideen. Hier fühlt man sich einfach wohl und hat richtig Spaß am Sport."),
 ("Lisa P.","Anfänger können entspannt mit einsteigen und sich super schnell verbessern. Drei gepflegte neue Plätze bieten Platz für bis zu 12 Personen. … Bälle und Schläger sind immer vor Ort, die Regeln sind einfach erklärt. Unbedingt ausprobieren!"),
]
def reviews_h():
    cards="".join(f'<figure class="rev reveal"><div class="stars" role="img" aria-label="5 von 5 Sternen">★★★★★</div><blockquote>„{e(q)}“</blockquote><figcaption><span class="av" aria-hidden="true">{e(n[0])}</span><span><b>{e(n)}</b><small>Google-Bewertung</small></span></figcaption></figure>' for n,q in REVIEWS)
    link=f'<p style="margin-top:28px"><a class="btn ghost" href="{C["google_reviews_url"]}" rel="noopener" target="_blank">Alle Bewertungen bei Google</a></p>' if C["google_reviews_url"] else ""
    return f'<section style="padding-top:0"><div class="wrap"><div class="head"><p class="eyebrow">Bewertungen</p><h2>Das sagen unsere Spielerinnen und Spieler.</h2></div><div class="grid2 revs">{cards}</div>{link}</div></section>'

def giftcard(val, href, rot=""):
    return f"""<a class="giftcard" href="{href}" aria-label="{val} € Gutschein ansehen"{rot}>
<svg class="gc-court" viewBox="0 0 320 200" fill="none" stroke="#fff" stroke-width="1.5" aria-hidden="true"><rect x="150" y="14" width="156" height="172" rx="2"/><path d="M150 100h156M150 52h156M150 148h156M228 52v96"/></svg>
<span class="gc-top"><span class="gc-brand"><svg viewBox="0 0 729 323" fill="#fff" aria-hidden="true"><rect width="237" height="153"/><rect y="170" width="237" height="153"/><rect x="255" width="102" height="323"/><rect x="373" width="102" height="323"/><rect x="492" width="237" height="153"/><rect x="492" y="170" width="237" height="153"/></svg>PIBA NEUMARKT</span><span class="gc-tag">GIFT CARD</span></span>
<span class="gc-mid"><strong>Gutschein</strong><em>Pickleball</em></span>
<span class="gc-bot"><span class="gc-val">{val}&nbsp;€</span><svg class="gc-ball" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="18" fill="#2da0ff"/><g fill="#0a0a0a" opacity=".55"><circle cx="20" cy="9" r="2.4"/><circle cx="11" cy="15" r="2.4"/><circle cx="29" cy="15" r="2.4"/><circle cx="20" cy="20" r="2.4"/><circle cx="11" cy="26" r="2.4"/><circle cx="29" cy="26" r="2.4"/><circle cx="20" cy="31" r="2.4"/></g></svg></span></a>"""

def giftpair(href):
    return '<div class="gcpair">'+giftcard(25,href)+giftcard(50,href)+'</div>'

IG_SVG='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.4" cy="6.6" r="1.1" fill="currentColor" stroke="none"/></svg>'
WA_SVG='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 20.5l1.3-4.3A8.5 8.5 0 1 1 8 19.3z"/><path d="M9 8.6c.3 3 2.6 5.5 5.8 6.4l1.2-1.4-2.2-1.1-.9.8c-1-.4-1.9-1.3-2.4-2.3l.8-.9-1.1-2.2z" fill="currentColor" stroke="none"/></svg>'

def community_h():
    ig=f'<a class="comm reveal" href="{C["instagram"]}" target="_blank" rel="noopener"><span class="ci">{IG_SVG}</span><h3>Instagram</h3><p>Rund 3.000 Spielerinnen und Spieler folgen uns. Bilder, Turniere und Neuigkeiten von den Courts.</p><b>@pibaneumarkt folgen →</b></a>' if C["instagram"] else ""
    wa=f'<a class="comm reveal" href="{C["whatsapp_group"]}" target="_blank" rel="noopener"><span class="ci">{WA_SVG}</span><h3>WhatsApp-Community</h3><p>Tritt der Community bei und such dir dort deine Gruppe. Über 200 Mitglieder teilen aktuelle Matches und finden Mitspieler.</p><b>Community beitreten →</b></a>' if C["whatsapp_group"] else ""
    return f'<section style="padding-top:0"><div class="wrap"><div class="head"><p class="eyebrow">Community</p><h2>Bleib dran, spiel mit.</h2><p>Folge uns und finde Mitspieler für dein nächstes Match.</p></div><div class="grid2">{ig}{wa}</div></div></section>'

def ba_slider(before, after, alt_b, alt_a, label):
    return f"""<figure class="ba reveal" style="--pos:50%"><div class="ba-stage"><img src="/assets/images/{before}.jpg" alt="{alt_b}" width="1800" height="1200" loading="lazy"><img class="ba-after" src="/assets/images/{after}.jpg" alt="{alt_a}" width="1800" height="1200" loading="lazy">
<span class="ba-tag l">Damals</span><span class="ba-tag r">Heute</span><span class="ba-line" aria-hidden="true"><i>↔</i></span>
<input type="range" min="0" max="100" value="50" aria-label="{label}: Regler zwischen damals und heute verschieben"></div><figcaption>{label}</figcaption></figure>"""

def layout(path, title, desc, body, schema=None, noindex=False, dark_footer=True):
    url = C["domain"] + ("" if path == "index" else "/" + path + "/")
    nav = "".join(f'<li><a href="{h}">{e(t)}</a></li>' for t, h in NAV[:3])
    nav += '<li class="dd"><button class="ddbtn" aria-expanded="false" aria-haspopup="true">Events <span aria-hidden="true">▾</span></button><ul class="ddmenu">' + "".join(f'<li><a href="{h}"><span class="ddi">{i}</span><span><b>{e(t)}</b><small>{e(d)}</small></span></a></li>' for i,t,d,h in EVENTS) + '</ul></li>'
    nav += "".join(f'<li><a href="{h}">{e(t)}</a></li>' for t, h in NAV[3:])
    ld = ""
    CR = {"platz-buchen":"Platz buchen","gutschein":"Gutschein","pickleball-lernen":"Pickleball lernen","firmenevents":"Firmenevents","geburtstage":"Geburtstage","turniere":"Turniere","feriencamps":"Feriencamps","pickleball-brunch":"Pickleball & Brunch","liga":"Liga 2027","kontakt":"Kontakt","ueber-uns":"Über uns","training":"Training","pickleball-nuernberg":"Pickleball Nürnberg","pickleball-regensburg":"Pickleball Regensburg","pickleball-amberg":"Pickleball Amberg","preise":"Preise","mitgliedschaften":"Mitgliedschaften","pickleball-ausruestung":"Pickleball Ausrüstung"}
    schema = list(schema or [])
    if path in CR:
        schema.append({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Start","item":C["domain"]+"/"},{"@type":"ListItem","position":2,"name":CR[path],"item":url}]})
    for s in (schema or []):
        ld += f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>\n'
    status = C["booking_open_text"] if not C["booking_open"] else "Jetzt Platz sichern"
    return f'''<!DOCTYPE html>
<html lang="de"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{'noindex,follow' if noindex else 'index,follow,max-image-preview:large'}">
<meta name="theme-color" content="#0a0a0a">
<meta property="og:type" content="website"><meta property="og:locale" content="de_DE"><meta property="og:site_name" content="{C['name']}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{C['domain']}/assets/og-image.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml"><link rel="icon" href="/assets/favicon-32.png" type="image/png" sizes="32x32"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css?v={ASSET_V["css"]}">
{ld}</head><body>
<a class="skip" href="#main">Zum Inhalt springen</a>
<div class="bar"><svg class="gi" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="10" width="18" height="11" rx="2" fill="var(--g1)"/><rect x="2" y="7" width="20" height="4.5" rx="1.5" fill="var(--g1)"/><rect x="10.5" y="7" width="3" height="14" fill="var(--g2)"/><path d="M12 7C9 7 7 6 7 4.5S9.5 2.5 12 7zM12 7c3 0 5-1 5-2.5S14.5 2.5 12 7z" fill="var(--g2)"/></svg> Pickleball verschenken? <a href="{C['gutschein_url']}">Gutschein holen →</a></div>
<header class="site"><div class="wrap nav">
<a class="logo" href="/" aria-label="Piba Neumarkt – Startseite"><span class="wm">PIBA NEUMARKT</span></a>
<button class="burger" aria-label="Menü" aria-expanded="false"><span></span><span></span><span></span></button>
<ul class="menu">{nav}<li class="menu-cta"><a class="giftlink" href="{C['gutschein_url']}">Gutschein</a></li><li class="menu-cta"><a class="btn sm" style="color:#fff;margin-top:0" href="/platz-buchen">Platz buchen</a></li></ul>
</div></header>
<main id="main">
{body}
</main>
<footer><div class="wrap"><div class="fgrid">
<div><a class="logo" href="/" style="color:#fff"><span class="wm">PIBA NEUMARKT</span></a>
<p style="color:#9a9a9a;margin-top:16px;max-width:300px;font-size:15px">Die Outdoor-Pickleball-Anlage in Neumarkt in der Oberpfalz. Bekannt aus Bayern 3, Sat.1, BR24, NN &amp; Mittelbayerische.</p></div>
<div><h4>Spielen</h4><ul><li><a href="/platz-buchen">Platz buchen</a></li><li><a href="/platz-buchen#open-play">Open Play</a></li><li><a href="/preise">Preise</a></li><li><a href="/mitgliedschaften">Mit Mitgliedschaft spielen</a></li><li><a href="/pickleball-ausruestung">Ausrüstung</a></li><li><a href="/training">Training</a></li><li><a href="/pickleball-lernen">Pickleball lernen</a></li><li><a href="/firmenevents">Firmenevents</a></li><li><a href="/geburtstage">Geburtstage</a></li><li><a href="/turniere">Turniere</a></li><li><a href="/feriencamps">Feriencamps</a></li><li><a href="/liga">Liga 2027</a></li></ul></div>
<div><h4>Piba</h4><ul><li><a href="/ueber-uns">Über uns</a></li><li><a href="{C['gutschein_url']}">Gutschein</a></li><li><a href="/kontakt">Kontakt &amp; Anfahrt</a></li><li><a href="{C['app_store']}" rel="noopener">CircleSquare App</a></li>{f'<li><a href="{C["instagram"]}" rel="noopener" target="_blank">Instagram</a></li>' if C['instagram'] else ''}{f'<li><a href="{C["whatsapp_group"]}" rel="noopener" target="_blank">WhatsApp-Community</a></li>' if C['whatsapp_group'] else ''}</ul></div>
<div><h4>Region</h4><ul><li><a href="/pickleball-nuernberg">Pickleball Nürnberg</a></li><li><a href="/pickleball-regensburg">Pickleball Regensburg</a></li><li><a href="/pickleball-amberg">Pickleball Amberg</a></li></ul><h4 style="margin-top:22px">Besuch uns</h4><p style="color:#e5e5e5;font-size:15px">{C['street']}<br>{C['zip']} {C['city']}<br><br><a href="mailto:{C['email']}">{C['email']}</a>{('<br>'+C['phone']) if C['phone'] else ''}</p></div>
</div><div class="fbot"><span>© 2026 {C['name']}</span><span><a href="/impressum">Impressum</a> · <a href="/datenschutz">Datenschutz</a></span></div></div></footer>
<script src="/assets/site.js?v={ASSET_V["js"]}" defer></script>
{BOOK_JS if 'circlesquare-court-availability' in body else ''}
{'<script src="/assets/training.js" defer></script>' if 'id="wizard"' in body else ''}
{'<script src="/assets/liga.js" defer></script>' if 'id="ligaform"' in body else ''}
</body></html>'''

BOOK_JS = f'''<script src="https://circlesquare.app/ext-scripts/embed.js" type="module"></script>
<script>window.addEventListener('load',function(){{if(typeof CircleSquareEmbed!=='undefined'){{CircleSquareEmbed.init({{clubId:"{C['circle_club_id']}",backgroundColor:"#ffffff"}});CircleSquareEmbed.initCourtAvailabilityContainer('circlesquare-court-availability');CircleSquareEmbed.initEventsContainer('circlesquare-events');}}}});</script>'''

def org_schema():
    return {"@context":"https://schema.org","@type":"SportsActivityLocation","@id":C["domain"]+"/#club","name":"Piba Neumarkt",
     "description":"Outdoor-Pickleball-Anlage in Neumarkt in der Oberpfalz mit 3 Courts: Open Play, Platzbuchung, Firmenevents, Gutscheine.",
     "url":C["domain"],"image":C["domain"]+"/assets/og-image.jpg","email":C["email"],**({"telephone":C["phone"]} if C["phone"] else {}),
     **({"sameAs":[C["instagram"]]} if C["instagram"] else {}),"openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"],"opens":"08:00","closes":"21:00"},{"@type":"OpeningHoursSpecification","dayOfWeek":"Sunday","opens":"08:00","closes":"20:00"}],"sport":"Pickleball","priceRange":"€€","currenciesAccepted":"EUR","areaServed":["Neumarkt in der Oberpfalz","Nürnberg","Regensburg","Amberg","Altdorf"],
     "address":{"@type":"PostalAddress","streetAddress":C["street"],"postalCode":C["zip"],"addressLocality":"Neumarkt in der Oberpfalz","addressRegion":"Bayern","addressCountry":"DE"},
     "amenityFeature":[{"@type":"LocationFeatureSpecification","name":"Schläger-Verleih","value":True}]}

def faq_schema():
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}

def press_html():
    def item(n,img,url):
        im=f'<img src="/assets/images/{img}" width="160" height="160" alt="{e(n)} Logo" loading="lazy">'
        return f'<a href="{e(url)}" target="_blank" rel="noopener" title="Bericht bei {e(n)} lesen">{im}</a>' if url else f'<span title="{e(n)}">{im}</span>'
    return '<div class="press"><div class="wrap"><small>Bekannt aus</small><div class="plogos">'+"".join(item(*p) for p in C['press'])+'</div></div></div>'

def faq_html():
    return "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q,a in FAQ)

def notice():
    if C["booking_open"]: return ""
    return '<div class="notice"><b>Winterpause: Die Plätze sind aktuell noch nicht buchbar.</b>Im neuen Jahr öffnen wir den Kalender wieder – schau bald vorbei oder sichere dir schon jetzt einen Gutschein.</div>'

def cards(book_link="/platz-buchen"):
    return f'''<div class="grid3">
<article class="card reveal"><span class="tag">Ideal für Einsteiger</span><h3>Open Play</h3><p class="unit" style="margin:4px 0 0">Komm allein – spiel mit anderen</p>
<div class="price"><small>ab</small><sup>€</sup>{C['price_open']}</div><div class="unit">pro Person · je nach Termin</div>
<ul><li>Kein Mitspieler nötig</li><li>Schläger &amp; Bälle inklusive</li><li>Mit Einweisung für Anfänger</li><li>Community-Atmosphäre</li></ul>
<a class="btn" href="{book_link}#open-play">Open Play buchen</a></article>
<article class="card hot reveal"><span class="tag">Beliebteste Option</span><h3>Platzbuchung</h3><p class="unit" style="margin:4px 0 0">Der ganze Court für euch</p>
<div class="price"><small>ab</small><sup>€</sup>{C['price_court']}</div><div class="unit">pro Stunde · bis 4 Spieler</div>
<ul><li>Court exklusiv für eure Gruppe</li><li>Flexible Zeiten, 7 Tage die Woche</li><li>Verleih von Schlägern &amp; Bällen möglich</li><li>Online in Echtzeit buchbar</li></ul>
<a class="btn" href="{book_link}">Platz reservieren</a></article>
<article class="card reveal"><span class="tag">Gruppen &amp; Firmen</span><h3>Teamevent</h3><p class="unit" style="margin:4px 0 0">Die gesamte Anlage exklusiv</p>
<div class="price" style="font-size:2.6rem;padding:14px 0 6px">Auf Anfrage</div><div class="unit">individuelles Angebot</div>
<ul><li>Alle 3 Courts nur für euch</li><li>Firmenfeier, Geburtstag, Teambuilding</li><li>Auf Wunsch mit Trainer</li><li>Eigener Barbetrieb möglich</li></ul>
<a class="btn ghost" href="/firmenevents">Anfrage senden</a></article></div>'''

GALLERY=[("siegerehrung-pink",1050,1400,"Siegerehrung mit Pokalen und Hund auf den Courts von Piba Neumarkt in Neumarkt"),
("viel-los",1050,1400,"Viel los auf der Anlage: Spieler und Zuschauer bei einem Pickleball-Event in Neumarkt"),
("hund",787,1400,"Ein Hund ruht sich auf den Courts von Piba Neumarkt in Neumarkt aus"),
("gruppe-haus",1050,1400,"Spielergruppe mit Pokalen beim Abendspiel auf den Courts in Neumarkt"),
("gruppe-turnier",1800,1350,"Gruppenfoto der Teilnehmer eines Pickleball-Turniers bei Piba Neumarkt in Neumarkt"),
("sonnenuntergang",1350,1800,"Pickleball bei Sonnenuntergang auf den Courts von Piba Neumarkt"),
("team-pokale",1350,1800,"Gewinnerteam mit Pokalen nach einem Pickleball-Turnier in Neumarkt"),
("turnier-zuschauer",1350,1800,"Zuschauer unter Pavillons bei einem Pickleball-Turnier in Neumarkt"),
("siegerehrung",1350,1800,"Siegerehrung mit Pokalen auf den Piba-Neumarkt-Courts"),
("abendstimmung",1350,1800,"Abendstimmung beim Open Play auf den Outdoor-Courts in Neumarkt")]
def video(cover="drohne-courts"):
    vid=C["youtube_id"]
    return f'''<div class="video" data-yt="{vid}"><button type="button" class="vplay" aria-label="Video abspielen: Pickleball-Regeln einfach erklärt"><img src="/assets/images/{cover}.jpg" width="1800" height="1200" loading="lazy" alt="Vorschaubild zum Erklärvideo Pickleball-Regeln"><span class="vbtn" aria-hidden="true">▶</span></button></div>
<p class="vnote">Mit dem Klick lädst du das Video von YouTube (youtube-nocookie.com). <a href="https://www.youtube.com/watch?v={vid}" target="_blank" rel="noopener">Direkt auf YouTube ansehen</a></p>'''
pages = {}

# ───────── STARTSEITE ─────────
feats = [("🏓","3 Outdoor-Courts","Rebound-Ace-Belag – griffig, gelenkschonend und für Pickleball gemacht."),("🎾","Equipment inklusive","Schläger und Bälle leihen. Du brauchst nur Sportschuhe."),
 ("👋","Anfänger willkommen","10 Minuten Einweisung, dann spielst du mit. Garantiert."),
 ("📅","Echtzeit-Buchung","Freie Zeiten online oder in der CircleSquare-App sehen."),("🎉","Events &amp; Firmen","Teamevent, Geburtstag oder Vereinsausflug – exklusiv bei uns.")]
steps = [("Termin wählen","Open Play oder eigenen Court im Online-Kalender buchen."),("Vorbeikommen",f"Zu unseren Outdoor-Courts: {ADDR}."),
 ("Schläger holen","Leih-Equipment ist bei jedem Open Play inklusive."),("Losspielen","Kurze Einweisung, und das erste Match läuft.")]
home = f'''
<section class="hero-photo"><img class="bg" src="/assets/images/drohne-top.jpg" width="1800" height="1199" fetchpriority="high" alt="Drohnenaufnahme von oben: die drei Piba-Neumarkt-Pickleball-Courts in Neumarkt mit spielenden Gästen"><div class="shade"></div><div class="wrap">
<p class="eyebrow">Pickleball Neumarkt · Oberpfalz</p>
<h1>Pickleball spielen in <em>Neumarkt.</em></h1>
<p class="lead">3 Outdoor-Courts, Leih-Equipment und eine Community, die jeden Anfänger willkommen heißt. Open Play ab {C['price_open']} €, ganzer Court ab {C['price_court']} € pro Stunde.</p>
<div class="cta-row"><a class="btn lime" href="/platz-buchen">Platz buchen</a><a class="btn white" href="/platz-buchen#open-play">Open Play entdecken</a><a class="btn ghostw" href="{C['gutschein_url']}"><svg class="gi" viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="10" width="18" height="11" rx="2" fill="var(--g1)"/><rect x="2" y="7" width="20" height="4.5" rx="1.5" fill="var(--g1)"/><rect x="10.5" y="7" width="3" height="14" fill="var(--g2)"/><path d="M12 7C9 7 7 6 7 4.5S9.5 2.5 12 7zM12 7c3 0 5-1 5-2.5S14.5 2.5 12 7z" fill="var(--g2)"/></svg> Gutschein</a></div>
<div class="pills"><span>Neumarkt i. d. Opf.</span><span>Outdoor-Courts</span><span>Verleih inklusive</span><span>{e(C['booking_open_text']) if not C['booking_open'] else 'Jetzt buchbar'}</span></div>
</div></section>

{press_html()}

<section id="angebote"><div class="wrap"><div class="head"><p class="eyebrow">Angebote</p><h2>Wie willst du spielen?</h2><p>Ob allein, mit Freunden oder als ganzes Team – hier findest du dein Format.</p></div>
{notice()}{cards()}</div></section>

<section class="dark" id="warum"><div class="wrap"><div class="head"><p class="eyebrow">Warum Piba Neumarkt</p><h2>Alles da. Du kannst direkt loslegen.</h2></div>
<div class="grid3">{"".join(f'<div class="feat reveal"><div class="ic">{i}</div><h3>{t}</h3><p>{d}</p></div>' for i,t,d in feats)}</div></div></section>

<section id="ablauf"><div class="wrap"><div class="head"><p class="eyebrow">So einfach geht's</p><h2>In 4 Schritten zum ersten Match</h2><p>Keine Vorkenntnisse, keine eigene Ausrüstung – einfach buchen und loslegen.</p></div>
<div class="steps">{"".join(f'<div class="step reveal"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t,d in steps)}</div></div></section>

{reviews_h()}

{community_h()}

<section style="padding-top:0"><div class="wrap"><div class="head"><p class="eyebrow">Impressionen</p><h2>Echte Spiele. Echte Community.</h2><p>Turniere, Open Play und Abende auf unseren Courts in Neumarkt.</p></div>
<div class="gallery">{"".join(f'<img class="photo reveal" src="/assets/images/{n}.jpg" width="{w}" height="{h}" loading="lazy" alt="{e(a)}">' for n,w,h,a in GALLERY)}</div></div></section>

<section style="padding-top:0"><div class="wrap"><div class="gift reveal"><div><p class="eyebrow" style="color:#0a0a0a">Geschenkidee</p><h2>Verschenke eine Runde Pickleball.</h2>
<p>Ob Geburtstag, Jubiläum oder Dankeschön: Mit dem Piba-Gutschein schenkst du Bewegung, Spaß und neue Kontakte. Einlösbar für alle Aktivitäten bei uns auf den Pickleball-Courts: ob Open Play, Court oder Event.</p><a class="btn" href="{C['gutschein_url']}">Gutschein ansehen</a></div>
{giftpair(C["gutschein_url"]+"#gutscheine")}</div></div></section>

<section style="padding-top:0"><div class="wrap split"><div><p class="eyebrow">Neu beim Pickleball?</p><h2>Die Regeln in 60 Sekunden.</h2>
<p class="lead" style="margin-top:8px">Pickleball kombiniert Tennis, Badminton und Tischtennis – und ist in Minuten gelernt.</p>
<ul style="list-style:none;margin-bottom:28px;display:grid;gap:10px"><li>🏓 <b>Aufschlag von unten</b>, diagonal ins gegnerische Feld</li><li>⚡ <b>Double-Bounce-Regel:</b> Der Ball muss nach Aufschlag und Return je einmal aufspringen</li><li>🚫 <b>Kitchen-Regel:</b> Kein Volley in der 2,13 m Zone am Netz</li></ul>
<a class="btn" href="/pickleball-lernen#video">Video &amp; alle Regeln</a></div>
<div>{video("schmetterball")}</div></div></section>

<section class="dark" id="anfahrt"><div class="wrap"><div class="head"><p class="eyebrow">Wann &amp; wo</p><h2>Öffnungszeiten &amp; Anfahrt</h2></div>
<div class="grid2"><div class="feat"><h3 style="margin-bottom:12px">Öffnungszeiten</h3><ul class="hours" style="color:#fff">{"".join(f'<li style="border-color:#2a2a2a"><span>{a}</span><b>{b}</b></li>' for a,b in HOURS)}</ul><p style="margin-top:14px;font-size:14px;color:#9a9a9a">Open-Play-Termine variieren – aktuelle Zeiten im Buchungskalender. Bei Regen kannst du kostenlos stornieren, Details in den FAQ.</p></div>
<div class="feat info"><h3 style="margin-bottom:16px">So findest du uns</h3><p><strong>Adresse</strong>{C['street']}, {C['zip']} {C['city']}</p><a class="btn lime sm" target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&query={e(ADDR.replace(' ','+'))}">Route planen</a></div></div></div></section>

<section id="faq"><div class="wrap" style="max-width:860px"><div class="head"><p class="eyebrow">FAQ</p><h2>Häufige Fragen zu Pickleball in Neumarkt</h2></div>{faq_html()}</div></section>

<section class="dark cta-final"><div class="wrap"><h2>Bereit für dein erstes Match?</h2><p>Sichere dir deinen Platz oder verschenke Pickleball an jemanden, den du magst.</p><div class="cta-row" style="justify-content:center"><a class="btn lime" href="/platz-buchen">Platz buchen</a><a class="btn white" href="{C['gutschein_url']}">Gutschein</a></div></div></section>'''
pages["index"] = layout("index", "Pickleball Neumarkt | Platz buchen & Open Play – Piba",
    f"Pickleball in Neumarkt in der Oberpfalz: 3 Outdoor-Courts, Open Play ab {C['price_open']} €, Platz ab {C['price_court']} €/Std. Schläger inklusive. Jetzt buchen oder Gutschein verschenken.",
    home, [org_schema(), faq_schema()])

# ───────── PLATZ BUCHEN ─────────
book = f'''<section class="page-hero"><div class="wrap"><p class="crumbs"><a href="/">Start</a> / Platz buchen</p><h1>Pickleball-Platz in Neumarkt buchen</h1>
<p class="lead">Freie Zeiten live ansehen und direkt reservieren – oder in der <a href="{C['app_store']}" rel="noopener">CircleSquare-App</a>.</p></div></section>
<section style="padding-top:0"><div class="wrap"><img class="photo" src="/assets/images/gruppe-turnier.jpg" width="1800" height="1350" alt="Viele Spielerinnen und Spieler beim Gruppenfoto auf den Courts von Piba Neumarkt in Neumarkt" style="aspect-ratio:16/9;object-fit:cover;object-position:center 60%;margin-bottom:32px">{notice()}{cards("")}</div></section>
<section style="padding-top:0" id="kalender"><div class="wrap"><div class="head"><h2>Buchungskalender</h2><p>Court-Verfügbarkeit in Echtzeit.</p></div>
<div class="booking-box"><div id="circlesquare-court-availability"></div></div></div></section>
<section style="padding-top:0" id="open-play"><div class="wrap"><div class="head"><h2>Open Play &amp; Events</h2><p>Komm allein, spiel mit anderen: ab {C['price_open']} € pro Person, Schläger inklusive. Mitspieler gesucht? <a href="{C['whatsapp_group']}" target="_blank" rel="noopener">Komm in unsere WhatsApp-Community.</a></p></div>
<div class="booking-box"><div id="circlesquare-events"></div></div></div></section>
<section class="dark"><div class="wrap" style="max-width:860px"><div class="head"><h2>Fragen zur Buchung</h2></div><div class="faqdark">{faq_html().replace("<details>","<details style='border-color:#2a2a2a'>").replace("<p>","<p style='color:#b5b5b5'>")}</div></div></section>'''
pages["platz-buchen"] = layout("platz-buchen", "Pickleball Platz buchen Neumarkt | Court ab 22 € – Piba",
    f"Pickleball-Platz in Neumarkt online buchen: Open Play ab {C['price_open']} € pro Person, Court ab {C['price_court']} € pro Stunde. Echtzeit-Kalender, Schläger-Verleih inklusive.", book, [org_schema(), faq_schema()])

# ───────── GUTSCHEIN ─────────
def gs_link(v): return C['gs_base']+C['gs_items'][v]
gs = f'''<section class="page-hero"><div class="wrap split"><div><p class="crumbs"><a href="/">Start</a> / Gutschein</p><h1>Pickleball verschenken in Neumarkt</h1>
<p class="lead">Der Piba-Gutschein: das Geschenk für Geburtstag, Jubiläum oder als Dankeschön. Einlösbar für Court, Open Play und Events, kein Verfallsdatum, sofort per E-Mail.</p>
<div class="cta-row"><a class="btn" href="#gutscheine">Gutschein kaufen</a><a class="btn ghost" href="/platz-buchen">Zur Buchung</a></div></div>
{giftpair("#gutscheine")}</div></section>
<section style="padding-top:0" id="gutscheine"><div class="wrap"><div class="head"><h2>Wähle deinen Wert</h2><p>Sicherer Checkout über CircleSquare. Den Code erhältst du sofort per E-Mail.</p></div>
<div class="grid3" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr));max-width:760px;margin:0 auto">
<div class="feat"><div class="ic">🎟️</div><h3>25 € Gutschein</h3><p>Ideal zum Ausprobieren oder als kleines Geschenk.</p><a class="btn" style="margin-top:18px" href="{gs_link(25)}" rel="noopener">25 € Gutschein kaufen</a></div>
<div class="feat" style="border-color:#0a0a0a"><div class="ic">🎁</div><h3>50 € Gutschein</h3><p>Beliebteste Option: das Geschenk für Geburtstag, Jubiläum oder einfach so.</p><a class="btn lime" style="margin-top:18px" href="{gs_link(50)}" rel="noopener">50 € Gutschein kaufen</a></div></div>
<div class="prose" style="margin-top:56px"><h2>So funktioniert's</h2><ul><li>Wert auswählen und sicher bezahlen</li><li>Gutschein-Code sofort per E-Mail erhalten</li><li>Code weitergeben oder ausdrucken</li><li>Beim Buchen von Court, Open Play oder Event in Neumarkt eingeben</li></ul>
<p>Du möchtest einen anderen Betrag oder einen Firmen-Gutschein? <a href="mailto:{C['email']}?subject=Gutschein%20Piba%20Sports">Schreib uns kurz.</a></p></div></div></section>'''
pages["gutschein"] = layout("gutschein", "Pickleball-Gutschein Neumarkt | Geschenkidee – Piba Neumarkt",
    "Pickleball-Gutschein in Neumarkt verschenken: Open Play, Court oder Wertgutschein. Die Geschenkidee für jeden Anlass von Piba Neumarkt.", gs, [org_schema()])

# ───────── PICKLEBALL LERNEN ─────────
learn = f'''<section class="page-hero"><div class="wrap"><p class="crumbs"><a href="/">Start</a> / Pickleball lernen</p><h1>Pickleball lernen: Regeln einfach erklärt</h1>
<p class="lead">Alles für den Einstieg – Regeln, Ausrüstung und wie dein erster Besuch in Neumarkt abläuft.</p></div></section>
<section style="padding-top:0" id="video"><div class="wrap" style="max-width:900px"><div class="head"><p class="eyebrow">Video</p><h2>Wie funktioniert Pickleball?</h2><p>Die Regeln in wenigen Minuten – zum Anschauen.</p></div>{video('schmetterball')}</div></section>
<section style="padding-top:0"><div class="wrap prose">
<h2>Was ist Pickleball?</h2><p>Pickleball ist ein Racketsport aus einer Mischung von Tennis, Badminton und Tischtennis. Gespielt wird meist im Doppel auf einem Court so groß wie ein Badmintonfeld, mit einem Paddle und einem Lochball. Der Sport ist leicht zu lernen und macht schon im ersten Spiel Spaß – für Jung und Alt.</p>
<h2>Die wichtigsten Regeln</h2><ul><li><b>Aufschlag:</b> unterhalb der Hüfte, diagonal ins gegnerische Aufschlagfeld.</li><li><b>Double-Bounce-Regel:</b> Aufschlag und Return müssen je einmal aufspringen, erst danach darf volley gespielt werden.</li><li><b>Kitchen-Regel:</b> In der Non-Volley-Zone (2,13 m vor dem Netz) darf nicht volley gespielt werden.</li><li><b>Punkte:</b> Nur das aufschlagende Team kann punkten. Gespielt wird bis 11, mit 2 Punkten Vorsprung.</li></ul>
<h2>Was brauche ich?</h2><p>Nur Sportschuhe mit heller Sohle und bequeme Kleidung – bei Bedarf wetterfest. Schläger und Bälle leihst du bei uns. Mehr dazu auf der Seite <a href="/pickleball-ausruestung">Pickleball Ausrüstung</a>.</p>
<h2>Dein erster Besuch bei Piba Neumarkt</h2><p>Buche ein Open Play, komm ein paar Minuten früher, hol dein Equipment und lass dir die Grundlagen zeigen. Nach ca. 10 Minuten stehst du auf dem Court.</p><p><b>Tipp für Einsteiger:</b> Im Buchungskalender findest du unter den Open Plays verschiedene Kategorien: Open Play Pro, Open Play Intermediate und Open Play Anfänger. Wenn du ganz neu bist, such nach dem <b>Anfängertraining</b>. Es findet monatlich statt, auf Anfrage auch zu anderen Terminen.</p>
<p style="margin-top:32px"><a class="btn" href="/platz-buchen#open-play">Open Play &amp; Anfängertraining ansehen</a></p></div></section>
<section class="dark"><div class="wrap" style="max-width:860px"><div class="head"><h2>Häufige Anfängerfragen</h2></div>''' + faq_html().replace("<details>","<details style='border-color:#2a2a2a'>").replace("<p>","<p style='color:#b5b5b5'>") + '</div></section>'
pages["pickleball-lernen"] = layout("pickleball-lernen", "Pickleball lernen & Regeln einfach erklärt | Piba Neumarkt",
    "Pickleball-Regeln einfach erklärt: Aufschlag, Double-Bounce, Kitchen-Regel und Punktezählung. Einsteigertipps und Open Play für Anfänger in Neumarkt.", learn, [org_schema(), faq_schema()])

# ───────── FIRMENEVENTS ─────────
def img(n,w,h,alt,extra=""):
    return f'<img class="photo" src="/assets/images/{n}.jpg" width="{w}" height="{h}" loading="lazy" alt="{e(alt)}" style="{extra}">'

ev = f'''<section class="page-hero"><div class="wrap split"><div><p class="crumbs"><a href="/">Start</a> / Firmenevents</p><h1>Firmenevent & Teamausflug mit Pickleball</h1>
<p class="lead">Teambuilding, Geburtstag oder Vereinsausflug: Wir vermieten die gesamte Anlage in Neumarkt exklusiv – auf Wunsch mit Trainer und Barbetrieb.</p>
<a class="btn" href="mailto:{C['email']}?subject=Anfrage%20Teamevent%20Piba%20Sports&body=Hallo%2C%20wir%20interessieren%20uns%20f%C3%BCr%20ein%20Event.%0A%0AAnlass%3A%0AWunschtermin%3A%0AAnzahl%20Personen%3A">Event anfragen</a></div>
<img class="photo" src="/assets/images/gruppe-daemmerung.jpg" width="1800" height="1013" alt="Firmenevent-Gruppe auf den Pickleball-Courts von Piba Neumarkt in Neumarkt" style="aspect-ratio:4/3;object-fit:cover"></div></section>
<section style="padding-top:0"><div class="wrap"><div class="grid3">
<div class="feat"><div class="ic">🏢</div><h3>Firmenevent</h3><p>Teambuilding mit Sport statt Powerpoint. Alle 3 Courts exklusiv für euer Team.</p></div>
<div class="feat"><div class="ic">🎂</div><h3>Geburtstag &amp; Feier</h3><p>Mit Trainer-Einweisung, Turniermodus und eigenem Barbetrieb.</p></div>
<div class="feat"><div class="ic">👥</div><h3>Verein &amp; Mannschaft</h3><p>Mannschaftsausflug oder Training – wir passen Format und Dauer an.</p></div></div>
<p class="notice" style="margin-top:32px"><b>Tipp:</b> Bitte mindestens 1 Woche im Voraus anfragen. Wir melden uns mit einem individuellen Angebot.</p></div></section>
<section style="padding-top:0"><div class="wrap split"><div class="prose"><h2>Teamevents bei Piba Neumarkt</h2><p>Ob Vertriebsteam, Abteilung oder ganze Belegschaft: Bei uns spielt ihr zusammen, lernt euch von einer anderen Seite kennen und habt gemeinsam Spaß. Die Regeln sind in 10 Minuten erklärt, danach geht es direkt auf den Court.</p><p><a class="btn" href="mailto:{C['email']}?subject=Anfrage%20Teamevent%20Piba%20Sports">Teamevent anfragen</a></p></div>
{img("team-vertrieb",1050,1400,"Vertriebsteam bei einem Teamevent auf den Pickleball-Courts von Piba Neumarkt in Neumarkt","aspect-ratio:4/5;object-fit:cover;object-position:center 40%")}</div></section>'''
pages["firmenevents"] = layout("firmenevents", "Firmenevent & Teambuilding Neumarkt | Piba Neumarkt",
    "Firmenevent, Teambuilding oder Geburtstag in Neumarkt: Pickleball-Anlage exklusiv mieten – mit Trainer, Verleih und Barbetrieb. Jetzt unverbindlich anfragen.", ev, [org_schema()])


# ───────── EVENT-SEITEN ─────────
def mail(subject, body):
    from urllib.parse import quote
    return f"mailto:{C['email']}?subject={quote(subject)}&body={quote(body)}"

def tournament_cards():
    out=[]
    for n,t in enumerate(C['tournaments'],1):
        name=e(t['name']) if t['name'] else f"Turnier {n} · 2027"
        date=f"<p><b>{e(t['date'])}</b></p>" if t['date'] else ""
        info=f"<p>{e(t['info'])}</p>" if t['info'] else "<p>Datum, Format und Anmeldung findest du auf der Turnierseite.</p>"
        out.append(f'<div class="feat"><div class="ic">🏆</div><h3>{name}</h3>{date}{info}<a class="btn lime" style="margin-top:18px" href="{e(t["url"])}" target="_blank" rel="noopener">Details &amp; Anmeldung ↗</a></div>')
    return '<div class="head" style="margin-top:56px"><h2>Turniere 2027</h2></div><div class="grid3" style="grid-template-columns:repeat(auto-fit,minmax(280px,1fr))">'+"".join(out)+'</div>'

def event_page(slug, title, desc, crumb, h1, lead, img, alt, cta, mailto, cards_, faq, extra=""):
    cards_html = "".join(f'<div class="feat"><div class="ic">{i}</div><h3>{t}</h3><p>{p}</p></div>' for i,t,p in cards_)
    faq_h = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in faq)
    fs = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]}
    body = f"""<section class="page-hero"><div class="wrap split"><div><p class="crumbs"><a href="/">Start</a> / Events / {crumb}</p><h1>{h1}</h1><p class="lead">{lead}</p>
<div class="cta-row"><a class="btn" href="{mailto}">{cta}</a><a class="btn ghost" href="/kontakt">Kontakt &amp; Anfahrt</a></div></div>
<img class="photo" src="/assets/images/{img}" width="1800" height="1200" alt="{alt}" style="aspect-ratio:4/3;object-fit:cover;object-position:center {'75%' if 'kinder' in img else '92%' if 'haus' in img else '50%'}"></div></section>
<section style="padding-top:0"><div class="wrap"><div class="grid3">{cards_html}</div>{extra}</div></section>
<section style="padding-top:0"><div class="wrap" style="max-width:860px"><div class="head"><h2>Häufige Fragen</h2></div><div class="faq">{faq_h}</div></div></section>"""
    pages[slug] = layout(slug, title, desc, body, [org_schema(), fs])

event_page("geburtstage",
  "Pickleball Geburtstag feiern in Neumarkt | Piba Neumarkt",
  "Geburtstag auf der Pickleball-Anlage in Neumarkt feiern: Courts, Schläger-Verleih und Spielleitung. Jetzt unverbindlich anfragen.",
  "Geburtstage", "Geburtstag feiern auf dem Pickleball-Court",
  "Ob Kindergeburtstag oder runder Geburtstag: Wir feiern mit euch auf unseren 3 Outdoor-Courts in Neumarkt. Schläger und Bälle sind dabei, Vorkenntnisse braucht niemand.",
  "gruppe-haus.jpg", "Geburtstagsgruppe beim Pickleball auf den Courts von Piba Neumarkt in Neumarkt", "Geburtstag anfragen",
  mail("Anfrage Geburtstag Piba Neumarkt","Hallo, wir interessieren uns für eine Geburtstagsfeier.\n\nWunschtermin:\nAnzahl Personen:\nAlter der Gäste:"),
  [("🎂","Für jedes Alter","Kinder, Jugendliche oder Erwachsene: Wir stimmen Spielformat und Ablauf auf eure Gruppe ab."),
   ("🏓","Alles dabei","Schläger und Bälle stellen wir, ihr könnt direkt losspielen."),
   ("📩","Einfach anfragen","Schreib uns Termin und Gruppengröße, wir melden uns mit einem Angebot.")],
  [("Was kostet eine Geburtstagsfeier?","Der Preis hängt von Gruppengröße, Dauer und Wunschleistungen ab. Schick uns eine Anfrage, dann bekommst du ein individuelles Angebot."),
   ("Brauchen wir Vorkenntnisse?","Nein. Pickleball ist leicht zu lernen, die wichtigsten Regeln erklären wir zu Beginn."),
   ("Wo findet die Feier statt?",f"Auf unseren Outdoor-Courts in Neumarkt, {ADDR}.")])


# ───── TURNIERE (eigene, ausgebaute Seite) ─────
def tournaments_page():
    T_FAQ=[("Wann sind die Turniere?","Die Altstadtfest Open findet im Juni und die Volksfest Open im August statt. Genaue Termine, Format und Startgebühr stehen auf der jeweiligen Anmeldeseite."),
           ("Wie melde ich mich an?","Über die Buttons „Details & Anmeldung“. Die Anmeldung läuft über pickleball-tournament.de."),
           ("Kann ich allein teilnehmen?","Das hängt vom Turnierformat und steht bei der jeweiligen Ausschreibung."),
           ("Kann ich ein eigenes Turnier für Firma oder Verein veranstalten?","Ja, dafür gibt es unsere Firmenevents. Schreib uns deinen Wunschtermin.")]
    cards=""
    for n,t in enumerate(C['tournaments'],1):
        date=f'<p class="tdate">{e(t["date"])}</p>' if t['date'] else ''
        info=e(t['info']) if t['info'] else 'Datum, Format und Startgebühr findest du auf der Anmeldeseite.'
        cards+=f"""<article class="tcard reveal"><img class="tthumb" src="/assets/images/{t['img']}.jpg" width="1050" height="1400" loading="lazy" alt="Foto vom Turnier {e(t['name'])}"><span class="ttag">2027 · Neumarkt</span>
<h3>{e(t['name'])}</h3>{date}<p>{info}</p><a class="btn lime" href="{e(t['url'])}" target="_blank" rel="noopener">Details &amp; Anmeldung ↗</a></article>"""
    gal="".join(f'<img class="photo reveal" src="/assets/images/{n}.jpg" width="1350" height="1800" loading="lazy" alt="{e(a)}">' for n,a in [
        ("siegerehrung","Siegerehrung mit Pokalen bei einem Pickleball-Turnier in Neumarkt"),
        ("team-pokale","Team mit Pokalen nach einem Turnier bei Piba Neumarkt"),
        ("turnier-zuschauer","Zuschauer und Spieler bei einem Pickleball-Turnier in Neumarkt"),
        ("viel-los","Viel los bei einem Pickleball-Turnier auf den Courts in Neumarkt")])
    faq_h="".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q,a in T_FAQ)
    fs={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in T_FAQ]}
    body=f"""<section class="thero"><div class="wrap split"><div><p class="crumbs" style="color:#bbb"><a href="/">Start</a> / Events / Turniere</p><p class="eyebrow" style="color:var(--lime)">Turniere 2027</p>
<h1>Hier wird um den Sieg gespielt.</h1>
<p class="lead">Volksfest Open und Altstadtfest Open: zwei Highlights im Turnierjahr auf unseren Outdoor-Courts in Neumarkt. Bei uns haben schon Spielerinnen und Spieler aus ganz Deutschland gespielt, darunter einige der besten Europas.</p>
<div class="cta-row"><a class="btn lime" href="#highlights">Zu den Turnieren</a><a class="btn ghostw" href="/kontakt">Kontakt &amp; Anfahrt</a></div>
<div class="tstats"><div><b>1.000+</b><span>Spieler bisher</span></div><div><b>2</b><span>Turniere 2027</span></div><div><b>3</b><span>Outdoor-Courts</span></div></div></div>
<img class="photo thero-img" src="/assets/images/siegerehrung.jpg" width="1350" height="1800" alt="Siegerehrung mit Pokalen bei einem Pickleball-Turnier von Piba Neumarkt in Neumarkt"></div></section>
<section class="dark" id="highlights" style="padding-top:0"><div class="wrap"><div class="head"><p class="eyebrow">Highlights</p><h2>Die Turniere 2027</h2></div><div class="tgrid">{cards}</div></div></section>
<section><div class="wrap"><div class="head"><p class="eyebrow">Rückblick</p><h2>So sehen Turniere bei uns aus</h2></div><div class="grid3 tgal">{gal}</div></div></section>
<section style="padding-top:0"><div class="wrap"><div class="grid3">
<div class="feat"><div class="ic">🏟️</div><h3>Profi-Belag</h3><p>3 Outdoor-Courts mit hochwertigem Rebound-Ace-Belag.</p></div>
<div class="feat"><div class="ic">🌍</div><h3>Spieler aus ganz Deutschland</h3><p>Über 1.000 Spielerinnen und Spieler haben seit April 2024 bei uns gespielt.</p></div>
<div class="feat"><div class="ic">🤝</div><h3>Community</h3><p>Pickleball verbindet: gemeinsam spielen, feiern und Pokale verteilen.</p></div></div></div></section>
<section class="dark"><div class="wrap" style="max-width:860px"><div class="head"><h2>Häufige Fragen</h2></div><div class="faqdark">{faq_h.replace("<details>","<details style='border-color:#2a2a2a'>").replace("<p>","<p style='color:#b5b5b5'>")}</div></div></section>"""
    pages["turniere"]=layout("turniere","Pickleball Turniere Neumarkt | Volksfest & Altstadtfest Open",
        "Pickleball-Turniere in Neumarkt in der Oberpfalz: Volksfest Open und Altstadtfest Open 2027. Infos und Anmeldung bei Piba Neumarkt.",body,[org_schema(),fs])
tournaments_page()

# ───── LIGA 2027 (Entwurf mit Beispieldaten) ─────
def av(n, h): return f'<span class="av" style="--h:{h}" aria-hidden="true">{n}</span>'
def pl(name, h):
    ini = "".join(w[0] for w in name.replace(".","").split()[:2]).upper()
    return av(ini, h)
HUES = {"Lena B.":205,"Tom R.":160,"Mia S.":330,"Jonas K.":30,"Sarah W.":280,"Felix H.":190,"Nina P.":350,"Paul M.":95,"Clara D.":250,"Ben L.":15,"Lara H.":120,"Kai O.":300,
        "Max T.":210,"Julia F.":320,"David N.":150,"Emma G.":45,"Leon A.":260,"Sophie V.":340,"Noah E.":180,"Hannah C.":20}
def sets_won(sets): return sum(1 for x,y in sets if x>y), sum(1 for x,y in sets if y>x)
def team(names, sets, side):
    mine = [x[side] for x in sets]; other = [x[1-side] for x in sets]
    win = sum(m>o for m,o in zip(mine,other)) > sum(o>m for m,o in zip(mine,other))
    avs = "".join(pl(n, HUES[n]) for n in names)
    chips = "".join(f'<b class="{"w" if m>o else ""}">{m}</b>' for m,o in zip(mine,other))
    return f'<div class="lg-row{" win" if win else ""}"><span class="avs">{avs}</span><span class="lg-n">{" &amp; ".join(names)}</span><span class="lg-s">{chips}</span></div>'
def match_html(m):
    t1,t2,sets = m
    return f'<div class="lg-m">{team(t1,sets,0)}{team(t2,sets,1)}</div>'
def standings(matches, dupr):
    st = {}; wins = {}
    for t1,t2,sets in matches:
        w1,w2 = sets_won(sets); d1 = sum(x-y for x,y in sets)
        k1,k2 = tuple(t1),tuple(t2)
        for k,won,d in ((k1,w1>w2,d1),(k2,w2>w1,-d1)):
            r = st.setdefault(k,[0,0,0]); r[0]+=1; r[1]+=1 if won else 0; r[2]+=d
        wins[(k1,k2)] = w1>w2; wins[(k2,k1)] = w2>w1
    def h2h(k, group):  # Siege im direkten Vergleich innerhalb der punktgleichen Gruppe
        return sum(1 for o in group if o!=k and wins.get((k,o)))
    groups = {}
    for k,r in st.items(): groups.setdefault(r[1],[]).append(k)
    order = []
    for sg in sorted(groups, reverse=True):
        g = groups[sg]
        order += sorted(g, key=lambda k:(-h2h(k,g),-st[k][2],k))
    return [(list(k),st[k][0],st[k][1],2*st[k][1],st[k][2],[dupr[x] for x in k]) for k in order]
def table(rows, first="Spieler:in"):
    body = ""
    for i,(ns,sp,sg,pk,d,du) in enumerate(rows,1):
        diff = f"+{d}" if d>0 else (f"−{abs(d)}" if d<0 else "0")
        avs = "".join(pl(n,HUES[n]) for n in ns)
        names = "<br>".join(ns); dus = "<br>".join(du)
        cls = "gold" if i<=2 else ("po" if i<=6 else "")
        if i==6: cls += " lastpo"
        body += f'<tr class="{cls}"><td><b class="rk">{i}</b></td><td><span class="lg-pn"><span class="avs">{avs}</span><span class="lg-nm">{names}</span></span></td><td>{sp}</td><td>{sg}</td><td><b>{pk}</b></td><td>{diff}</td><td class="lg-du">{dus}</td></tr>'
    return f'<div class="lg-tw"><table class="lg-table"><thead><tr><th>#</th><th>{first}</th><th title="Spiele">Sp</th><th title="Siege">S</th><th title="Punkte: 2 pro Sieg">Pkt</th><th title="Punktedifferenz">Diff</th><th>DUPR</th></tr></thead><tbody>{body}</tbody></table></div><p class="lg-leg">Sp = Spiele · S = Siege · Pkt = Punkte (2 pro Sieg) · Diff = Punktedifferenz</p><p class="lg-key"><span class="g"><i></i>Platz 1–2: fürs Halbfinale gesetzt</span><span class="p"><i></i>Platz 3–6: Playoffs</span></p>'
def upcoming():
    return "".join(f'<li><b>Spieltag {n}</b><span>{m}</span><em>Termin folgt</em></li>' for n,m in ((4,"April"),(5,"Mai"),(6,"Juni")))
def liga_block(eyebrow, h2, intro, days, dupr, first="Spieler:in", show=None, note="Zwei Gewinnsätze bis 11", upc=None, extra=""):
    allm = [m for d in days for m in d]
    lastm = days[-1] if show is None else days[-1][:show]
    last = "".join(match_html(m) for m in lastm)
    return f"""<section style="padding-top:0"><div class="wrap"><div class="head"><p class="eyebrow">{eyebrow}</p><h2>{h2}</h2><p>{intro}</p></div>
<div class="lg-board reveal">
<div class="lg-card"><span class="lg-rib">Beispieldaten</span><h3>Letzter Spieltag</h3><p class="lg-sub">Spieltag 3 · Beispiel</p><p class="lg-leg" style="margin:-8px 0 14px">{note}</p>{last}
<h3 style="margin-top:26px">Nächste Spieltage</h3><ul class="lg-up">{upc or upcoming()}</ul></div>
<div class="lg-card"><span class="lg-rib">Beispieldaten</span><h3>Tabelle</h3><p class="lg-sub">Stand nach Spieltag 3</p>{table(standings(allm,dupr),first)}</div>
</div>{extra}</div></section>"""
R = lambda *x: list(x)
import random as _rnd, math as _math
EINZEL_DUPR = {"Max T.":"3.92","Julia F.":"3.80","David N.":"3.66","Jan S.":"3.58","Emma G.":"3.52","Pia R.":"3.45","Leon A.":"3.41","Eric B.":"3.35","Sophie V.":"3.29","Tina M.":"3.20","Noah E.":"3.12","Hannah C.":"3.01","Lisa K.":"2.95"}
EP = list(EINZEL_DUPR)
HUES.update({"Pia R.":100,"Jan S.":230,"Tina M.":10,"Eric B.":170,"Lisa K.":290})
def _sets(rng, win_first):
    def one(wn):  # (Punkte Sieger des Satzes, Punkte Verlierer)
        if rng.random()<0.15: l=rng.choice([10,11]); return (l+2,l)
        return (11, rng.randint(2,9))
    two = rng.random()<0.6
    res=[]
    order = ["w","w"] if two else rng.choice([["w","l","w"],["l","w","w"]])
    for o in order:
        w,l = one(0)
        res.append((w,l) if o=="w" else (l,w))
    return res if win_first else [(y,x) for x,y in res]
_rng=_rnd.Random(7)
EINZEL_DAYS=[]
for k in (1,2,3):  # Spieltag k: jeder spielt genau 2 Spiele (Gegner i+k und i-k)
    day=[]
    for i in range(13):
        a_,b_=EP[i],EP[(i+k)%13]
        pa=1/(1+_math.exp(-(float(EINZEL_DUPR[a_])-float(EINZEL_DUPR[b_]))*4))
        day.append(([a_],[b_],_sets(_rng,_rng.random()<pa)))
    EINZEL_DAYS.append(day)
DT = [["Lena B.","Sarah W."],["Tom R.","Clara D."],["Mia S.","Felix H."],["Nina P.","Ben L."],["Jonas K.","Lara H."],["Paul M.","Kai O."],["Ole M.","Ida W."],["Luca B.","Rosa K."],["Eva S.","Finn R."],["Zoe T.","Karl D."]]
DOPPEL_DUPR = {"Lena B.":"3.84","Sarah W.":"3.37","Tom R.":"3.62","Clara D.":"3.33","Mia S.":"3.55","Felix H.":"3.30","Nina P.":"3.41","Ben L.":"3.21","Jonas K.":"3.49","Lara H.":"3.12","Paul M.":"3.26","Kai O.":"2.98","Ole M.":"3.70","Ida W.":"3.18","Luca B.":"3.44","Rosa K.":"3.06","Eva S.":"3.38","Finn R.":"3.15","Zoe T.":"3.28","Karl D.":"3.02"}
HUES.update({"Ole M.":60,"Ida W.":310,"Luca B.":200,"Rosa K.":340,"Eva S.":130,"Finn R.":220,"Zoe T.":25,"Karl D.":275})
_rng2=_rnd.Random(11)
def _circle(n):  # Runden eines Jeder-gegen-jeden (n gerade)
    idx=list(range(n)); rounds=[]
    for _ in range(n-1):
        rounds.append([(idx[i],idx[n-1-i]) for i in range(n//2)])
        idx=[idx[0]]+[idx[-1]]+idx[1:-1]
    return rounds
_rd=_circle(len(DT)); _str=lambda t: sum(float(DOPPEL_DUPR[x]) for x in t)/2
DOPPEL_DAYS=[]
for k in range(3):  # Spieltag = zwei Runden, jedes Team spielt genau 2 Mal
    day=[]
    for rnd in (_rd[2*k],_rd[2*k+1]):
        for i,j in rnd:
            a_,b_=DT[i],DT[j]
            pa=1/(1+_math.exp(-(_str(a_)-_str(b_))*4))
            day.append((a_,b_,_sets(_rng2,_rng2.random()<pa)))
    DOPPEL_DAYS.append(day)
DOPPEL_UPC = '<li><b>Spieltag 4</b><span>August</span><em>Termin folgt</em></li><li><b>Spieltag 5</b><span>Sa 04.09.</span><em>geplant</em></li><li><b>Finaltag</b><span>So 03.10.</span><em>geplant</em></li>'
DOPPEL_INFO = """<div class="grid2 four" style="margin-top:36px">
<div class="feat reveal"><div class="ic">📅</div><h3>Termine 2027 (geplant)</h3><p>Hauptrunde jeweils am 1. Samstag im Monat:<br><b>01.05. · 05.06. · 03.07. · August (folgt) · 04.09.</b><br>Finaltag: <b>So 03.10.2027</b>, am Tag nach dem Einzel-Finale.<br>Start gegen 10 Uhr, im Sommer gegen 9 Uhr. Bei Regen weichen wir auf den Sonntag aus.</p></div>
<div class="feat reveal"><div class="ic">🎾</div><h3>Spielmodus &amp; Wertung</h3><p>Maximal 11 Teams, jeder gegen jeden einmal. Pro Spieltag spielt euer Team genau 2 Ligaspiele, die Paarungen stehen vorher fest. Best of 3, Sätze bis 11, 2 Punkte Vorsprung, maximal bis 13. Sieg = 2 Punkte, bei Gleichstand zählt der direkte Vergleich, dann die Punktedifferenz.</p></div>
<div class="feat reveal"><div class="ic">👫</div><h3>Frauen, Männer, Mixed</h3><p>Alle Teams spielen in einer gemeinsamen Tabelle. Du hast noch keinen Partner oder keine Partnerin? Trag dich trotzdem ein, wir helfen bei der Suche.</p></div>
<div class="feat reveal"><div class="ic">🏆</div><h3>Finaltag: Top 6</h3><p>Die besten 6 Teams spielen am Sonntag, 3. Oktober die Playoffs. Platz 1 und 2 sind fürs Halbfinale gesetzt, im Viertelfinale spielen 3 gegen 6 und 4 gegen 5. Danach Halbfinale, Finale und Spiel um Platz 3. Das Siegerteam wird <b>Doppelmeister Neumarkt 2027</b>.</p></div></div>"""
DOPPEL = liga_block("Doppelliga","Doppelliga: alle zusammen an einem Tag.",
  "Ihr spielt als festes Team: Frauen-, Männer- und Mixed-Teams treten gemeinsam in einer Liga an. Jede und jeder kann mitmachen. Gespielt wird nach DUPR, alle Ergebnisse werden in DUPR eingetragen. Der Spieltag ist immer am 1. Samstag im Monat, los geht es am 1. Mai 2027. Anmeldung und Details folgen im Februar 2027.",
  DOPPEL_DAYS, DOPPEL_DUPR, "Team", show=4, note="Zwei Gewinnsätze bis 11 · Auswahl aus 10 Spielen · Beispiel", upc=DOPPEL_UPC, extra=DOPPEL_INFO)
EINZEL_UPC = "".join(f'<li><b>Spieltag {n}</b><span>{d}</span><em>geplant</em></li>' for n,d in ((4,"Sa 31.07."),(5,"Sa 28.08."),(6,"Sa 25.09.")))
EINZEL_INFO = """<div class="grid2 four" style="margin-top:36px">
<div class="feat reveal"><div class="ic">📅</div><h3>Termine 2027 (geplant)</h3><p>Hauptrunde jeweils am letzten Samstag im Monat:<br><b>24.04. · 29.05. · 26.06. · 31.07. · 28.08. · 25.09.</b><br>Finaltag: <b>Sa 02.10.2027</b><br>Bei Regen an einem Spieltag weichen wir auf den Sonntag am selben Wochenende aus. Start gegen 10 Uhr, im Sommer gegen 9 Uhr.</p></div>
<div class="feat reveal"><div class="ic">🎾</div><h3>Spielmodus &amp; Wertung</h3><p>Maximal 13 Spieler, jeder gegen jeden einmal. Pro Spieltag spielst du genau 2 Ligaspiele, die Paarungen stehen vorher fest. Best of 3, Sätze bis 11, 2 Punkte Vorsprung, maximal bis 13. Sieg = 2 Punkte, bei Gleichstand zählt der direkte Vergleich, dann die Punktedifferenz.</p></div>
<div class="feat reveal"><div class="ic">🏆</div><h3>Finaltag: Top 6</h3><p>Die besten 6 der Hauptrunde spielen die Playoffs. Platz 1 und 2 sind fürs Halbfinale gesetzt, im Viertelfinale spielen 3 gegen 6 und 4 gegen 5. Danach Halbfinale, Finale und Spiel um Platz 3. Alle anderen spielen Fun-Doppel und Open Play.</p></div>
<div class="feat reveal"><div class="ic">🥇</div><h3>Titel &amp; Preise</h3><p>Der Sieger der Hauptrunde bekommt einen kleinen Preis. Wer das Finale gewinnt, wird <b>Einzelmeister/in Neumarkt 2027</b> und bekommt Pokal und Gutschein. Zum Finaltag gibt es eine gemeinsame Siegerehrung.</p></div></div>"""
EINZEL = liga_block("Einzelliga","Einzelliga: du gegen den Rest.",
  "Du meldest dich allein an und spielst im Einzel, maximal 13 Spieler. Gespielt wird nach DUPR, alle Ergebnisse werden dort eingetragen. Der Spieltag ist immer am letzten Samstag im Monat, von April bis September 2027, danach folgt der Finaltag. Anmeldung und Details folgen im Februar 2027.",
  EINZEL_DAYS, EINZEL_DUPR, show=4, note="Zwei Gewinnsätze bis 11 · Auswahl aus 13 Spielen", upc=EINZEL_UPC, extra=EINZEL_INFO)
GUT_ZU_WISSEN = """<section style="padding-top:0"><div class="wrap"><div class="head"><p class="eyebrow">Für beide Ligen</p><h2>Gut zu wissen.</h2></div>
<div class="grid2 four">
<div class="feat reveal"><div class="ic">🙋</div><h3>Für wen?</h3><p>Für alle ab 16 Jahren, vom Anfänger bis zum Profi. Dein Spielniveau zeigt später die DUPR-Wertung, du musst vorher nichts beweisen.</p></div>
<div class="feat reveal"><div class="ic">⏱️</div><h3>Wie viel Zeit?</h3><p>Pro Spieltag spielst du 2 Spiele. Plane etwa 2 bis 3 Stunden vor Ort ein, inklusive Aufwärmen und Zuschauen.</p></div>
<div class="feat reveal"><div class="ic">🎯</div><h3>DUPR</h3><p>Du brauchst ein DUPR-Konto, das ist kostenlos. Wir helfen dir bei der Einrichtung. Die Ergebnisse tragen wir für euch ein.</p></div>
<div class="feat reveal"><div class="ic">🎒</div><h3>Ausrüstung</h3><p>Leihschläger gibt es bei uns. Eigene Schläger sind natürlich willkommen.</p></div>
<div class="feat reveal"><div class="ic">📋</div><h3>Plätze</h3><p>Einzel max. 13 Spieler, Doppel max. 11 Teams. Sind alle Plätze vergeben, kommst du auf die Warteliste. Gestartet wird ab 8 Spielern bzw. 6 Teams.</p></div>
<div class="feat reveal"><div class="ic">💬</div><h3>Auf dem Laufenden</h3><p>Paarungen, Tabellen und Neuigkeiten gibt es in unserer WhatsApp-Community und auf Instagram.</p></div>
<div class="feat reveal"><div class="ic">📍</div><h3>Wo?</h3><p>Auf unseren 3 Courts im Freien: Dreiangelweg 2a, 92318 Neumarkt in der Oberpfalz.</p></div>
<div class="feat reveal"><div class="ic">🔁</div><h3>Spieltag verpasst?</h3><p>Sag rechtzeitig Bescheid, dann holst du das Spiel innerhalb von 3 Wochen nach. Bist du länger weg, finden wir eine Lösung.</p></div>
</div></div></section>"""
lg_faq = [("Wann startet die Liga?","Die Einzelliga startet am Samstag, 24. April 2027, die Doppelliga am Samstag, 1. Mai 2027. Beide enden mit einem Finalwochenende: Einzel-Finale am Samstag, 2. Oktober, Doppel-Finale am Sonntag, 3. Oktober 2027. Die Anmeldung öffnet voraussichtlich im Februar 2027. Wenn du dich jetzt unverbindlich einträgst, melden wir uns bei dir."),
  ("Ist der Eintrag auf der Seite verbindlich?","Nein. Du trägst nur dein Interesse ein und verpflichtest dich zu nichts. Wir melden uns bei dir, sobald die Anmeldung startet."),
  ("Wer kann in der Doppelliga mitspielen?","Alle ab 16 Jahren. Ihr spielt als festes Zweier-Team, Frauen-, Männer- und Mixed-Teams treten gemeinsam in einer Liga an. Maximal 11 Teams."),
  ("Ich habe keinen Doppelpartner. Kann ich trotzdem mitmachen?","Ja, trag dich ein und schreib es ins Nachrichtenfeld. Wir helfen bei der Partnersuche."),
  ("Wie funktioniert die Einzelliga?","Du meldest dich einzeln an. Maximal 13 Spieler spielen jeder gegen jeden einmal, pro Spieltag mit genau 2 Ligaspielen. Die Top 6 der Hauptrunde spielen am Finaltag um den Titel."),
  ("Ich bin Anfänger. Ist die Liga etwas für mich?","Ja. Alle Spielstärken sind willkommen. Du spielst gegen alle anderen, deine DUPR-Wertung zeigt dein Niveau und entwickelt sich mit jedem Spiel."),
  ("Was ist DUPR?","DUPR ist ein Wertungssystem für Pickleball. In unserer Liga werden alle Ergebnisse in DUPR eingetragen. Das Konto ist kostenlos, wir helfen dir bei der Einrichtung."),
  ("Wie wird gespielt?","Best of 3, Sätze bis 11 mit 2 Punkten Vorsprung, maximal bis 13. Für die Tabelle gibt es 2 Punkte pro Sieg. Bei Gleichstand zählt zuerst der direkte Vergleich, dann die Punktedifferenz."),
  ("Wann ist der Spieltag und um wie viel Uhr?","Doppel: immer am 1. Samstag im Monat (1.5., 5.6., 3.7., August folgt, 4.9.). Einzel: immer am letzten Samstag im Monat, von April bis September 2027 (24.04., 29.05., 26.06., 31.07., 28.08., 25.09.). Start im Frühling gegen 10 Uhr, im Sommer gegen 9 Uhr. Bei Regen gibt es einen Ausweichtermin am Sonntag."),
  ("Was passiert, wenn ich einen Spieltag nicht kann?","Kein Problem, sag nur rechtzeitig Bescheid. Du holst das Spiel innerhalb von 3 Wochen nach: Court buchen und per WhatsApp mit deinem Gegner absprechen. Bist du länger weg, zum Beispiel im Urlaub, sprich uns an, dann finden wir eine Sonderlösung. Wird ein Spiel ohne Absage gar nicht nachgeholt, wird es für den gewertet, der nicht abgesagt hat."),
  ("Brauche ich einen eigenen Schläger?","Nein. Leihschläger gibt es bei uns."),
  ("Was passiert, wenn mehr Leute mitspielen wollen?","Dann gibt es eine Warteliste. Rückt jemand nach, melden wir uns bei dir."),
  ("Wie läuft der Finaltag?","Die Top 6 der Hauptrunde spielen die Playoffs, im Einzel am Samstag, 2. Oktober, im Doppel am Sonntag, 3. Oktober 2027: Viertelfinale (3 gegen 6, 4 gegen 5), Halbfinale mit den gesetzten Plätzen 1 und 2, dann Finale und Spiel um Platz 3. Die Teilnahme bestätigst du bis Mittwoch vor dem Finaltag. Alle anderen spielen Fun-Doppel und Open Play."),
  ("Was kostet die Teilnahme?","Das steht noch nicht fest. Wir informieren alle, die ihr Interesse gemeldet haben, sobald es Details gibt.")]
lg_faq_h = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in lg_faq)
lg_fs = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in lg_faq]}
lg_form_old = f"""<section class="dark" id="interesse"><div class="wrap" style="max-width:820px"><div class="head"><p class="eyebrow">Interesse melden</p><h2>Ich bin dabei.</h2><p>Sag uns, dass du mitspielen willst. Wir melden uns, sobald die Liga steht.</p></div>
<form id="ligaform" class="wizard" novalidate><p class="wsub" style="margin-bottom:14px">Wofür interessierst du dich?</p>
<div class="opts"><label class="opt"><input type="checkbox" name="liga" value="Doppelliga"><span><b>Doppelliga</b><small>Frauen, Männer, Mixed</small></span></label><label class="opt"><input type="checkbox" name="liga" value="Einzelliga"><span><b>Einzelliga</b><small>Ich melde mich allein an</small></span></label></div>
<div class="fields" style="margin-top:22px"><label>Name *<input name="name" autocomplete="name" required></label><label>E-Mail *<input type="email" name="email" autocomplete="email" required></label><label>Telefon (optional)<input type="tel" name="tel" autocomplete="tel"></label><label>DUPR-Wertung (optional)<input name="dupr" inputmode="decimal" placeholder="z. B. 3.2"></label><label class="full">Nachricht (optional)<textarea name="msg" rows="3"></textarea></label></div>
<p class="werr" id="lerr" role="alert" hidden></p>
<div class="wnav"><button type="submit" class="btn lime">Ich bin dabei</button></div>
<p class="vnote" style="margin-top:14px">Beim Absenden öffnet sich dein E-Mail-Programm mit einer vorbereiteten Nachricht an uns. Wir nutzen deine Angaben nur, um dich über die Liga zu informieren. Mehr dazu in der <a href="/datenschutz" style="color:#fff">Datenschutzerklärung</a>.</p>
<div id="ldone" class="notice" hidden><b>Fast geschafft!</b>Dein E-Mail-Programm öffnet sich. Falls nicht, schick uns den Text bitte an <a id="lmail" href="#"></a>.<br><button type="button" class="btn sm ghost" id="lcopy" style="margin-top:12px">Text kopieren</button></div></form></div></section>"""
lg_form_new = f"""<section class="dark" id="interesse"><div class="wrap" style="max-width:820px"><div class="head"><p class="eyebrow">Interesse melden</p><h2>Ich bin dabei.</h2><p>Sag uns, dass du mitspielen willst. Du bekommst gleich eine Bestätigung per E-Mail und wir melden uns, sobald die Anmeldung startet.</p></div>
<form id="ligaform" class="wizard" data-endpoint="{LIGA_ENDPOINT}" novalidate><p class="wsub" style="margin-bottom:14px">Wofür interessierst du dich?</p>
<div class="opts"><label class="opt"><input type="checkbox" name="liga" value="Doppelliga"><span><b>Doppelliga</b><small>Frauen, Männer, Mixed</small></span></label><label class="opt"><input type="checkbox" name="liga" value="Einzelliga"><span><b>Einzelliga</b><small>Ich melde mich allein an</small></span></label></div>
<div class="fields" style="margin-top:22px"><label>Name *<input name="name" autocomplete="name" required></label><label>E-Mail *<input type="email" name="email" autocomplete="email" required></label><label>Telefon (optional)<input type="tel" name="tel" autocomplete="tel"></label><label>DUPR-Wertung (optional)<input name="dupr" inputmode="decimal" placeholder="z. B. 3.2"></label><label class="full">Doppelpartner:in (optional)<input name="partner" placeholder="Mit wem willst du im Doppel antreten?"></label><label class="full">Nachricht (optional)<textarea name="msg" rows="3"></textarea></label></div>
<div style="position:absolute;left:-9999px" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
<label style="display:flex;gap:10px;align-items:flex-start;margin-top:20px;font-size:14px"><input type="checkbox" name="consent" style="margin-top:4px"><span>Ich bin einverstanden, dass Piba Neumarkt meine Angaben speichert, um mich über die Liga zu informieren. Mehr dazu in der <a href="/datenschutz" style="color:#fff">Datenschutzerklärung</a>.</span></label>
<p class="werr" id="lerr" role="alert" hidden></p>
<div class="wnav"><button type="submit" class="btn lime" id="lbtn">Ich bin dabei</button></div>
<div id="ldone" class="notice" style="margin-top:22px;color:#111" hidden><b>Danke, du bist auf der Liste! 🏆</b>Wir haben dir eine Bestätigung per E-Mail geschickt. Schau bitte auch im Spam-Ordner nach. Sobald die Anmeldung startet, melden wir uns bei dir.</div>
<div id="lfail" class="notice" style="margin-top:22px;color:#111" hidden><b>Das hat leider nicht geklappt.</b>Schreib uns bitte kurz an <a href="mailto:{C['email']}?subject=Interesse%20an%20der%20Piba-Liga%202027">{C['email']}</a>, dann tragen wir dich ein.</div></form></div></section>"""
lg_form = lg_form_new if LIGA_ENDPOINT else lg_form_old
lg_facts = [("🎯","DUPR-Wertung","Alle Ergebnisse werden in DUPR eingetragen."),("📅","Fester Spieltag","Doppel am 1. Samstag, Einzel am letzten Samstag im Monat, immer vormittags."),("🤝","Für alle offen","Auch Anfänger sind willkommen. Doppel im festen Team: Frauen, Männer und Mixed gemeinsam."),("🔁","Spieltag verpasst?","Kein Problem: Du holst das Spiel innerhalb von 3 Wochen nach, wenn du rechtzeitig Bescheid sagst.")]
lg_body = f"""<section class="page-hero"><div class="wrap split"><div><p class="crumbs"><a href="/">Start</a> / Events / Liga 2027</p>
<p class="lg-badge"><i></i>Start 2027</p><h1>Die Piba-Liga kommt.</h1>
<p class="lead">2027 starten wir bei uns in Neumarkt einen Ligabetrieb: eine Doppelliga für alle und eine Einzelliga. Gespielt wird nach DUPR, an einem festen Spieltag im Monat. Die Einzelliga startet am 24. April, die Doppelliga am 1. Mai 2027. Die Finals spielen wir am Wochenende 2./3. Oktober: Einzel am Samstag, Doppel am Sonntag. Trag dich jetzt unverbindlich ein, dann melden wir uns, sobald die Anmeldung startet.</p>
<div class="cta-row"><a class="btn" href="#interesse">Ich bin dabei</a><a class="btn ghost" href="#doppel">Beispiel ansehen</a></div></div>
<img class="photo" src="/assets/images/gruppe-turnier.jpg" width="1800" height="1200" alt="Pickleball-Spielerinnen und -Spieler bei einem Turnier auf den Courts von Piba Neumarkt in Neumarkt" style="aspect-ratio:4/3;object-fit:cover;object-position:center 50%"></div></section>
<section style="padding-top:0"><div class="wrap"><div class="grid2 four">{"".join(f'<div class="feat reveal"><div class="ic">{i}</div><h3>{t}</h3><p>{d}</p></div>' for i,t,d in lg_facts)}</div>
<p class="notice" style="margin-top:32px"><b>Der Plan steht, die Anmeldung öffnet im Frühjahr:</b>Der Eintrag unten ist unverbindlich. Die Spieltage und Tabellen weiter unten sind <b style="display:inline">Beispiele mit erfundenen Namen</b>, damit du siehst, wie es später aussehen wird.</p></div></section>
<div id="doppel"></div>{DOPPEL}<div id="einzel"></div>{EINZEL}{GUT_ZU_WISSEN}{lg_form}
<section><div class="wrap" style="max-width:860px"><div class="head"><h2>Häufige Fragen zur Liga</h2></div><div class="faq">{lg_faq_h}</div></div></section>"""
pages["liga"] = layout("liga","Pickleball Liga Neumarkt 2027 | Doppel & Einzel – Piba Neumarkt",
  "Pickleball-Liga in Neumarkt ab 2027: Doppelliga für alle und Einzelliga, Wertung über DUPR, fester Spieltag im Monat. Jetzt Interesse melden.",
  lg_body,[org_schema(),lg_fs])


event_page("feriencamps",
  "Pickleball Feriencamps für Kinder in Neumarkt | Piba Neumarkt",
  "Pickleball-Feriencamps für Kinder in Neumarkt in der Oberpfalz: spielerisch Pickleball lernen in den Schulferien. Infos und Anfrage.",
  "Feriencamps", "Feriencamps für Kinder",
  "In den Schulferien Pickleball ausprobieren oder vertiefen: draußen, mit Spaß und mit Trainerinnen und Trainern. Termine geben wir hier bekannt.",
  "kinder-gruppe.jpg", "Kinder mit Pickleball-Schlägern und Trainern auf den Courts von Piba Neumarkt in Neumarkt", "Camp-Infos anfragen",
  mail("Anfrage Feriencamp Piba Neumarkt","Hallo, wir interessieren uns für ein Feriencamp.\n\nAlter des Kindes:\nWunschzeitraum:"),
  [("☀️","Draußen spielen","Unsere Courts liegen im Freien in Neumarkt. Das Camp findet bei passendem Wetter statt."),
   ("🧒","Für Kinder","Spielerisch Technik und Regeln lernen, ohne Leistungsdruck."),
   ("📅","Termine folgen","Wir tragen die Ferientermine hier ein, sobald sie feststehen.")],
  [("Für welches Alter sind die Camps?","Die Altersgruppen legen wir bei den Terminen fest. Schreib uns das Alter deines Kindes, wir melden uns."),
   ("Was muss mein Kind mitbringen?","Sportkleidung und Sportschuhe sowie etwas zu trinken. Schläger können wir stellen."),
   ("Wann gibt es Termine?","Sobald sie feststehen, stehen sie hier. Mit einer Anfrage informieren wir dich direkt.")],
  extra='<p class="notice" style="margin-top:32px"><b>Aktuell:</b> Termine folgen. Wir tragen sie hier ein, sobald sie feststehen.</p><div class="split" style="margin-top:56px;align-items:center"><img class="photo" src="/assets/images/jugend-gruppe.jpg" width="1400" height="1050" loading="lazy" alt="Jugendgruppe beim Pickleball-Schnuppern auf den Courts von Piba Neumarkt in Neumarkt"><div class="prose"><h2>Auch für Jugendliche</h2><p>Schulklassen und Jugendgruppen sind bei uns willkommen. Wir stimmen Spielformat und Ablauf auf euch ab. Schreib uns einfach, was ihr plant.</p></div></div>')

event_page("pickleball-brunch",
  "Pickleball & Brunch in Neumarkt | Event bei Piba Neumarkt",
  "Pickleball & Brunch in Neumarkt: Spielen auf den Outdoor-Courts und dazu selbst gebackene Leckereien von Sophie. Infos und Anfrage bei Piba Neumarkt.",
  "Pickleball &amp; Brunch", "Pickleball &amp; Brunch",
  "Erst spielen, dann genießen: Bei Pickleball &amp; Brunch versorgt uns Sophie mit selbst gebackenen Leckereien, während auf den Courts gespielt wird.",
  "brunch-zelt.jpg", "Brunch-Tisch mit Leckereien neben den Pickleball-Courts von Piba Neumarkt in Neumarkt", "Brunch-Infos anfragen",
  mail("Anfrage Pickleball & Brunch","Hallo, wir interessieren uns für Pickleball & Brunch.\n\nWunschtermin:\nAnzahl Personen:"),
  [("🏓","Spielen","Open-Play-Runden auf unseren 3 Outdoor-Courts, Schläger und Bälle stellen wir."),
   ("🥐","Genießen","Sophie bäckt und bereitet die Leckereien selbst zu."),
   ("📅","Termine folgen","Wir tragen die Termine hier ein, sobald sie feststehen.")],
  [("Wann findet Pickleball &amp; Brunch statt?","Termine geben wir hier bekannt, sobald sie feststehen. Mit einer Anfrage informieren wir dich direkt."),
   ("Brauche ich Vorkenntnisse?","Nein. Die wichtigsten Regeln erklären wir zu Beginn."),
   ("Wo findet das Event statt?",f"Auf unseren Outdoor-Courts in Neumarkt, {ADDR}.")],
  extra='<div class="grid2" style="margin-top:56px">'+"".join(f'<img class="photo" src="/assets/images/{n}.jpg" width="{w}" height="{h}" loading="lazy" alt="{a}" style="aspect-ratio:4/5;object-fit:cover">' for n,w,h,a in [("brunch-bowls",1050,1400,"Selbst gemachte Bowls und Porridge beim Pickleball-Brunch"),("brunch-gaeste",644,1400,"Gäste am Brunch-Tisch neben den Pickleball-Courts")])+'</div>')

# ───────── KONTAKT ─────────
ct = f'''<section class="page-hero"><div class="wrap"><p class="crumbs"><a href="/">Start</a> / Kontakt</p><h1>Kontakt &amp; Anfahrt</h1></div></section>
<section style="padding-top:0"><div class="wrap grid2"><div class="feat info"><h3 style="margin-bottom:16px">Piba Neumarkt</h3><p><strong>Adresse</strong>{ADDR}</p><p><strong>E-Mail</strong><a href="mailto:{C['email']}">{C['email']}</a></p>{f'<p><strong>Telefon</strong><a href="tel:{C["phone"].replace(" ","")}">{C["phone"]}</a></p>' if C['phone'] else ''}
<p><strong>Social</strong><a href="{C['instagram']}" target="_blank" rel="noopener">Instagram @pibaneumarkt</a><br><a href="{C['whatsapp_group']}" target="_blank" rel="noopener">WhatsApp-Community</a></p>
<a class="btn sm" target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&query={e(ADDR.replace(' ','+'))}">Route in Google Maps</a></div>
<div class="feat"><h3 style="margin-bottom:12px">Öffnungszeiten</h3><ul class="hours">{"".join(f"<li><span>{a}</span><b>{b}</b></li>" for a,b in HOURS)}</ul></div></div></section>'''
pages["kontakt"] = layout("kontakt", "Kontakt & Anfahrt | Piba Neumarkt Pickleball Neumarkt", f"Piba Neumarkt, {ADDR}. Adresse, Öffnungszeiten, Kontakt.", ct, [org_schema()])



# ───────── ÜBER UNS ─────────
about = f"""<section class="page-hero"><div class="wrap split"><div><p class="crumbs"><a href="/">Start</a> / Über uns</p><h1>Wie Pickleball Neumarkt entstand</h1>
<p class="lead">Aus einem Marketing-Trip nach Indianapolis wurde Pickleball auf Omas Tennisplatz – heute spielen bei uns Menschen aus ganz Deutschland.</p>
<div class="cta-row"><a class="btn" href="/platz-buchen">Platz buchen</a><a class="btn ghost" href="/kontakt">Kontakt</a></div></div>
{img("team-pokale",1350,1800,"Das Piba-Neumarkt-Team und Turnierteilnehmer mit Pokalen auf den Courts in Neumarkt","aspect-ratio:4/5;object-fit:cover;object-position:center 30%")}</div></section>
{press_html()}
<section><div class="wrap"><div class="stats"><div><b>April 2024</b><span>Eröffnung der Courts</span></div><div><b>1.000+</b><span>Spielerinnen &amp; Spieler aus ganz Deutschland</span></div><div><b>3</b><span>Outdoor-Courts</span></div><div><b>Rebound Ace</b><span>Profi-Belag</span></div></div></div></section>
<section style="padding-top:0"><div class="wrap split"><div class="prose"><h2>Die Idee: Indianapolis, Mai 2023</h2>
<p>Im Mai 2023 sind wir – Moritz und Rene – für eine Marketing-Konferenz nach Indianapolis (USA) gereist. Was als Business-Trip begann, wurde zur Entdeckungsreise: Wir wurden eingeladen, Pickleball auszuprobieren – ein Sport, den dort scheinbar jeder kannte, von dem wir aber noch nie gehört hatten.</p>
<p>Schon nach dem ersten Spiel war klar: Pickleball ist einfach genial. Schnell, spaßig, leicht zu lernen – und perfekt, um Menschen zusammenzubringen. Zurück in Neumarkt haben wir uns gefragt: Warum gibt’s das bei uns eigentlich noch nicht?</p>
<h2>Vom Tennisplatz zu echten Courts</h2>
<p class="pull"><strong>Auf Omas Tennisplatz.</strong> Dem alten Tennisplatz von Moritz’ Oma und Opa.</p>
<p>Kurzerhand haben wir dort improvisierte Pickleball-Felder abgeklebt und Freunde eingeladen. Die Reaktion: Begeisterung pur. Für uns war das der Startschuss, Pickleball in Neumarkt groß zu machen.</p>
<p>Heute stehen auf genau diesem Platz unsere professionellen Pickleball-Courts mit hochwertigem Rebound-Ace-Belag. Seit April 2024 haben über 1.000 Spielerinnen und Spieler aus ganz Deutschland bei uns gespielt – darunter auch einige der besten Pickleball-Spieler Europas.</p></div>
{img("gruender",1050,1400,"Die Gründer Rene und Moritz von Piba Neumarkt in Neumarkt","aspect-ratio:4/5;object-fit:cover;object-position:center 25%")}</div></section>
<section class="dark"><div class="wrap"><div class="head"><p class="eyebrow">Damals und heute</p><h2>Von der Teerfläche zur Pickleball-Anlage.</h2><p>Zieh den Regler und sieh, was aus Omas altem Tennisplatz geworden ist.</p></div>
<div style="max-width:1000px;margin:0 auto">{ba_slider("damals-drohne-schraeg","drohne-courts","Der alte Tennisplatz mit abgeklebten Pickleball-Linien, Blick von oben","Die fertigen Pickleball-Courts von Piba Neumarkt, Blick von oben","Der Platz von schräg oben")}</div>
<div class="head" style="margin-top:56px"><p class="eyebrow">So haben wir angefangen</p><h3 style="font-size:1.6rem">Abgeklebte Linien, Freunde und ganz viel Begeisterung.</h3></div>
<div class="grid3 old">{img("damals-seite",1800,1199,"Freunde spielen Pickleball auf dem alten Tennisplatz in Neumarkt")}{img("damals-return",1800,1200,"Zwei Spieler beim Return auf dem noch abgeklebten Platz")}{img("damals-rueckhand",1800,1200,"Spieler mit Schläger beim Pickleball auf dem alten Tennisplatz")}</div></div></section>
<section><div class="wrap split"><div class="prose"><p class="eyebrow">Zu Gast</p><h2>Besuch aus der Stadt</h2><p>Auch Oberbürgermeister Markus Ochsenkühn und sein Team waren bei uns auf dem Court zu Gast.</p></div>
{img("gaeste-oberbuergermeister",787,1400,"Oberbürgermeister Markus Ochsenkühn und sein Team zu Gast bei Piba Neumarkt in Neumarkt","aspect-ratio:4/5;object-fit:cover;object-position:center 60%")}</div></section>
<section class="dark"><div class="wrap split"><div><p class="eyebrow">Unsere Vision</p><h2>Pickleball in Deutschland bekannter machen.</h2>
<p class="lead">Wir wollen eine Community schaffen, die diesen Sport gemeinsam lebt. Ob Anfänger oder Profi – bei uns kann jeder Pickleball in Neumarkt spielen, trainieren und erleben. Die Reise hat gerade erst begonnen, und wir freuen uns, wenn du Teil davon wirst.</p>
<div class="cta-row"><a class="btn lime" href="/platz-buchen">Jetzt Spiel buchen</a><a class="btn ghostw" href="/training">Training anfragen</a></div></div>
{img("luftbild-top",1791,1206,"Luftbild der drei Pickleball-Courts von Piba Neumarkt in Neumarkt")}</div></section>
<section><div class="wrap"><div class="head"><p class="eyebrow">Einblicke</p><h2>Turniere, Open Play, Abende</h2></div><div class="gallery">{img("sonnenuntergang",1350,1800,"Sonnenuntergang über den Courts von Piba Neumarkt")}{img("turnier-zuschauer",1350,1800,"Zuschauer bei einem Turnier auf der Anlage")}{img("gruppe-turnier",1800,1350,"Teilnehmer eines Pickleball-Turniers in Neumarkt")}</div></div></section>
<section style="padding-top:0"><div class="wrap" style="max-width:860px"><div class="head"><p class="eyebrow">Presse</p><h2>Berichte über Piba Neumarkt</h2></div>
<ul class="articles">{"".join(f'<li><a href="{e(u)}" target="_blank" rel="noopener"><small>{e(src)}</small><b>{e(t)}</b><span aria-hidden="true">↗</span></a></li>' for src,t,u in C['articles'])}</ul></div></section>"""
pages["ueber-uns"] = layout("ueber-uns","Über uns – So entstand Pickleball Neumarkt | Piba",
 "So entstand Pickleball Neumarkt: von der Idee in Indianapolis zu 3 Outdoor-Courts. Über 1.000 Spieler seit 2024. Bekannt aus Bayern 3, Sat.1 und BR24.", about,[org_schema()])

# ───────── REGIONSSEITEN (jeweils eigener Inhalt, nicht aus der Startseite verlinkt) ─────────
def region(slug, town, nearby, h1, intro, why, faq, title, desc, photo):
    fq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q,a in faq)
    body = f"""<section class="page-hero"><div class="wrap split"><div><p class="crumbs"><a href="/">Start</a> / {e(h1.split(' – ')[0])}</p><h1>{e(h1)}</h1><p class="lead">{e(intro)}</p>
<div class="cta-row"><a class="btn" href="/platz-buchen">Platz buchen</a><a class="btn ghost" href="/platz-buchen#open-play">Open Play</a></div></div>
{img(photo[0],photo[1],photo[2],photo[3],"aspect-ratio:4/3;object-fit:cover")}</div></section>
<section style="padding-top:0"><div class="wrap prose"><h2>Pickleball für {e(town)} und Umgebung</h2>{why}
<h2>Das erwartet dich bei Piba Neumarkt</h2><ul><li>3 Outdoor-Courts mit Rebound-Ace-Belag in {C['city']}</li><li>Open Play ab {C['price_open']} € pro Person, Schläger inklusive</li><li>Ganzer Court für bis zu 4 Spieler ab {C['price_court']} € pro Stunde</li><li>Einweisung für Anfänger, keine Vorkenntnisse nötig</li></ul>
<p>Adresse: {ADDR}</p></div></section>
<section class="dark"><div class="wrap" style="max-width:860px"><div class="head"><h2>Häufige Fragen</h2></div>{fq.replace("<details>","<details style='border-color:#2a2a2a'>").replace("<p>","<p style='color:#b5b5b5'>")}</div></section>"""
    sch = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]}
    pages[slug] = layout(slug,title,desc,body,[org_schema(),sch])

region("pickleball-nuernberg","Nürnberg","Nürnberg, Fürth, Altdorf",
 "Pickleball Nürnberg – spielen bei Piba Neumarkt in Neumarkt",
 "Du suchst Pickleball im Raum Nürnberg? Unsere Outdoor-Courts liegen in Neumarkt in der Oberpfalz – ideal für Spieler aus Nürnberg, Fürth, Altdorf und dem Nürnberger Land.",
 "<p>Piba Neumarkt liegt in Neumarkt in der Oberpfalz und ist für Pickleball-Fans aus dem Großraum Nürnberg erreichbar. Ob du allein zum Open Play kommst oder mit Freunden einen Court buchst: Wir freuen uns auf Gäste aus Nürnberg, Fürth, Altdorf und der ganzen Region.</p><p>Wichtig: Unsere Anlage steht in Neumarkt, nicht in Nürnberg. Plane deine Anfahrt deshalb vorab und buche deinen Termin online.</p>",
 [("Habt ihr Courts in Nürnberg?","Nein, unsere 3 Outdoor-Courts befinden sich in Neumarkt in der Oberpfalz, " + ADDR + "."),
  ("Wie buche ich als Spieler aus Nürnberg?","Über unseren Online-Kalender (CircleSquare) oder die CircleSquare-App. Dort siehst du freie Zeiten in Echtzeit."),
  ("Kann ich als Anfänger kommen?","Ja. Beim Open Play bekommst du eine Einweisung und kannst Schläger und Bälle leihen."),
  ("Kann ich ein Firmenevent für mein Nürnberger Team buchen?","Ja, wir vermieten die gesamte Anlage exklusiv. Schreib uns eine Anfrage auf der Seite Firmenevents.")],
 "Pickleball Nürnberg | Courts in Neumarkt – Piba Neumarkt",
 f"Pickleball im Raum Nürnberg: Outdoor-Courts von Piba Neumarkt in Neumarkt in der Oberpfalz. Open Play ab {C['price_open']} €, Platz ab {C['price_court']} €/Std, Anfänger willkommen.",
 ("drohne-courts",1800,1200,"Drohnenaufnahme der Pickleball-Courts von Piba Neumarkt bei Neumarkt"))

region("pickleball-regensburg","Regensburg","Regensburg, Amberg, Oberpfalz",
 "Pickleball Regensburg – spielen bei Piba Neumarkt in Neumarkt",
 "Pickleball in der Oberpfalz: Unsere 3 Outdoor-Courts in Neumarkt sind das Ziel für Spieler aus Regensburg, Amberg und der ganzen Region.",
 "<p>Du kommst aus Regensburg, Amberg oder einem anderen Ort der Oberpfalz und willst Pickleball ausprobieren oder regelmäßig spielen? Bei Piba Neumarkt in Neumarkt findest du Open-Play-Runden, Platzbuchungen und Events für Gruppen und Vereine.</p><p>Wichtig: Unsere Anlage steht in Neumarkt in der Oberpfalz, nicht in Regensburg. Buche deinen Termin am besten vorab online.</p>",
 [("Habt ihr Courts in Regensburg?","Nein, unsere Courts liegen in Neumarkt in der Oberpfalz, " + ADDR + "."),
  ("Wie viel kostet Pickleball bei euch?",f"Open Play gibt es ab {C['price_open']} € pro Person, ein ganzer Court ab {C['price_court']} € pro Stunde für bis zu 4 Spieler."),
  ("Brauche ich eigenes Equipment?","Nein, Schläger und Bälle kannst du bei uns leihen."),
  ("Kann mein Verein oder Team die Anlage mieten?","Ja, wir bieten exklusive Buchungen für Vereine, Firmen und Gruppen an. Details auf der Seite Firmenevents.")],
 "Pickleball Regensburg | Courts in Neumarkt – Piba Neumarkt",
 f"Pickleball für Regensburg, Amberg und die Oberpfalz: 3 Outdoor-Courts in Neumarkt. Open Play ab {C['price_open']} €, Platz ab {C['price_court']} €/Std, Schläger inklusive.",
 ("sonnenuntergang",1350,1800,"Pickleball bei Sonnenuntergang auf den Outdoor-Courts in Neumarkt"))

# ───────── TRAINING ─────────
def opt(name,val,title,sub=""):
    return f'<label class="opt"><input type="radio" name="{name}" value="{e(val)}" required><span><b>{e(title)}</b>{f"<small>{e(sub)}</small>" if sub else ""}</span></label>'
steps_html = [
 ("Was ist dein Spiellevel?","Damit wir das Training optimal anpassen können.","level",[("Anfänger","Ich bin neu im Pickleball"),("Fortgeschritten","Ich spiele regelmäßig"),("Turnierspieler","Ich spiele auf Wettkampfniveau")]),
 ("Wer soll trainieren?","Allein oder gemeinsam – wir planen passend.","wer",[("Einzeltraining","Nur ich"),("Zu zweit","Mit Partner oder Freund"),("Kleingruppe","3 bis 4 Personen"),("Kinder & Jugendliche","Spielerisches Training")]),
 ("Was ist dein Ziel?","Worauf soll der Schwerpunkt liegen?","ziel",[("Grundlagen lernen","Regeln, Aufschlag, Spielgefühl"),("Technik verbessern","Dinks, Drives, Volleys"),("Taktik & Turnier","Strategie im Doppel"),("Spaß & Fitness","Bewegung mit Pickleball")]),
 ("Wann passt es dir?","Wähle die Zeit, die am besten für dich funktioniert.","zeit",[("Werktags vormittags",""),("Werktags nachmittags",""),("Werktags abends",""),("Am Wochenende",""),("Flexibel","")]),
]
wiz = '<form id="wizard" class="wizard" novalidate><div class="wprog"><span id="wstep">Schritt 1 von 5</span><div class="bar2"><i id="wbar" style="width:20%"></i></div></div>'
for i,(h,sub,name,opts) in enumerate(steps_html):
    wiz += f'<fieldset class="wstep" data-step="{i}"{"" if i==0 else " hidden"}><legend>{e(h)}</legend><p class="wsub">{e(sub)}</p><div class="opts">' + "".join(opt(name,t,t,d) for t,d in opts) + '</div></fieldset>'
wiz += """<fieldset class="wstep" data-step="4" hidden><legend>Deine Kontaktdaten</legend><p class="wsub">Wir melden uns mit einem passenden Angebot bei dir.</p>
<div class="fields"><label>Name *<input name="name" autocomplete="name" required></label><label>E-Mail *<input type="email" name="email" autocomplete="email" required></label><label>Telefon (optional)<input type="tel" name="tel" autocomplete="tel"></label><label class="full">Nachricht (optional)<textarea name="msg" rows="3"></textarea></label></div></fieldset>
<p class="werr" id="werr" role="alert" hidden>Bitte wähle eine Option aus.</p>
<div class="wnav"><button type="button" class="btn ghost ghostw" id="wback" hidden>Zurück</button><button type="button" class="btn lime" id="wnext">Weiter</button><button type="submit" class="btn lime" id="wsend" hidden>Anfrage senden</button></div>
<div id="wdone" class="notice" hidden><b>Fast geschafft!</b>Dein E-Mail-Programm öffnet sich mit deiner Anfrage. Falls nicht, schick uns den Text bitte an <a id="wmail" href="#"></a>.<br><button type="button" class="btn sm ghost" id="wcopy" style="margin-top:12px">Anfrage kopieren</button></div></form>"""
formats = [("👤","Privattraining","Individuelles Coaching, abgestimmt auf deine Ziele – allein oder in kleinen Gruppen."),("👥","Gruppentraining","Trainingseinheiten in kleinen Gruppen für verschiedene Spielniveaus."),("🧒","Kindertraining","Spielerisches Training für Kinder und Jugendliche."),("🏢","Team & Firma","Training als Teil von Firmenevent, Verein oder Mannschaftsausflug.")]
train = f"""<section class="page-hero"><div class="wrap split"><div><p class="crumbs"><a href="/">Start</a> / Training</p><h1>Pickleball Training in Neumarkt</h1>
<p class="lead">Besser spielen mit persönlichem Coaching: Privattraining, Gruppentraining und Kindertraining auf unseren Outdoor-Courts. Schick uns in 5 Schritten deine Anfrage.</p>
<a class="btn" href="#anfrage">Training anfragen</a></div>{img("schmetterball",1012,1800,"Pickleball-Spieler beim Schmetterball auf den Courts von Piba Neumarkt","aspect-ratio:4/3;object-fit:cover;object-position:center 35%")}</div></section>
<section style="padding-top:0"><div class="wrap"><div class="head"><p class="eyebrow">Formate</p><h2>Training, das zu dir passt</h2></div><div class="grid2 four">{"".join(f'<div class="feat reveal"><div class="ic">{i}</div><h3>{t}</h3><p>{d}</p></div>' for i,t,d in formats)}</div></div></section>
<section style="padding-top:0"><div class="wrap split" style="align-items:center"><img class="photo" src="/assets/images/kinder-gruppe.jpg" width="1050" height="1400" loading="lazy" alt="Kindertraining mit Schlägern und Bällen auf den Courts von Piba Neumarkt in Neumarkt" style="aspect-ratio:4/3;object-fit:cover;object-position:center 70%"><div class="prose"><h2>Kinder- und Jugendtraining</h2><p>Spielerisch Pickleball lernen: Für Kinder und Jugendliche stimmen wir Training und Spielformat auf Alter und Level ab. Schick uns deine Anfrage unten.</p></div></div></section>
<section class="dark" id="anfrage"><div class="wrap" style="max-width:820px"><div class="head"><p class="eyebrow">Anfrage</p><h2>Training anfragen</h2><p>Beantworte kurz 5 Fragen – wir melden uns mit einem passenden Angebot.</p></div>{wiz}</div></section>
<section><div class="wrap" style="max-width:860px"><div class="head"><h2>Fragen zum Training</h2></div>
<details><summary>Brauche ich Vorkenntnisse?</summary><p>Nein. Wir passen jedes Training an dein Spiellevel an – vom ersten Schlag bis zum Turnier.</p></details>
<details><summary>Brauche ich eigenes Equipment?</summary><p>Nein, Schläger und Bälle kannst du bei uns leihen.</p></details>
<details><summary>Wie schnell bekomme ich eine Antwort?</summary><p>Wir melden uns nach deiner Anfrage mit einem passenden Angebot bei dir.</p></details></div></section>"""
pages["training"] = layout("training","Pickleball Training Neumarkt | Privat & Kinder – Piba",
 "Pickleball Training in Neumarkt: Privattraining, Gruppentraining und Kindertraining auf Outdoor-Courts. Jetzt in 5 Schritten unverbindlich anfragen.", train,[org_schema()])

# ───────── RATGEBER: PREISE & AUSRÜSTUNG ─────────
def info_page(slug,title,desc,h1,lead,inner,faq):
    fq="".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q,a in faq)
    sch={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]}
    body=f'''<section class="page-hero"><div class="wrap"><p class="crumbs"><a href="/">Start</a> / {e(h1)}</p><h1>{e(h1)}</h1><p class="lead">{lead}</p></div></section>
<section style="padding-top:0"><div class="wrap prose">{inner}</div></section>
<section class="dark"><div class="wrap" style="max-width:860px"><div class="head"><h2>Häufige Fragen</h2></div>{fq.replace("<details>","<details style='border-color:#2a2a2a'>").replace("<p>","<p style='color:#b5b5b5'>")}</div></section>'''
    pages[slug]=layout(slug,title,desc,body,[org_schema(),sch])

info_page("preise","Pickleball Preise Neumarkt | Open Play & Court – Piba",
 f"Was kostet Pickleball in Neumarkt? Open Play ab {C['price_open']} € pro Person, Court ab {C['price_court']} € pro Stunde, Gutscheine ab 25 €. Alle Preise von Piba Neumarkt im Überblick.",
 "Pickleball Preise in Neumarkt",
 "Open Play, Court-Buchung, Gutschein und Teamevent: Das kostet Pickleball bei Piba Neumarkt.",
 f'''<h2>Preise im Überblick</h2>
<ul class="hours" style="max-width:640px"><li><span>Open Play</span><b>ab {C['price_open']} € pro Person</b></li><li><span>Ganzer Court (bis 4 Spieler)</span><b>ab {C['price_court']} € pro Stunde</b></li><li><span>Gutschein</span><b>25 € oder 50 €</b></li><li><span>Teamevent, Firmenfeier</span><b>auf Anfrage</b></li></ul>
<p>Der genaue Preis hängt vom Termin ab und steht im Buchungskalender, sobald die Buchung geöffnet ist. Schläger und Bälle leihst du bei uns, beim Open Play ist das im Preis enthalten.</p>
<h2>Open Play oder ganzer Court?</h2>
<p>Beim <b>Open Play</b> kommst du allein oder mit Freunden und spielst mit anderen Teilnehmern. Das ist ideal zum Einsteigen. Beim <b>ganzen Court</b> hast du den Platz exklusiv für deine Gruppe, zum Beispiel für ein Doppel mit vier Spielern.</p>
<h2>Mit Hansefit, Wellpass &amp; Co.</h2><p>Mit einer Mitgliedschaft kannst du beim Open Play kostenlos mitspielen. Alle Infos auf der Seite <a href="/mitgliedschaften">Mit Mitgliedschaft spielen</a>.</p>
<h2>Gutscheine verschenken</h2><p>Unsere <a href="{C['gutschein_url']}">Gutscheine</a> gibt es mit 25 € und 50 €. Sie sind für Court, Open Play und Events einlösbar und kommen sofort per E-Mail.</p>
<h2>Firmen, Vereine und Feiern</h2><p>Für <a href="/firmenevents">Firmenevents</a>, <a href="/geburtstage">Geburtstage</a> und Vereinsausflüge erstellen wir ein individuelles Angebot.</p>
<p style="margin-top:28px"><a class="btn" href="/platz-buchen">Platz buchen</a></p>''',
 [("Was kostet Pickleball in Neumarkt?",f"Open Play gibt es ab {C['price_open']} € pro Person, ein ganzer Court ab {C['price_court']} € pro Stunde für bis zu 4 Spieler."),
  ("Ist der Schläger-Verleih im Preis enthalten?","Beim Open Play ja. Bei der Court-Buchung kannst du Schläger und Bälle leihen."),
  ("Gibt es Gutscheine?","Ja, mit 25 € oder 50 €. Sie sind für Court, Open Play und Events einlösbar und haben kein Verfallsdatum."),
  ("Was kostet ein Firmenevent?","Das hängt von Gruppengröße, Dauer und Wünschen ab. Schick uns eine Anfrage, dann erhältst du ein Angebot.")])

info_page("pickleball-ausruestung","Pickleball Ausrüstung: Schläger, Bälle, Schuhe | Piba",
 "Welche Ausrüstung brauchst du für Pickleball? Schläger, Bälle und Schuhe im Überblick. Bei Piba Neumarkt kannst du Schläger und Bälle leihen.",
 "Pickleball Ausrüstung",
 "Das brauchst du wirklich für den Einstieg: Schläger, Ball und passende Schuhe.",
 '''<h2>Schläger (Paddle)</h2><p>Gespielt wird mit einem festen Schläger, dem Paddle. Er ist kleiner als ein Tennisschläger und hat keine Bespannung. Für die ersten Spiele reicht ein Leihschläger.</p>
<h2>Ball</h2><p>Pickleball wird mit einem Lochball gespielt. Für draußen gibt es Bälle mit kleineren Löchern, die auch bei Wind stabiler fliegen als Indoor-Bälle.</p>
<h2>Schuhe und Kleidung</h2><p>Bequeme Sportkleidung und Sportschuhe mit heller Sohle genügen. Auf dem Hartplatz sind Schuhe mit gutem Halt sinnvoll. Bei Sonne helfen Kappe und Sonnencreme, bei Regen etwas Wetterfestes.</p>
<h2>Bei Piba Neumarkt leihen</h2><p>Du musst nichts kaufen: Schläger und Bälle kannst du bei uns leihen. Mehr zu den Regeln findest du auf <a href="/pickleball-lernen">Pickleball lernen</a>, die Preise auf der Seite <a href="/preise">Preise</a>.</p>
<p style="margin-top:28px"><a class="btn" href="/platz-buchen#open-play">Open Play buchen</a></p>''',
 [("Brauche ich einen eigenen Schläger?","Nein. Schläger und Bälle kannst du bei uns leihen."),
  ("Welche Schuhe sind geeignet?","Sportschuhe mit heller Sohle und gutem Halt."),
  ("Spielt man Pickleball mit Tennisbällen?","Nein. Gespielt wird mit einem Lochball. Draußen eignen sich Bälle mit kleineren Löchern.")])

info_page("mitgliedschaften","Pickleball mit Hansefit, ePassi, Wellpass & Urban Sports – Neumarkt",
 "Pickleball in Neumarkt mit Hansefit, ePassi, Wellpass oder Urban Sports Club: Beim Open Play spielst du mit gültiger Mitgliedschaft kostenlos. So funktioniert die Buchung.",
 "Pickleball mit Mitgliedschaft",
 "Du hast Hansefit, ePassi, Wellpass oder den Urban Sports Club? Dann spielst du bei Piba Neumarkt beim Open Play kostenlos.",
 f'''<h2>Das gilt für Mitglieder</h2>
<ul><li><b>Hansefit (jetzt ePassi)</b></li><li><b>Wellpass</b></li><li><b>Urban Sports Club</b></li></ul>
<p>Mit einer dieser Mitgliedschaften nimmst du beim <b>Open Play</b> kostenlos teil. Du kommst allein oder mit Freunden und spielst mit anderen Teilnehmern. Schläger und Bälle leihst du bei uns.</p>
<h2>So buchst du</h2>
<ol><li>Im <a href="/platz-buchen#open-play">Buchungskalender</a> ein Open Play auswählen.</li><li>Beim Buchen im Checkout angeben, dass du mit Mitgliedschaft spielst.</li><li>Zum Termin kommen, Schläger leihen und loslegen. Eine kurze Einweisung bekommst du vor Ort.</li></ol>
<h2>Eigenen Court buchen</h2>
<p>Du möchtest zu zweit oder mit mehreren einen ganzen Court? Auch dafür kannst du deine Mitgliedschaft nutzen. Wie viele Check-ins ihr dafür braucht und was gegebenenfalls zu zahlen bleibt, steht im Buchungskalender. Bei Fragen schreib uns an <a href="mailto:{C['email']}">{C['email']}</a>. Pro Check-in zählt eine Person, die wirklich spielt.</p>
<p style="margin-top:28px"><a class="btn" href="/platz-buchen#open-play">Open Play buchen</a></p>''',
 [("Ist Open Play mit Mitgliedschaft wirklich kostenlos?","Ja. Mit einer gültigen Mitgliedschaft nimmst du beim Open Play kostenlos teil."),
  ("Welche Mitgliedschaften werden akzeptiert?","Hansefit (jetzt ePassi), Wellpass und Urban Sports Club."),
  ("Brauche ich eigenes Equipment?","Nein, Schläger und Bälle kannst du bei uns leihen."),
  ("Kann ich auch einen ganzen Court mit Mitgliedschaft buchen?","Ja. Wie viele Check-ins dafür nötig sind, steht im Buchungskalender. Frag uns bei Unklarheiten."),
  ("Brauche ich Vorkenntnisse?","Nein. Beim Open Play sind Anfänger willkommen, wir erklären die Regeln vor dem Spiel.")])

region("pickleball-amberg","Amberg","Amberg, Sulzbach-Rosenberg, Oberpfalz",
 "Pickleball Amberg – spielen bei Piba Neumarkt",
 "Du suchst Pickleball in der Nähe von Amberg? Unsere 3 Outdoor-Courts liegen in Neumarkt in der Oberpfalz.",
 "<p>Piba Neumarkt liegt in Neumarkt in der Oberpfalz. Für Pickleball-Fans aus Amberg und Umgebung gibt es bei uns Open Play, Platzbuchungen, Training und Events für Gruppen und Vereine.</p><p>Wichtig: Unsere Anlage steht in Neumarkt, nicht in Amberg. Buche deinen Termin am besten vorab online.</p>",
 [("Habt ihr Courts in Amberg?","Nein, unsere Courts liegen in Neumarkt in der Oberpfalz, " + ADDR + "."),
  ("Kann ich als Anfänger kommen?","Ja. Beim Open Play bekommst du eine Einweisung und kannst Schläger und Bälle leihen."),
  ("Wie buche ich?","Über unseren Online-Kalender (CircleSquare) oder die CircleSquare-App."),
  ("Kann mein Verein oder Team die Anlage mieten?","Ja, wir bieten exklusive Buchungen für Vereine, Firmen und Gruppen an. Details auf der Seite Firmenevents.")],
 "Pickleball Amberg | Courts in Neumarkt – Piba Neumarkt",
 f"Pickleball für Amberg und die Oberpfalz: 3 Outdoor-Courts in Neumarkt. Open Play ab {C['price_open']} €, Platz ab {C['price_court']} €/Std, Schläger inklusive.",
 ("gruppe-turnier",1800,1350,"Gruppenfoto vieler Spielerinnen und Spieler auf den Pickleball-Courts in Neumarkt"))

# ───────── RECHTLICHES (Platzhalter!) ─────────
IMPRESSUM = """<h1>Impressum</h1>
<p>Moritz Mümmler und Rene Zeltner, PIBA Neumarkt GbR<br>Dreiangelweg 2a<br>92318 Neumarkt<br>Deutschland</p>
<p>Telefon: <a href="tel:+4915168126520">+49 151 68126520</a><br>E-Mail: <a href="mailto:play@pibaneumarkt.de">play@pibaneumarkt.de</a></p>
<h2>Vertretungsberechtigte Gesellschafter</h2>
<p>Moritz Mümmler, Rene Zeltner</p>
<h2>Umsatzsteuer-Identifikationsnummer gemäß § 27a UStG</h2>
<p>DE367985052</p>
<h2>Haftung für Inhalte</h2>
<p>Als Diensteanbieter sind wir gemäß § 7 Abs. 1 DDG für eigene Inhalte auf diesen Seiten nach den allgemeinen Gesetzen verantwortlich. Nach §§ 8 bis 10 DDG sind wir als Diensteanbieter jedoch nicht verpflichtet, übermittelte oder gespeicherte fremde Informationen zu überwachen oder nach Umständen zu forschen, die auf eine rechtswidrige Tätigkeit hinweisen. Verpflichtungen zur Entfernung oder Sperrung der Nutzung von Informationen nach den allgemeinen Gesetzen bleiben hiervon unberührt. Eine diesbezügliche Haftung ist jedoch erst ab dem Zeitpunkt der Kenntnis einer konkreten Rechtsverletzung möglich. Bei Bekanntwerden entsprechender Rechtsverletzungen werden wir diese Inhalte umgehend entfernen.</p>
<h2>Haftung für Links</h2>
<p>Unser Angebot enthält Links zu externen Websites Dritter, auf deren Inhalte wir keinen Einfluss haben. Deshalb können wir für diese fremden Inhalte auch keine Gewähr übernehmen. Für die Inhalte der verlinkten Seiten ist stets der jeweilige Anbieter oder Betreiber der Seiten verantwortlich. Die verlinkten Seiten wurden zum Zeitpunkt der Verlinkung auf mögliche Rechtsverstöße überprüft. Rechtswidrige Inhalte waren zum Zeitpunkt der Verlinkung nicht erkennbar. Eine permanente inhaltliche Kontrolle der verlinkten Seiten ist jedoch ohne konkrete Anhaltspunkte einer Rechtsverletzung nicht zumutbar. Bei Bekanntwerden von Rechtsverletzungen werden wir derartige Links umgehend entfernen.</p>
<h2>Verbraucherstreitbeilegung</h2>
<p>Wir sind nicht verpflichtet und nicht bereit, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>
<h2>Urheberrecht</h2>
<p>Die durch die Seitenbetreiber erstellten Inhalte und Werke auf diesen Seiten unterliegen dem deutschen Urheberrecht. Die Vervielfältigung, Bearbeitung, Verbreitung und jede Art der Verwertung außerhalb der Grenzen des Urheberrechts bedürfen der schriftlichen Zustimmung des jeweiligen Autors bzw. Erstellers. Downloads und Kopien dieser Seite sind nur für den privaten, nicht kommerziellen Gebrauch gestattet.</p>"""
b = f'<section class="page-hero"><div class="wrap prose">{IMPRESSUM}</div></section>'
pages["impressum"] = layout("impressum", "Impressum | Piba Neumarkt", "Impressum von Piba Neumarkt GbR, Dreiangelweg 2a, 92318 Neumarkt.", b, noindex=True)
DATENSCHUTZ = """<h1>Datenschutzerklärung</h1>
<p>Der Schutz deiner Daten ist uns wichtig. Hier erfährst du, welche personenbezogenen Daten beim Besuch dieser Website und bei der Nutzung unserer Angebote verarbeitet werden.</p>
<h2>1. Verantwortlicher</h2>
<p>Moritz Mümmler und Rene Zeltner, PIBA Neumarkt GbR<br>Dreiangelweg 2a, 92318 Neumarkt, Deutschland<br>Telefon: <a href="tel:+4915168126520">+49 151 68126520</a><br>E-Mail: <a href="mailto:play@pibaneumarkt.de">play@pibaneumarkt.de</a></p>
<h2>2. Hosting und Server-Logfiles</h2>
<p>Diese Website wird bei Cloudflare, Inc. (101 Townsend St, San Francisco, CA 94107, USA) gehostet. Beim Aufruf der Seite verarbeitet der Hosting-Anbieter technisch notwendige Daten, insbesondere deine IP-Adresse, Datum und Uhrzeit, aufgerufene Seite, Browsertyp und Betriebssystem. Das ist nötig, um die Seite auszuliefern und vor Missbrauch zu schützen.</p>
<p>Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an einem sicheren und stabilen Betrieb). Eine Übermittlung in die USA kann dabei nicht ausgeschlossen werden. Sie stützt sich auf Standardvertragsklauseln bzw. den Angemessenheitsbeschluss zum EU-US Data Privacy Framework, soweit der Anbieter zertifiziert ist. Mit Cloudflare besteht ein Vertrag zur Auftragsverarbeitung (Data Processing Addendum).</p>
<h2>3. Kontaktaufnahme</h2>
<p>Wenn du uns per E-Mail oder Telefon kontaktierst oder eine Anfrage zu Training, Events, Geburtstagen oder Firmenveranstaltungen stellst oder dein Interesse an unserer Liga meldest, verarbeiten wir die Angaben, die du uns mitteilst (zum Beispiel Name, Kontaktdaten, Inhalt der Anfrage), um sie zu beantworten. @@DS_A@@</p>
@@DS_B@@
<p>Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO, wenn die Anfrage mit einem Vertrag zusammenhängt, sonst Art. 6 Abs. 1 lit. f DSGVO. Wir löschen die Daten, sobald sie für den Zweck nicht mehr erforderlich sind und keine gesetzlichen Aufbewahrungspflichten entgegenstehen.</p>
<h2>4. Platzbuchung, Open Play und Gutscheine (CircleSquare)</h2>
<p>Buchungen und Gutscheinkäufe laufen über das Buchungssystem von CircleSquare. Betreiber von CircleSquare ist die KreisViereck UG (haftungsbeschränkt), c/o PBC Center, Großbeerenstraße 2-10, 12107 Berlin. Auf der Seite „Platz buchen“ wird dafür ein Skript von circlesquare.app geladen. Dabei wird deine IP-Adresse an CircleSquare übertragen. Bei einer Buchung oder einem Gutscheinkauf werden die dafür nötigen Daten dort verarbeitet, zum Beispiel Name, E-Mail-Adresse, gebuchter Termin und Zahlungsinformationen. Zahlungen werden laut der Datenschutzerklärung von CircleSquare über externe Zahlungsdienste wie Stripe, PayPal sowie Apple Pay und Google Pay abgewickelt. Diese sind jeweils eigene Verantwortliche für die Zahlungsdaten.</p>
<p>Rechtsgrundlage ist Art. 6 Abs. 1 lit. b DSGVO (Vertragserfüllung). Für das Laden des Buchungskalenders beim Seitenaufruf ist es Art. 6 Abs. 1 lit. f DSGVO. Mehr dazu findest du in der Datenschutzerklärung von CircleSquare. Buchungsdaten bewahren wir so lange auf, wie es steuer- und handelsrechtlich vorgeschrieben ist (in der Regel bis zu 10 Jahre für Buchungsbelege).</p>
<h2>5. Mitgliedschaften (Hansefit/ePassi, Wellpass, Urban Sports Club)</h2>
<p>Du kannst bei uns mit einer Mitgliedschaft bei Hansefit (ePassi), Wellpass oder Urban Sports Club spielen. Den Check-in machst du selbst über die App bzw. das Verfahren des jeweiligen Anbieters. Dabei verarbeitet der Anbieter deine Daten in eigener Verantwortung nach seiner Datenschutzerklärung. Wir geben von uns aus keine personenbezogenen Daten an diese Anbieter weiter.</p>
<h2>6. Eingebettetes Video (YouTube)</h2>
<p>Auf einigen Seiten zeigen wir ein Erklärvideo zu den Pickleball-Regeln von YouTube. Es wird erst geladen, wenn du auf das Vorschaubild klickst. Wir verwenden dafür die erweiterte Datenschutz-Variante (youtube-nocookie.com). Beim Klick wird eine Verbindung zu YouTube (Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irland) hergestellt und deine IP-Adresse übermittelt. YouTube kann dabei auf deinem Gerät Informationen speichern oder abrufen.</p>
<p>Rechtsgrundlage ist deine Einwilligung durch den Klick (Art. 6 Abs. 1 lit. a DSGVO, § 25 Abs. 1 TDDDG). Du kannst sie jederzeit widerrufen, indem du die Seite verlässt oder das Video nicht startest. Mehr erfährst du in der Datenschutzerklärung von Google.</p>
<h2>7. Externe Links</h2>
<p>Unsere Seite enthält Links zu anderen Angeboten, zum Beispiel Google Maps (Anfahrt), den App Stores von Apple und Google, pickleball-tournament.de (Turnieranmeldung), Presseberichten sowie unserem Instagram-Profil (Meta Platforms Ireland Limited) und unserer WhatsApp-Community (WhatsApp Ireland Limited). Wer der Community und ihren Gruppen beitritt, ist für andere Mitglieder mit seiner Telefonnummer bzw. seinem Profilnamen sichtbar. Der Beitritt ist freiwillig. Beim Anklicken verlässt du unsere Seite. Erst dann werden Daten an den jeweiligen Anbieter übertragen. Für deren Datenverarbeitung gelten die dortigen Datenschutzerklärungen.</p>
<h2>8. Cookies und Reichweitenmessung</h2>
<p>Wir setzen auf dieser Website selbst keine Cookies und keine Werbung ein. Einen Cookie-Banner brauchen wir deshalb nicht. Wir laden keine Schriftarten von externen Servern. Der eingebettete Buchungskalender von CircleSquare wird in einem eigenen Rahmen von circlesquare.app geladen. Nach unserer Kenntnis setzt der eingebettete Kalender keine Cookies. Die Datenschutzerklärung von CircleSquare nennt Analysewerkzeuge, die dort nur mit Einwilligung eingesetzt werden.</p>
<p><b>Reichweitenmessung (Cloudflare Web Analytics).</b> Um zu sehen, wie viele Menschen unsere Seiten aufrufen und welche Seiten gefragt sind, nutzen wir Cloudflare Web Analytics von Cloudflare, Inc. (101 Townsend St, San Francisco, CA 94107, USA). Dafür lädt dein Browser beim Aufruf ein kleines Skript von Cloudflare. Nach Angaben von Cloudflare setzt dieser Dienst keine Cookies, nutzt keinen lokalen Speicher deines Browsers und erstellt keine Profile einzelner Besucher. Erfasst werden zusammengefasste Daten wie aufgerufene Seite, Herkunftsseite (Referrer), Browser, Betriebssystem, Gerätetyp, Land und Ladezeiten. Wir sehen daraus nur Zahlen für die gesamte Seite, nicht einzelne Personen.</p>
<p>Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse an der Auswertung der Reichweite und an der Verbesserung unseres Angebots). Du kannst dieser Verarbeitung jederzeit widersprechen, siehe Abschnitt 10. Eine Übermittlung in die USA stützt sich auf die in Abschnitt 2 genannten Grundlagen.</p>
<h2>9. Verschlüsselung</h2>
<p>Diese Seite nutzt aus Sicherheitsgründen eine verschlüsselte Übertragung (HTTPS). Du erkennst das am Schloss-Symbol in der Adresszeile deines Browsers.</p>
<h2>10. Deine Rechte</h2>
<p>Du hast gegenüber uns das Recht auf Auskunft (Art. 15 DSGVO), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) und Widerspruch gegen Verarbeitungen auf Grundlage berechtigter Interessen (Art. 21). Eine erteilte Einwilligung kannst du jederzeit mit Wirkung für die Zukunft widerrufen. Schreib uns dafür einfach an die oben genannte E-Mail-Adresse.</p>
<p>Du hast außerdem das Recht, dich bei einer Datenschutz-Aufsichtsbehörde zu beschweren. Für uns zuständig ist das Bayerische Landesamt für Datenschutzaufsicht, Promenade 18, 91522 Ansbach.</p>
<h2>11. Pflicht zur Bereitstellung von Daten</h2>
<p>Für den Besuch dieser Website musst du keine Daten angeben. Für eine Buchung oder einen Gutscheinkauf sind die im Buchungssystem abgefragten Angaben nötig, sonst können wir den Vertrag nicht abwickeln.</p>
<h2>12. Änderungen</h2>
<p>Wir passen diese Erklärung an, wenn sich unsere Website oder die Rechtslage ändert. Stand: Dezember 2026.</p>"""
b = f'<section class="page-hero"><div class="wrap prose">{DATENSCHUTZ}</div></section>'
_dsb = b
for _k,_new,_old in (("@@DS_A@@",'Die Anfrage-Schaltflächen auf den Seiten zu Events, Training und Gutscheinen öffnen lediglich dein E-Mail-Programm mit einer vorbereiteten Nachricht, die du selbst abschickst. Nur das Interesse-Formular der Liga sendet Daten (siehe unten).','Auf dieser Website gibt es kein Formular, das Daten an unseren Server sendet: Die Anfrage-Schaltflächen öffnen lediglich dein E-Mail-Programm mit einer vorbereiteten Nachricht, die du selbst abschickst.'),("@@DS_B@@",'<p>Meldest du dein Interesse an der Liga, speichern wir deine Angaben (gewählte Liga, Name, E-Mail, optional Telefon, DUPR-Wertung, Doppelpartner:in und Nachricht sowie den Zeitpunkt) in einer Tabelle in unserem Google-Konto (Google Sheets, Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irland, bzw. Google LLC, USA). Eine Bestätigung wird per E-Mail über dieses Konto an dich geschickt. Wir nutzen deine Angaben nur, um dich über Start, Termine und Anmeldung der Liga zu informieren. Rechtsgrundlage ist deine Einwilligung (Art. 6 Abs. 1 lit. a DSGVO), die du jederzeit mit Wirkung für die Zukunft widerrufen kannst. Wir löschen die Angaben spätestens zwei Monate nach Ende der Liga-Saison 2027. Du kannst jederzeit verlangen, dass wir sie früher löschen. Mit Google besteht ein Vertrag zur Auftragsverarbeitung.</p>','<p>Meldest du dein Interesse an der Liga, nutzen wir deine Angaben nur, um dich über Start, Termine und Anmeldung zu informieren. Du kannst jederzeit verlangen, dass wir sie löschen.</p>')):
    b = b.replace(_k, _new if LIGA_ENDPOINT else _old)
pages["datenschutz"] = layout("datenschutz", "Datenschutzerklärung | Piba Neumarkt", "Datenschutzerklärung von Piba Neumarkt.", b, noindex=True)

def webp_imgs(h):
    def sub(m):
        pre,name,post=m.group(1),m.group(2),m.group(3)
        f=OUT/"assets/images"/f"{name}.webp"
        if not f.exists(): return m.group(0)
        from PIL import Image
        W=Image.open(f).width
        sizes="100vw" if 'class="bg"' in pre+post else "(max-width:980px) 100vw, 50vw"
        ss=f' srcset="/assets/images/{name}-800.webp 800w, /assets/images/{name}.webp {W}w" sizes="{sizes}"' if (OUT/"assets/images"/f"{name}-800.webp").exists() else ""
        return f'<img{pre}src="/assets/images/{name}.webp"{ss}{post}>'
    return re.sub(r'<img([^>]*?)src="/assets/images/([a-z0-9-]+)\.jpg"([^>]*)>',sub,h)

for k, v in pages.items():
    v = webp_imgs(v)
    p = OUT / ("index.html" if k == "index" else f"{k}/index.html")
    v = re.sub(r"(\d) €", "\\1\u00a0€", v)  # Zahl und € nie trennen
    p.parent.mkdir(exist_ok=True); p.write_text(v, encoding="utf-8")

urls = [k for k in pages if k not in ("impressum","datenschutz")]
(OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
  "".join(f'<url><loc>{C["domain"]}{"/" if k=="index" else "/"+k+"/"}</loc><changefreq>weekly</changefreq></url>\n' for k in urls) + '</urlset>')
(OUT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {C['domain']}/sitemap.xml\n")
(OUT/"404.html").write_text(layout("404","Seite nicht gefunden | Piba Neumarkt","Diese Seite gibt es nicht.",'<section class="page-hero"><div class="wrap"><h1>Seite nicht gefunden</h1><p class="lead">Diese Adresse gibt es nicht (mehr). Hier geht es weiter:</p><div class="cta-row"><a class="btn" href="/">Zur Startseite</a><a class="btn ghost" href="/platz-buchen">Platz buchen</a></div></div></section>',noindex=True),encoding="utf-8")
# Interne Links auf Verzeichnis-Seiten mit Schrägstrich (Cloudflare Pages liefert /seite/ aus, sonst 308-Umleitung)
import re as _re
def _slash(m):
    return f'href="/{m[1]}/{m[2] or ""}"' if (OUT/m[1]/"index.html").exists() else m[0]
for _f in list(OUT.glob("**/index.html")) + [OUT/"404.html"]:
    if "assets" in _f.parts: continue
    _t = _f.read_text(encoding="utf-8")
    _f.write_text(_re.sub(r'href="/([a-z0-9-]+)(#[^"]*)?"', _slash, _t), encoding="utf-8")
# _redirects: Ziele direkt mit Schrägstrich (keine Umleitungskette)
_rp = OUT/"_redirects"
if _rp.exists():
    _rp.write_text(_re.sub(r'^(\S+) (/[^\s.]*[^/\s]) (30\d)$', r'\1 \2/ \3', _rp.read_text(encoding="utf-8"), flags=_re.M), encoding="utf-8")
print("gebaut:", ", ".join(pages))
