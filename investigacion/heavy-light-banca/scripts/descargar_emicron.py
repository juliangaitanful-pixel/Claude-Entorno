"""Descarga del portal de microdatos del DANE la EMICRON 2025 (catálogo 914): módulos de
identificación, inclusión financiera, TIC, personal ocupado (propietario), características y ventas.
Fuente: https://microdatos.dane.gov.co/index.php/catalog/914/get-microdata
Deja los CSV en datos/emicron_2025/ y un registro en datos/emicron_2025/registro.md.
"""
import io, re, zipfile
from pathlib import Path
import requests

BASE = Path(__file__).resolve().parents[1] / "datos" / "emicron_2025"
CAT = "https://microdatos.dane.gov.co/index.php/catalog/914"
QUIERO = ["Emprendimiento", "Sitio", "Ubicacion", "Identificacion", "Inclusion_Financiera", "TIC", "propietario", "Caracteristicas", "Ventas_Ingresos"]
BASE.mkdir(parents=True, exist_ok=True)
log = ["# Registro EMICRON 2025", ""]
s = requests.Session(); s.headers["User-Agent"] = "Mozilla/5.0"
html = s.get(CAT + "/get-microdata", timeout=120).text
log.append(f"Página get-microdata: {len(html)} bytes")
pares = re.findall(r'(BDATOS-EMICRON-[^<"\s]+?\.zip).{0,3000}?(catalog/914/download/\d+)', html, flags=re.S)
if not pares:
    ids = sorted(set(re.findall(r'catalog/914/download/\d+', html)))
    log.append(f"Sin pares nombre-enlace; enlaces encontrados: {ids}")
    pares = [(f"recurso_{i.split('/')[-1]}.zip", i) for i in ids]
vistos = set()
for nombre, ruta in pares:
    if ruta in vistos: continue
    vistos.add(ruta)
    if not any(q.lower() in nombre.lower() for q in QUIERO) and not nombre.startswith("recurso_"):
        log.append(f"- omitido {nombre}"); continue
    r = s.get("https://microdatos.dane.gov.co/index.php/" + ruta, timeout=600)
    log.append(f"- {nombre} ({ruta}) → HTTP {r.status_code}, {len(r.content)} bytes, {r.headers.get('content-type')}")
    try:
        z = zipfile.ZipFile(io.BytesIO(r.content))
    except zipfile.BadZipFile:
        continue
    for m in z.namelist():
        log.append(f"  - contiene {m}")
        if m.lower().endswith((".csv", ".txt", ".sav", ".dta")):
            crudo = z.read(m)
            destino = BASE / Path(m).name
            if m.lower().endswith((".csv", ".txt")):
                try: t = crudo.decode("utf-8")
                except UnicodeDecodeError: t = crudo.decode("latin-1")
                destino.write_text(t, encoding="utf-8")
            else:
                destino.write_bytes(crudo)
(BASE / "registro.md").write_text("\n".join(log) + "\n", encoding="utf-8")
print("\n".join(log))
