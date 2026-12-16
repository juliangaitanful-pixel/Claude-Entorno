"""Busca y descarga microdatos públicos para el proyecto heavy/light user.

Corre dentro de GitHub Actions (que sí tiene salida a internet).
No adivina URLs de archivos: abre las páginas oficiales, lista los enlaces
que encuentra y descarga solo los que parecen bases de datos o diccionarios.
Todo lo que pasa queda escrito en datos/registro_descarga.md.
"""
import re
import sys
import urllib.parse
from pathlib import Path

import requests

BASE = Path(__file__).resolve().parents[1]
DATOS = BASE / "datos"
REGISTRO = DATOS / "registro_descarga.md"

# Páginas oficiales donde buscar enlaces.
PAGINAS = {
    "banca_oportunidades": [
        "https://www.bancadelasoportunidades.gov.co/es/publicaciones/encuestas-de-demanda",
        "https://www.bancadelasoportunidades.gov.co/es/publicaciones",
        "https://www.bancadelasoportunidades.gov.co/index.php/es/node/1048",
    ],
    "world_bank_findex": [
        "https://microdata.worldbank.org/catalog/7885/get-microdata",
        "https://microdata.worldbank.org/catalog/7885/related-materials",
    ],
}

EXT_DATOS = (".zip", ".rar", ".7z", ".csv", ".xlsx", ".xls", ".dta", ".sav", ".txt")
PALABRAS = ("demanda", "microdato", "diccionario", "findex", "edif", "base")

HEADERS = {"User-Agent": "Mozilla/5.0 (investigacion academica; GitHub Actions)"}
lineas = ["# Registro de descarga", ""]


def log(texto):
    print(texto)
    lineas.append(texto)


def enlaces(url):
    try:
        r = requests.get(url, headers=HEADERS, timeout=60)
    except Exception as e:  # noqa: BLE001
        log(f"- `{url}` → error de conexión: {e}")
        return []
    log(f"- `{url}` → HTTP {r.status_code}, {len(r.content)} bytes")
    if r.status_code != 200 or "html" not in r.headers.get("content-type", ""):
        return []
    hrefs = re.findall(r'href=["\']([^"\']+)["\']', r.text, flags=re.I)
    return sorted({urllib.parse.urljoin(url, h) for h in hrefs})


def descargar(url, carpeta):
    nombre = urllib.parse.unquote(url.split("?")[0].rstrip("/").split("/")[-1])
    destino = carpeta / nombre
    try:
        r = requests.get(url, headers=HEADERS, timeout=300)
    except Exception as e:  # noqa: BLE001
        log(f"  - descarga fallida `{url}`: {e}")
        return
    tipo = r.headers.get("content-type", "")
    if r.status_code != 200 or "text/html" in tipo:
        log(f"  - no descargado `{url}` (HTTP {r.status_code}, {tipo}); probablemente pide iniciar sesión")
        return
    if len(r.content) > 95 * 1024 * 1024:
        log(f"  - omitido por tamaño (>95 MB) `{url}`")
        return
    destino.write_bytes(r.content)
    log(f"  - descargado `{nombre}` ({len(r.content)} bytes) desde `{url}`")


def main():
    for fuente, paginas in PAGINAS.items():
        carpeta = DATOS / fuente
        carpeta.mkdir(parents=True, exist_ok=True)
        log(f"\n## {fuente}\n")
        candidatos = set()
        for p in paginas:
            for h in enlaces(p):
                bajo = h.lower()
                if any(k in bajo for k in PALABRAS):
                    log(f"  - enlace relacionado: `{h}`")
                    if bajo.split("?")[0].endswith(EXT_DATOS):
                        candidatos.add(h)
        log(f"\nArchivos candidatos: {len(candidatos)}")
        for c in sorted(candidatos):
            descargar(c, carpeta)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
