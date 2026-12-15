# Veröffentlichen auf Cloudflare Pages (Testphase: neu.pibaneumarkt.de)

Die fertige Seite liegt im Ordner `neue-website/public` (wird mit `python3 build.py` erzeugt und im Repo mitgespeichert).
Die echte Seite (Wix) ist davon nicht betroffen: Wix übernimmt nur den Hauptzweig, Cloudflare liest den Entwurfszweig.

## 1. Cloudflare-Projekt anlegen
1. dash.cloudflare.com → Konto anlegen (mit Firmen-E-Mail, nicht privat).
2. Workers & Pages → Create → Pages → Connect to Git → GitHub → Repository `pibaneumarkt-create/piba-sports`.
3. Einstellungen:
   - Production branch: `claude/affectionate-allen-r67ji7`
   - Build command: leer lassen
   - Build output directory: `neue-website/public`
4. Deploy. Danach ist die Seite unter `https://<projektname>.pages.dev` erreichbar (noch ohne eigene Domain, nicht für Google sichtbar).

## 2. Test-Adresse neu.pibaneumarkt.de
1. Pages-Projekt → Custom domains → `neu.pibaneumarkt.de` hinzufügen.
2. Beim Domain-Anbieter einen Eintrag anlegen: Typ CNAME, Name `neu`, Ziel `<projektname>.pages.dev`.
   Das betrifft nur die Test-Adresse. Hauptseite und E-Mail bleiben unverändert.
3. Test-Checkliste: CircleSquare-Kalender lädt, Gutschein-Kauf (bis zum Checkout), YouTube-Video, alle Seiten am Handy, Weiterleitungen aus `_redirects` (z. B. /platzbuchung → /platz-buchen).

## Ist-Zustand der DNS-Einträge (Stand 15.12.2026, Anbieter: checkdomain)
- Nameserver: ns.checkdomain.de / ns2.checkdomain.de, TTL 300
- A (Haupt-IPv4-Adresse): 185.230.63.107 (Wix)
- www, CNAME: pointing.wixdns.net (Wix)
- pibaneumarkt.de, MX: SMTP.GOOGLE.COM, Priorität 1 (Google-E-Mail, MUSS bleiben)
- pibaneumarkt.de, TXT: google-site-verification=... (Google, MUSS bleiben; genauen Wert im checkdomain-Screenshot ablesen)
- Es gibt keine SPF-/DKIM-/DMARC-Einträge. Das hat mit dem Umzug nichts zu tun, schwächt aber die E-Mail-Zustellung. Später separat nachziehen.

Rückweg bei Problemen: A wieder auf 185.230.63.107, www wieder als CNAME auf pointing.wixdns.net (bzw. Nameserver wieder auf checkdomain).

## 3. Livegang (erst nach der Testphase und dem OK)
Cloudflare Pages kann die Hauptadresse (ohne www) nur ausliefern, wenn Cloudflare die DNS-Verwaltung übernimmt. Mit fremden Nameservern geht nur ein Unterbereich wie www per CNAME. Empfohlen:
1. Screenshot aller Einträge bei checkdomain sichern (siehe Ist-Zustand oben).
2. In Cloudflare die Domain pibaneumarkt.de hinzufügen (Free-Tarif). Cloudflare liest die vorhandenen Einträge ein. Prüfen, dass MX (SMTP.GOOGLE.COM, Priorität 1) und TXT (google-site-verification) exakt übernommen sind. Proxy für MX/TXT natürlich aus.
3. Die alten Wix-Einträge (A 185.230.63.107, www CNAME pointing.wixdns.net) in Cloudflare NICHT übernehmen. Stattdessen im Pages-Projekt pibaneumarkt.de und www als Custom domains hinzufügen. Redirect pibaneumarkt.de nach www.pibaneumarkt.de einrichten (die Seite nutzt www als Hauptadresse).
4. In `neue-website/_headers` die Zeile `X-Robots-Tag: noindex, nofollow` entfernen, neu bauen, pushen.
5. Zum Umschalten bei checkdomain die Nameserver auf die beiden von Cloudflare genannten ändern. Wirkung: Minuten bis Stunden. E-Mail danach sofort testen (senden und empfangen).
6. Sitemap `https://www.pibaneumarkt.de/sitemap.xml` in der Search Console einreichen.
7. Rückweg: Nameserver bei checkdomain wieder auf ns.checkdomain.de / ns2.checkdomain.de stellen. Dann gelten wieder die alten Wix-Einträge.

## Stand Testphase (15.12.2026)
- Cloudflare-Pages-Projekt `piba-neumarkt` ist mit dem Repository verbunden (Production branch `claude/affectionate-allen-r67ji7`, kein Build-Befehl, Ausgabeordner `neue-website/public`). Jeder Push auf diesen Zweig veröffentlicht die Test-Seite automatisch.
- Test-Adresse: https://piba-neumarkt.pages.dev (durch `_headers` für Suchmaschinen gesperrt).
- Custom Domain `neu.pibaneumarkt.de` ist im Projekt angelegt. Bei checkdomain fehlt noch: CNAME `neu` -> `piba-neumarkt.pages.dev`.
- Geprüft (curl): Startseite 200, 301-Weiterleitungen (/platzbuchung, /wir, /hansefit) ok, 404 ok, `X-Robots-Tag: noindex` aktiv.
- Canonical-URLs, Sitemap, interne Links und Weiterleitungsziele enden bei Unterseiten auf `/`, weil Cloudflare Pages `/seite` per 308 auf `/seite/` umleitet.
