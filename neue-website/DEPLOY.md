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

## 3. Livegang (erst nach der Testphase und dem OK)
1. DNS-Einträge sichern: Screenshot aller Einträge beim Anbieter (besonders MX und TXT für E-Mail play@…).
2. Einen Tag vorher TTL auf 300 Sekunden stellen.
3. In `neue-website/_headers` die Zeile `X-Robots-Tag: noindex, nofollow` entfernen, neu bauen, pushen.
4. Domain im Pages-Projekt als Custom domain hinzufügen (pibaneumarkt.de und www), Einträge beim Anbieter ersetzen. MX/TXT unverändert lassen.
5. Sitemap `https://www.pibaneumarkt.de/sitemap.xml` in der Search Console einreichen.
6. Rückweg: alte Wix-Einträge wieder eintragen.
