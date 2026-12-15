#!/usr/bin/env python3
"""Erzeugt eine flache Vorschau mit relativen Links: python3 preview.py ZIELORDNER"""
import re, sys, pathlib, shutil
src = pathlib.Path(__file__).parent / "public"; dst = pathlib.Path(sys.argv[1]); shutil.rmtree(dst, ignore_errors=True); dst.mkdir(parents=True)
shutil.copytree(src/"assets", dst/"assets")
meta = '<meta name="claude:search" content="Vorschau der neuen Website einer Outdoor-Pickleball-Anlage: Startseite mit Fotos, Angeboten, Preisen, Gutschein, Regeln, Öffnungszeiten und FAQ sowie Unterseiten zu Buchung, Events, Über uns und Regionen. Weiße Seite mit dunklen Abschnitten und blauem Akzent, ähnlich einer modernen Sportclub-Landingpage.">'
for f in src.glob("**/index.html"):
    if "assets" in f.parts: continue
    name = "index" if f.parent == src else f.parent.name
    h = f.read_text(encoding="utf8")
    h = re.sub(r'(href|src)="/assets/', r'\1="assets/', h)
    h = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + m[1].replace('/assets/', 'assets/') + '"', h)
    h = re.sub(r'href="/([a-z-]+)/?(#[a-z-]*)?"', lambda m: f'href="{m[1]}.html{m[2] or ""}"', h)
    h = h.replace('href="/"', 'href="index.html"').replace('href=""', 'href="platz-buchen.html"')
    h = re.sub(r'<link rel="canonical"[^>]*>|<link rel="icon"[^>]*>|<script type="application/ld\+json">.*?</script>\n?', '', h, flags=re.S)
    h = h.replace('</title>', '</title>\n' + meta, 1)
    (dst / f"{name}.html").write_text(h, encoding="utf8")
print("Vorschau in", dst)
