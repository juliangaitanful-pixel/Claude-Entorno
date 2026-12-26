"""Abre páginas públicas de la Alcaldía y el Concejo de Quimbaya, toma
pantallazos, guarda el texto y descarga los documentos de Territorio Panaca.
Si una página pide verificación o bloquea, lo anota y sigue: no la evade."""
import hashlib, json, re
from pathlib import Path
from urllib.parse import unquote, urljoin, urlparse
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1] / "datos"
DOCS = OUT / "documentos"
DOCS.mkdir(parents=True, exist_ok=True)
BASE = "https://www.quimbaya-quindio.gov.co"
PAGINAS = {
    "buscar_027_2025": BASE + "/buscar;q=acuerdo%20027%20de%202025",
    "buscar_estatuto": BASE + "/buscar;q=estatuto%20tributario",
    "buscar_plusvalia": BASE + "/buscar;q=plusvalia",
    "concejo_buscar_027": "https://www.concejo-quimbaya.gov.co/buscar;q=acuerdo%20027",
    "concejo_buscar_panaca": "https://www.concejo-quimbaya.gov.co/buscar;q=panaca",
    "mepot": BASE + "/tema/pbot-809879",
}
EXT = re.compile(r"\.(pdf|docx?|xlsx?|zip|rar)(\?|$)", re.I)
EVITAR = re.compile(r"mandamiento|notificaci|emplazamiento|cobro", re.I)  # avisos con datos de particulares
INTERES = re.compile(r"025|015 de 2026|panaca|\bdts\b|plan maestro|pbot|mepot|exposici|cartograf|ponencia|cabildo|027|rentas|estatuto|plusval", re.I)
MAX = 95 * 1024 * 1024
log, vistos = [], set()

def nota(t):
    print(t, flush=True); log.append(t)

def guardar(nombre, cuerpo, origen):
    h = hashlib.sha256(cuerpo).hexdigest()
    if h in vistos: return
    vistos.add(h)
    nombre = re.sub(r"[^\w.\-]+", "_", unquote(nombre))[-120:]
    if len(cuerpo) > MAX:
        nota(f"- MUY GRANDE, no guardado: {nombre} ({len(cuerpo)} bytes) {origen}"); return
    (DOCS / nombre).write_bytes(cuerpo)
    nota(f"- Guardado: {nombre} ({len(cuerpo)} bytes) desde {origen}")

def enlaces_en(obj, acc):
    if isinstance(obj, dict):
        for v in obj.values(): enlaces_en(v, acc)
    elif isinstance(obj, list):
        for v in obj: enlaces_en(v, acc)
    elif isinstance(obj, str) and len(obj) < 1000 and EXT.search(obj):
        acc.add(obj)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(locale="es-CO", viewport={"width": 1366, "height": 900}, accept_downloads=True)
    por_bajar, subpaginas = {}, {}

    def visitar(clave, url, buscar_sub):
        nota(f"\n## {clave}\n{url}")
        pg = ctx.new_page(); red = []; jsons = []
        def resp(r):
            red.append(f"{r.status} {r.request.resource_type} {r.url}")
            if "json" in (r.headers.get("content-type") or ""):
                try: jsons.append((r.url, r.json()))
                except Exception: pass
        pg.on("response", resp)
        try:
            r = pg.goto(url, wait_until="domcontentloaded", timeout=90000)
            nota(f"- HTTP {r.status if r else '?'}")
            try: pg.wait_for_load_state("networkidle", timeout=45000)
            except Exception: pass
            for _ in range(12):
                pg.mouse.wheel(0, 900); pg.wait_for_timeout(700)
            pg.screenshot(path=str(OUT / f"{clave}.png"), full_page=True)
            (OUT / f"{clave}.txt").write_text(pg.inner_text("body"), encoding="utf-8")
            hrefs = pg.eval_on_selector_all("a[href]", "e=>e.map(a=>[a.href,(a.innerText||a.title||'').trim()])")
            (OUT / f"{clave}_enlaces.json").write_text(json.dumps(hrefs, ensure_ascii=False, indent=1), encoding="utf-8")
            for h, t in hrefs:
                if EVITAR.search(unquote(h) + " " + t): continue
                if EXT.search(h) and INTERES.search(unquote(h) + " " + t): por_bajar[h] = t
                elif buscar_sub and INTERES.search(unquote(h) + " " + t) and "quimbaya" in urlparse(h).netloc:
                    subpaginas.setdefault(h, t)
            acc = set()
            for _, j in jsons: enlaces_en(j, acc)
            (OUT / f"{clave}_archivos_en_datos.txt").write_text("\n".join(sorted(acc)), encoding="utf-8")
            for a in acc:
                if EVITAR.search(unquote(a)): continue
                if INTERES.search(unquote(a)): por_bajar.setdefault(urljoin(url, a), "")
            # Archivos que solo se descargan con clic
            loc = pg.get_by_text(re.compile(r"(proyecto de acuerdo nro 025|dts ambiental|plan maestro|descargar|\.pdf)", re.I))
            for i in range(min(loc.count(), 25)):
                antes = pg.url
                try:
                    with pg.expect_download(timeout=6000) as d: loc.nth(i).click(timeout=4000)
                    guardar(d.value.suggested_filename, Path(d.value.path()).read_bytes(), d.value.url)
                except Exception: pass
                if pg.url != antes:
                    if buscar_sub: subpaginas.setdefault(pg.url, "clic")
                    pg.goto(antes, wait_until="domcontentloaded"); pg.wait_for_timeout(5000)
        except Exception as e:
            nota(f"- ERROR: {type(e).__name__}: {str(e)[:300]}")
        (OUT / f"{clave}_red.txt").write_text("\n".join(red), encoding="utf-8")
        pg.close()

    for k, u in PAGINAS.items(): visitar(k, u, True)
    for i, (u, t) in enumerate(list(subpaginas.items())[:25]):
        if u.rstrip("/") not in {x.rstrip("/") for x in PAGINAS.values()}:
            visitar(f"sub2_{i:02d}", u, False)

    nota("\n## Descargas directas")
    for u, t in por_bajar.items():
        try:
            r = ctx.request.get(u, timeout=180000)
            tipo = r.headers.get("content-type", "")
            if r.ok and "html" not in tipo: guardar(Path(urlparse(u).path).name or "archivo", r.body(), u)
            else: nota(f"- HTTP {r.status} {tipo}: {u}")
        except Exception as e: nota(f"- ERROR {u}: {str(e)[:200]}")
    b.close()

(OUT / "registro_2.md").write_text("# Registro del robot\n" + "\n".join(log) + "\n", encoding="utf-8")
