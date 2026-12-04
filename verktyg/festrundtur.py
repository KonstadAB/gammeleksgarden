#!/usr/bin/env python3
"""Byter visningen på fest- och bröllopssidan till festlokalens egen rundtur i /360-fest/, på alla tio språk.

Körs från repots rot: python3 verktyg/festrundtur.py (kan köras flera gånger).
Rundturen har fem rum, vart och ett dukat (AI, märkt illustration) och odukat, och startar dukad.
Den byggs med geg-hotel/3dvista/build_fest.py, publiceras i 3DVista på Daniels Mac
(GEG foton/arbetsyta/GEG-fest-rundtur.vtp -> fest-3dvista) och kopieras hit som /360-fest/.
360°-materialet är bara för webbplatsen, aldrig för Google.
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from rundturer import ROOT, picture, scene_text
from rundturer_text import FEST_CHIP, FEST_SWITCH, LANGS, SEC, UI
from tredvista import full_button

e = lambda s: html.escape(s, quote=True)
SCENES = ["22d", "23d", "24d", "25d", "26d", "22", "23", "24", "25", "26"]
CHIPS = ["22d", "23d", "24d", "25d", "26d"]
PAGES = [("fest-och-event/index.html", "fest", "22d"), ("fest-och-event/brollop.html", "brollop", "26d")]


def patch_tour():
    """Små ändringar i 3DVistas index.htm efter varje ny publicering (samma som för /360/)."""
    f = os.path.join(ROOT, "360-fest", "index.htm")
    if not os.path.exists(f):
        return
    s = open(f, encoding="utf-8").read()
    t = s
    if 'name="robots"' not in t:
        t = t.replace("<title>", '<meta name="robots" content="noindex">\n    <title>', 1)
    t = re.sub(r'<meta name="description" content="[^"]*"/>', '<meta name="description" content="360° rundtur i festlokalen på Gammeleksgården i Härslöv"/>', t)
    t = re.sub(r"<title>[^<]*</title>", "<title>Gammeleksgården – festlokalen</title>", t, count=1)
    t = t.replace("Loading virtual tour. Please wait...", "360°")
    if t != s:
        open(f, "w", encoding="utf-8").write(t)


def viewer(lang, rel, key, first):
    t, c = scene_text(lang, first)
    alt = f"{t}. {c}"
    cb = "".join(f'<button type="button" data-scene="{s}" aria-pressed="{"true" if s == first else "false"}">{e(FEST_CHIP[s][lang])}</button>'
                 for s in CHIPS)
    return (f'<!--pano:{key}--><div class="pano-wrap">'
            f'<div class="pano" data-scenes="{",".join(SCENES)}" data-first="{first}" data-tour="{rel}360-fest/" role="region" aria-label="{e(UI["region"][lang])}: {e(t)}">'
            f'{picture(rel, "pano-" + first, alt)}'
            f'<button type="button" class="pano-start"><span class="pano-btn">{e(UI["start"][lang])}</span></button>'
            f'<div class="pano-view"></div>{full_button(lang)}</div>'
            f'<div class="pano-chips" role="group" aria-label="{e(UI["views"][lang])}">{cb}</div>'
            f'<p class="pano-cap" aria-live="polite"><strong>{e(t)}</strong> <span>{e(c)}</span></p>'
            f'<p class="pano-hint" hidden>{e(UI["hint"][lang])} {e(FEST_SWITCH[lang])}</p>'
            f'</div><!--/pano:{key}-->')


def main():
    patch_tour()
    n = 0
    for lang in LANGS:
        for path, key, first in PAGES:
            f = os.path.join(ROOT, (lang + "/" if lang != "sv" else "") + path)
            rel = "../" * (path.count("/") + (0 if lang == "sv" else 1))
            s = open(f, encoding="utf-8").read()
            pat = re.compile(r"<!--pano:%s-->.*?<!--/pano:%s-->" % (key, key), re.S)
            assert len(pat.findall(s)) == 1, (lang, path)
            t = pat.sub(lambda m: viewer(lang, rel, key, first), s)
            m = re.search(r'<script type="application/json" id="pano-t">(.*?)</script>', t, re.S)
            data = json.loads(m.group(1))
            for sid in SCENES:
                data["s"][sid] = list(scene_text(lang, sid))
            js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
            t = t[:m.start(1)] + js + t[m.end(1):]
            if t != s:
                open(f, "w", encoding="utf-8").write(t)
                n += 1
    print(n, "sidor uppdaterade")


if __name__ == "__main__":
    main()
