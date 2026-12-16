"""Arma index.html (versión 2 de la visual "Del light al heavy").

Lee resultados/fichas.json y textos.json, los inserta en scripts/plantilla_visual_v2.html
(marcadores /*FICHAS*/ y /*TEXTOS*/) y escribe index.html en la carpeta del proyecto.
No calcula cifras: todo número visible sale de los dos JSON.

Uso: python scripts/construir_visual_v2.py
"""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent


def incrustar(obj):
    # JSON seguro dentro de <script>: evita cerrar la etiqueta por accidente
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return s.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def main():
    fichas = json.loads((BASE / "resultados" / "fichas.json").read_text(encoding="utf-8"))
    textos = json.loads((BASE / "textos.json").read_text(encoding="utf-8"))
    plantilla = (BASE / "scripts" / "plantilla_visual_v2.html").read_text(encoding="utf-8")
    for marca in ("/*FICHAS*/", "/*TEXTOS*/"):
        if plantilla.count(marca) != 1:
            raise SystemExit(f"La plantilla debe tener exactamente un marcador {marca}")
    html = plantilla.replace("/*FICHAS*/", incrustar(fichas)).replace("/*TEXTOS*/", incrustar(textos))
    salida = BASE / "index.html"
    salida.write_text(html, encoding="utf-8")
    print(f"Escrito {salida} ({len(html) // 1024} KB)")


if __name__ == "__main__":
    main()
