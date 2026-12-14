"""Descarga del portal de microdatos del DANE los meses de la GEIH usados en el análisis y deja
en datos/geih-crudo/AAAA-MM/ los módulos de ocupados y de características generales (CSV, UTF-8).

La microdata cruda no se sube a GitHub (pesa unos 700 MB); este script la reconstruye.
Uso: python3 investigacion/geih-pequena-empresa/scripts/descargar_geih.py
"""
import io
import urllib.request
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
DESTINO = BASE / "datos" / "geih-crudo"
URL = "https://microdatos.dane.gov.co/index.php/catalog/{}"

# mes -> recurso en el catálogo del DANE (853 = GEIH 2025, 900 = GEIH 2026)
MESES = {
    "2025-01": "853/download/24263", "2025-02": "853/download/24264", "2025-03": "853/download/24267",
    "2025-04": "853/download/24269", "2025-05": "853/download/24268", "2025-06": "853/download/24266",
    "2025-07": "853/download/24265", "2025-08": "853/download/24307", "2025-09": "853/download/24324",
    "2025-10": "853/download/24382", "2025-11": "853/download/24406", "2025-12": "853/download/24463",
    "2026-01": "900/download/24530", "2026-02": "900/download/24594", "2026-03": "900/download/24674",
    "2026-04": "900/download/24703", "2026-05": "900/download/24731", "2026-06": "900/download/24760",
    "2026-07": "900/download/24791", "2026-08": "900/download/24811", "2026-09": "900/download/24884",
    "2026-10": "900/download/24901",
}
MODULOS = {"ocupados": "OCUPADOS.CSV", "caracteristicas": "CARACTER", "hogar": "DATOS DEL HOGAR",
           "otros_ingresos": "OTROS INGRESOS", "migracion": "MIGRACI", "otras_formas": "OTRAS FORMAS"}


def main():
    for mes, recurso in MESES.items():
        carpeta = DESTINO / mes
        if all((carpeta / f"{m}.csv").exists() for m in MODULOS):
            continue
        carpeta.mkdir(parents=True, exist_ok=True)
        print("Descargando", mes)
        with urllib.request.urlopen(URL.format(recurso), timeout=600) as r:
            z = zipfile.ZipFile(io.BytesIO(r.read()))
        for nombre, clave in MODULOS.items():
            def base(n):
                return n.upper().replace("#U00A0", " ").replace("\xa0", " ").split("/")[-1]
            miembro = next(n for n in z.namelist() if n.upper().endswith(".CSV")
                           and (base(n) == clave if nombre == "ocupados" else clave in base(n)))
            crudo = z.read(miembro)
            try:
                texto = crudo.decode("utf-8")
            except UnicodeDecodeError:
                texto = crudo.decode("latin-1")
            (carpeta / f"{nombre}.csv").write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    main()
