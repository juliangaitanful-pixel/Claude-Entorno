"""Baja la GEIH 2025 (DANE, catálogo 853) mes a mes y guarda solo lo necesario para cruzar con la
EMICRON 2025: productos financieros del hogar (P5222) de los trabajadores por cuenta propia y patrones.
Salida: datos/geih_2025_cruce/duenos_productos.csv y registro.md. La EMICRON sale de la muestra de la
GEIH; ambas comparten DIRECTORIO y SECUENCIA_P, y ORDEN de la persona (SECUENCIA_ENCUESTA en EMICRON).
"""
import io, urllib.request, zipfile
from pathlib import Path
import pandas as pd

B = Path(__file__).resolve().parents[1] / "datos" / "geih_2025_cruce"
B.mkdir(parents=True, exist_ok=True)
URL = "https://microdatos.dane.gov.co/index.php/catalog/{}"
MESES = {"ENERO": "853/download/24263", "FEBRERO": "853/download/24264", "MARZO": "853/download/24267",
         "ABRIL": "853/download/24269", "MAYO": "853/download/24268", "JUNIO": "853/download/24266",
         "JULIO": "853/download/24265", "AGOSTO": "853/download/24307", "SEPTIEMBRE": "853/download/24324",
         "OCTUBRE": "853/download/24382", "NOVIEMBRE": "853/download/24406", "DICIEMBRE": "853/download/24463"}
log, partes = ["# Registro GEIH 2025 para cruce con EMICRON", ""], []

def leer(z, clave, ocup=False):
    base = lambda n: n.upper().replace("\xa0", " ").split("/")[-1]
    m = next(n for n in z.namelist() if n.upper().endswith(".CSV") and (base(n) == clave if ocup else clave in base(n)))
    crudo = z.read(m)
    try: t = crudo.decode("utf-8")
    except UnicodeDecodeError: t = crudo.decode("latin-1")
    return pd.read_csv(io.StringIO(t), sep=";", low_memory=False)

for mes, rec in MESES.items():
    try:
        req = urllib.request.Request(URL.format(rec), headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=900) as r:
            z = zipfile.ZipFile(io.BytesIO(r.read()))
        oc = leer(z, "OCUPADOS.CSV", True)
        h = leer(z, "DATOS DEL HOGAR")
        k = ["DIRECTORIO", "SECUENCIA_P"]
        o = oc[oc.P6430.isin([4, 5])][k + ["ORDEN", "P6430", "FEX_C18"] + [c for c in ("RAMA4D_R4", "RAMA2D_R4") if c in oc.columns]]
        cols = [c for c in h.columns if c.startswith("P5222")]
        d = o.merge(h[k + cols], on=k, how="left")
        d["MES_REF"] = mes
        partes.append(d)
        log.append(f"- {mes}: {len(oc)} ocupados, {len(o)} cuenta propia o patrones, columnas P5222: {len(cols)}")
    except Exception as e:
        log.append(f"- {mes}: ERROR {e!r}")
if partes:
    pd.concat(partes).to_csv(B / "duenos_productos.csv", index=False)
try:
    req = urllib.request.Request("https://www.dane.gov.co/files/sen/nomenclatura/ciiu/Estructura-detallada-CIIU-4AC-2022.xlsx", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=300) as r:
        (B / "CIIU_Rev4AC_2022_estructura.xlsx").write_bytes(r.read())
    log.append("- CIIU Rev. 4 A.C. 2022 (DANE): descargada")
except Exception as e:
    log.append(f"- CIIU: ERROR {e!r}")
(B / "registro.md").write_text("\n".join(log) + "\n", encoding="utf-8")
print("\n".join(log))
