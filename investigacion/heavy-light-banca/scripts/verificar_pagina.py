"""Abre la página publicada, pasa el cursor por las barras y guarda lo que dicen los hover."""
import json, urllib.request, time
from playwright.sync_api import sync_playwright
URL = "https://juliangaitanful-pixel.github.io/Claude-Entorno/investigacion/heavy-light-banca/"
out = {}
html = urllib.request.urlopen(URL + "?v=" + str(int(time.time()))).read().decode()
out["tiene_cuantosDe"] = "cuantosDe" in html
out["tiene_Este_grupo_en_tip"] = "Este grupo: " in html
out["bytes"] = len(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 900})
    pg.goto(URL + "?v=" + str(int(time.time()))); pg.wait_for_timeout(1500)
    out["hover"] = {}
    for tab in ["findex", "emicron", "micro_cruce"]:
        pg.click("#tab-" + tab); pg.wait_for_timeout(400)
        pg.evaluate("document.querySelectorAll('[data-accion=detalle]').forEach(b=>b.click())")
        out["hover"][tab] = pg.evaluate("[...document.querySelectorAll('[data-tip]')].map(e=>e.dataset.tip).filter(t=>/Este grupo|Promedio|de cada/.test(t)).slice(0,40)")
    pg.click("#tab-micro_cruce"); pg.screenshot(path="investigacion/heavy-light-banca/resultados/pagina_publicada.png")
open("investigacion/heavy-light-banca/resultados/verificacion_pagina.json", "w").write(json.dumps(out, ensure_ascii=False, indent=1))
