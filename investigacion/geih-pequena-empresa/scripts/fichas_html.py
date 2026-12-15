"""Arma las fichas tipo persona de los 6 grupos naturales:
fichas/index.html (página con gráficas) y fichas/README.md (la misma información para leer en GitHub).

Regla de lectura: si la respuesta más común de una pregunta reúne el 65 % o más del grupo,
se dice esa sola respuesta; si no, se muestran las 5 respuestas principales y el resto."""
import json
import sys
import os
from pathlib import Path

import numpy as np
import pandas as pd

# PREFIJO=segmentos_v2 en el entorno genera la versión 2 (3 segmentos por reglas) sin tocar la 1.
PREFIJO = os.environ.get("PREFIJO", "grupos_naturales")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib  # noqa: E402

from fichas_textos import AREA, CIIU4, CIUO4, P3069, PREGUNTAS  # noqa: E402

_t = importlib.import_module(os.environ.get("TEXTOS", "fichas_textos"))
COMPARA, CONCLUSIONES, GRUPOS = _t.COMPARA, _t.CONCLUSIONES, _t.GRUPOS
PORTADA = getattr(_t, "PORTADA", None)
CIUO4 = getattr(_t, "CIUO4", CIUO4)  # la micro trae oficios que la pequeña no tiene

BASE = Path(__file__).resolve().parents[1]
RES = BASE / "resultados"
OUT = BASE / os.environ.get("FICHAS_DIR", "fichas")
UMBRAL = 65

LIMPIA = {
    "Tiene un negocio de industria, comercio, servicios o una finca": "Tiene un negocio",
    "Trabajó por honorarios o prestación de servicios": "Por honorarios o prestación de servicios",
    "Trabajó en su oficio? (plomero, taxista, doméstica por días, etc)": "En su oficio (plomero, taxista…)",
    "Contributivo  (EPS)": "Contributivo (EPS)", "Especial ? (Fuerzas Armadas, Ecopetrol, universidades públicas)": "Especial",
    "Subsidiado? (EPS-S)": "Subsidiado", "Si": "Sí", "Local fijo, oficina, fábrica, etc.": "Local fijo, oficina o fábrica",
    "En esta vivienda": "En su vivienda", "En el campo o área rural, mar o río.": "En el campo",
    "No está casado (a) y vive en pareja hace dos años o más": "Unión libre (2 años o más)",
    "No está casado (a) y vive en pareja hace menos de dos años": "Unión libre (menos de 2 años)",
    "Está casado (a)": "Casado(a)", "Está soltero (a)": "Soltero(a)", "Está separado (a) o divorciado (a)": "Separado(a) o divorciado(a)",
    "Está viudo (a)": "Viudo(a)", "Media académica (Bachillerato clásico)": "Bachillerato", "Media técnica (Bachillerato técnico)": "Bachillerato técnico",
    "Básica secundaria (6o - 9o)": "Secundaria (6.º a 9.º)", "Básica primaria (1o - 5o)": "Primaria",
    "Jefe (a) del hogar": "Es el jefe(a) del hogar", "Pareja, esposo(a), cónyuge, compañero(a)": "Pareja del jefe(a)",
    "Hijo(a), hijastro(a)": "Hijo(a) del jefe(a)", "Propia, totalmente pagada": "Propia y pagada", "Propia, la están pagando": "Propia, la están pagando",
    "En arriendo o subarriendo": "En arriendo", "En usufructo": "Usufructo (prestada)", "Aquí en este municipio": "En este municipio",
    "En otro Municipio": "En otro municipio", "En otro país:": "En otro país", "RISALRALDA": "Risaralda", "BOGOTA": "Bogotá",
    "Horario de trabajo más flexible": "Horario más flexible", "Su cliente o proveedor principal": "Su cliente o proveedor",
    "Sin empleados (trabaja solo)": "Trabaja solo, sin empleados",
}


LIMPIA = {" ".join(k.split()): v for k, v in LIMPIA.items()}
# Patrones y cuenta propia en 2025, promedio mensual (GEIH, P6430 = 4 o 5, FEX_C18 / 12)
TOTAL_INDEPENDIENTES_2025 = 10_422_424


def limpia(c):
    c = " ".join(str(c).split())
    if c in LIMPIA:
        return LIMPIA[c]
    if c.isupper():
        return c.title().replace(" De ", " de ")
    return c


def pct_total_area(a, col, cat):
    t = a[(a.grupo == "Total") & (a.variable == col) & (a.categoria == str(cat))]
    return float(t.pct_grupo.iloc[0]) if len(t) else None


def precision(sub):
    """Coeficiente de variación del total de personas: aproximación con hogares-mes como conglomerados."""
    est = sub["w"].sum()
    y = sub.groupby([sub["mes_encuesta"], sub["DIRECTORIO"]])["w"].sum()
    cv = float(np.sqrt((y ** 2).sum()) / est)
    return {"cv": round(cv * 100, 1), "inf": int(round(est * (1 - 1.96 * cv), -2)), "sup": int(round(est * (1 + 1.96 * cv), -2))}


def main():
    dist = pd.read_csv(RES / f"{PREFIJO}_distribucion.csv")
    vida = pd.read_csv(RES / f"{PREFIJO}_actividad_y_vida.csv", dtype={"grupo": str, "categoria": str})
    fichas = pd.read_csv(RES / f"{PREFIJO}_fichas.csv").set_index("grupo")
    margen = pd.read_csv(RES / f"{PREFIJO}_margen.csv", dtype={"grupo": str}).set_index("grupo")
    pers = pd.read_csv(RES / os.environ.get("UNIVERSO", "segmentos_pequena_2025_personas.csv"))
    pers["g"] = pd.read_csv(RES / f"{PREFIJO}_personas.csv")["grupo_natural"].values
    pers["w"] = pers["FEX_C18"] / 12
    total = pers["w"].sum()

    extras = json.loads((RES / f"{PREFIJO}_extras.json").read_text()) if (RES / f"{PREFIJO}_extras.json").exists() else {}

    def con_total(e):
        """Agrega a cada respuesta del grupo su porcentaje en el total (la rayita de las barras)."""
        out = {}
        for k, v in e.items():
            v = dict(v)
            if "filas" in v:
                tot = {f["cat"]: f["pct"] for f in extras["Total"][k]["filas"]}
                v["filas"] = [{**f, "tot": tot.get(f["cat"])} for f in v["filas"]]
            out[k] = v
        return out

    grupos = []
    for g in sorted(GRUPOS):
        t = GRUPOS[g]
        x = dist[dist.grupo == g]
        variables = []
        for v, s in x.groupby("variable", sort=False):
            if v.startswith("Actividad, división"):
                continue
            s = s.sort_values("pct_grupo", ascending=False)
            filas = [{"cat": limpia(c), "pct": float(p), "tot": float(tt), "casos": int(k)}
                     for c, p, tt, k in zip(s.categoria, s.pct_grupo, s.pct_total, s.casos)]
            variables.append({"nombre": v, "pregunta": PREGUNTAS.get(v, ""), "peso": float(s.peso_en_agrupacion.iloc[0]),
                              "dominante": filas[0]["pct"] >= UMBRAL, "filas": filas,
                              "otros": round(max(0.0, 100 - sum(f["pct"] for f in filas)), 1)})
        variables.sort(key=lambda r: -r["peso"])

        y = vida[vida.grupo == str(g)]

        def ctx(var, etiquetas, n=8):
            s = y[y.variable == var].head(n)
            return [{"cat": f"{c} · {etiquetas.get(int(c), '')}" if etiquetas in (CIIU4, CIUO4) else etiquetas.get(int(c), c),
                     "pct": float(p), "casos": int(k), "tot": pct_total_area(vida, var, c)}
                    for c, p, k in zip(s.categoria, s.pct_grupo, s.casos)]

        def division():
            """Actividad a dos dígitos de la CIIU: menos detalle, pero con más encuestados detrás de cada cifra."""
            s = x[x.variable.str.startswith("Actividad, división")].sort_values("pct_grupo", ascending=False).head(8)
            return [{"cat": c.replace(" ", " · ", 1), "pct": float(p), "casos": int(k), "tot": float(t)}
                    for c, p, k, t in zip(s.categoria, s.pct_grupo, s.casos, s.pct_total)]

        nopago = [{"cat": c.split(" (")[0], "pct": float(p), "casos": int(k), "tot": pct_total_area(vida, "Trabajo no pagado", c),
                   "horas": None if pd.isna(h) else float(h)}
                  for c, p, k, h in zip(*[y[y.variable == "Trabajo no pagado"][c] for c in ["categoria", "pct_grupo", "casos", "horas_semana_promedio"]])
                  if p > 0]
        f, m = fichas.loc[g], margen.loc[str(g)]
        sub = pers[pers.g == g]
        grupos.append({
            "id": g, **t, "casos": int(f.casos), "personas": int(f.personas_mes), "pct": round(f.personas_mes / total * 100, 1),
            "por_ventas": int(round(sub.loc[sub.grupo.str.startswith("A"), "w"].sum())),
            "por_ganancia": int(round(sub.loc[sub.grupo.str.startswith("C"), "w"].sum())),
            "casos_por_ganancia": int(sub.grupo.str.startswith("C").sum()),
            "por_ventas_patron": int(round(sub.loc[sub.grupo.str.startswith("A") & (sub.posicion == "Patrón o empleador"), "w"].sum())),
            "ganancia": {k: float(f[f"ganancia_mes_{k}"]) for k in ["min", "p10", "mediana", "p90", "max"]},
            "ventas": {"casos": int(f.casos_con_ventas), **{k: float(f[f"ventas_mes_{k}"]) for k in ["min", "mediana", "max"]}},
            "margen": {"casos": int(m.casos_con_ambas), **{k: float(m[f"margen_{k}"]) for k in ["p25", "mediana", "p75"]}},
            "variables": variables,
            "actividad": division() if os.environ.get("ACTIVIDAD") == "division" else ctx("Actividad CIIU 4 dígitos", CIIU4), "oficio": ctx("Oficio CIUO 4 dígitos", CIUO4, 6),
            "ciudad": ctx("Dónde vive (AREA y CLASE)", AREA, 8),
            "sitio": ctx("Personas en el sitio de trabajo (P3069)", P3069, 6),
            "segundo": float(y[(y.variable == "Tiene segundo trabajo (P7040)") & (y.categoria == "1")].pct_grupo.sum()),
            "nopago": sorted(nopago, key=lambda r: -r["pct"]),
            "precision": precision(sub),
            "extras": con_total(extras[str(g)]) if extras else {},
        })
    ok = pers["ganancia_anual"].notna()
    gan = (pers.loc[ok, "ganancia_anual"] / 12 / 1e6).to_numpy()
    orden = gan.argsort()
    acum = pers.loc[ok, "w"].to_numpy()[orden].cumsum()
    datos = {"total": int(round(total)), "casos": int(len(pers)), "umbral": UMBRAL, "grupos": grupos,
             "independientes": TOTAL_INDEPENDIENTES_2025, "ganancia_mediana_total": float(gan[orden][acum.searchsorted(acum[-1] / 2)]),
             "precision": precision(pers), "extras_total": extras.get("Total", {}), "conclusiones": CONCLUSIONES, "portada": PORTADA, "actividad_nivel": os.environ.get("ACTIVIDAD", "clase"), "compara": COMPARA}
    OUT.mkdir(exist_ok=True)
    plantilla = (Path(__file__).resolve().parent / "fichas_detalle_plantilla.html").read_text()
    if PORTADA:
        plantilla = plantilla.replace("Seis maneras de ser dueño de una pequeña empresa", PORTADA["titulo_detalle"]).replace(
            "Fichas tipo persona de seis grupos", PORTADA["meta_detalle"])
        for viejo, nuevo in PORTADA.get("reemplazos", []) + PORTADA.get("reemplazos_detalle", []):
            plantilla = plantilla.replace(viejo, nuevo)
    (OUT / "detalle.html").write_text(plantilla.replace("/*DATOS*/null", json.dumps(datos, ensure_ascii=False)))
    personas = (Path(__file__).resolve().parent / "fichas_personas_plantilla.html").read_text()
    if PORTADA:
        personas = personas.replace("Seis user personas de dueños", PORTADA["meta"]).replace(
            "<title>Personas de la pequeña empresa</title>", f"<title>{PORTADA['titulo']}</title>").replace(
            "<b>Personas de la pequeña empresa</b>", f"<b>{PORTADA['barra']}</b>")
        for viejo, nuevo in PORTADA.get("reemplazos", []):
            personas = personas.replace(viejo, nuevo)
    (OUT / "index.html").write_text(personas.replace("/*DATOS*/null", json.dumps(datos, ensure_ascii=False)))
    (OUT / "README.md").write_text(markdown(datos))
    print("listo", OUT)


def fmt(x, d=1):
    return f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def markdown(datos):
    L = [f"# {PORTADA['titulo'] if PORTADA and 'look' in PORTADA else 'Fichas tipo persona de la pequeña empresa'} (GEIH 2025)", "",
         f"{fmt(datos['total'], 0)} personas al mes ({datos['casos']} casos de la encuesta), agrupadas en 6 grupos por cómo trabajan y cómo viven. "
         "Fuente: GEIH 2025 (DANE), promedio mensual con el factor de expansión FEX_C18. La versión con gráficas está en `index.html` de esta carpeta.", "",
         f"**Cómo leer las preguntas:** si una respuesta reúne el {datos['umbral']} % o más del grupo, se dice esa sola. Si no, se muestran las 5 respuestas principales. "
         "Entre paréntesis va el mismo porcentaje en el total de las personas, para comparar. "
         "El **peso** mide cuánto se parecen entre sí los del grupo en esa pregunta frente a cuánto se parecen a los de afuera: "
         "alto quiere decir que esa pregunta es la que los junta; cero o negativo, que no los distingue.", "",
         "| Grupo | Personas al mes | % | Casos |", "|---|---|---|---|"]
    for g in datos["grupos"]:
        L.append(f"| {g['id']}. {g['nombre']} | {fmt(g['personas'], 0)} | {fmt(g['pct'])} % | {g['casos']} |")
    for g in datos["grupos"]:
        L += ["", f"## Grupo {g['id']}. {g['nombre']}", "",
              f"**{fmt(g['personas'], 0)} personas al mes · {g['casos']} casos · {fmt(g['pct'])} % del total.** {g['resumen']}", "",
              (f"Todos entran por lo que vende su empresa (Decreto 957); el {fmt(g['por_ventas_patron'] / g['por_ventas'] * 100, 0)} % son patrones, dueños de la empresa." if g['por_ganancia'] == 0 else
               f"Entran por lo que vende su empresa (Decreto 957): {fmt(g['por_ventas'] / g['personas'] * 100, 0)} % ({fmt(g['por_ventas'], 0)} personas). Entran por lo que ganan, porque trabajan por su cuenta sin ventas que reportar: {fmt(g['por_ganancia'] / g['personas'] * 100, 0)} % ({fmt(g['por_ganancia'], 0)} personas, {g['casos_por_ganancia']} {'caso' if g['casos_por_ganancia'] == 1 else 'casos'})."), "",
              f"### Persona tipo: {g['persona_nombre']} (nombre inventado, armado con lo que tiene la mayoría)", ""]
        L += [f"- {p}" for p in g["persona"]]
        gn, v, m = g["ganancia"], g["ventas"], g["margen"]
        L += ["", "### Ingresos (millones de pesos al mes)", "", "| | Mínimo | 10 % más bajo | Mediana | 10 % más alto | Máximo |", "|---|---|---|---|---|---|",
              f"| Ganancia | {fmt(gn['min'])} | {fmt(gn['p10'])} | {fmt(gn['mediana'])} | {fmt(gn['p90'])} | {fmt(gn['max'])} |",
              f"| Ventas ({v['casos']} casos con dato) | {fmt(v['min'])} | | {fmt(v['mediana'])} | | {fmt(v['max'])} |", "",
              f"Margen de ganancia sobre ventas ({m['casos']} casos con ambos datos): mediana {fmt(m['mediana'])} %, la mitad del grupo entre {fmt(m['p25'])} % y {fmt(m['p75'])} %.", ""]
        for titulo, cond in [("Las preguntas que lo definen (peso 0,10 o más)", lambda r: r["peso"] >= 0.1),
                             ("Las que acompañan (peso entre 0 y 0,10)", lambda r: 0 < r["peso"] < 0.1),
                             ("Las que no lo distinguen (peso 0 o negativo)", lambda r: r["peso"] <= 0)]:
            L += [f"### {titulo}", ""]
            for r in filter(cond, g["variables"]):
                f0 = r["filas"][0]
                if r["dominante"]:
                    txt = f"**{f0['cat']}: {fmt(f0['pct'])} %** ({fmt(f0['tot'])} %)"
                else:
                    txt = " · ".join(f"{f['cat']}: {fmt(f['pct'])} % ({fmt(f['tot'])} %)" for f in r["filas"])
                    if r["otros"] >= 0.5:
                        txt += f" · otras respuestas: {fmt(r['otros'])} %"
                L.append(f"- **{r['nombre']}** · peso {fmt(r['peso'], 2)}. _{r['pregunta']}_ → {txt}")
            L.append("")
        for titulo, clave in [("Qué hacen: actividad (CIIU, 4 dígitos)", "actividad"), ("Qué cargo dicen tener: oficio (CIUO, 4 dígitos)", "oficio"),
                              ("Dónde vive: ciudad, otro municipio o zona rural (AREA y CLASE)", "ciudad"), ("Cuántas personas hay en su sitio de trabajo (P3069)", "sitio")]:
            L += [f"### {titulo}", "", "| | % del grupo | Casos |", "|---|---|---|"]
            L += [f"| {r['cat']} | {fmt(r['pct'])} % | {r['casos']} |" for r in g[clave]]
            L.append("")
        L += [f"### Qué más hacen", "", f"Tiene un segundo trabajo (P7040): {fmt(g['segundo'])} %.", "",
              "| Trabajo sin pago la semana pasada | % del grupo | % del total | Horas a la semana |", "|---|---|---|---|"]
        L += [f"| {r['cat']} | {fmt(r['pct'])} % | {fmt(r['tot'] or 0)} % | {fmt(r['horas']) if r['horas'] else ''} |" for r in g["nopago"]]
        L += ["", "### Lo que todavía no me convence", ""] + [f"- {a}" for a in g["advertencias"]]
    L += ["", "---", "Fuente: GEIH 2025 (DANE), microdatos de enero a diciembre. Cálculos propios. "
          "Grupos armados con distancia de Gower y k-medoides sobre 30 preguntas; ver `../README.md` y `../scripts/agrupar_pequena.py`.", ""]
    return "\n".join(L)


if __name__ == "__main__":
    main()
