# Neue Website – Piba Sports Neumarkt

Statische Seite (HTML/CSS/JS, kein Build-Tool nötig). Inhalte & Einstellungen stehen oben in `build.py` (Block KONFIGURATION).

- Neu bauen: `python3 build.py`
- Lokal ansehen: `python3 -m http.server 8000` → http://localhost:8000
- Buchung: CircleSquare-Embed (Club-ID aus der bisherigen Seite) auf `/platz-buchen`
- Zum Öffnen der Buchung im neuen Jahr: `booking_open=True` setzen, neu bauen
- Eigene Fotos: `assets/images/courts.jpg` (+ `assets/og-image.jpg` 1200×630 für Link-Vorschau)
- TODO vor Livegang: Impressum/Datenschutz-Text, Telefon, Instagram, Gutschein-Link, Öffnungszeiten prüfen
