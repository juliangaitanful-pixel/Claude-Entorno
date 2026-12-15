"""Preguntas adicionales para las fichas, por grupo y en el total (preguntas y opciones tomadas del
diccionario de datos del DANE, GEIH 2025, catálogo 853 de microdatos):

  P6080  autorreconocimiento étnico (características generales)
  P5222S1-S8  productos financieros que usa alguien del hogar (vivienda y hogar; casillas: vacío = no usa)
  P6990  afiliación a riesgos laborales (ARL)       P9450  afiliación a caja de compensación familiar
  P6775  el negocio lleva contabilidad o libro de registro diario
  P5000  cuartos del hogar     P5010  cuartos donde duermen
  P5140  arriendo que paga / P5130  arriendo que estima pagaría si la vivienda no es arrendada
  P3057  ventas o ingresos totales del negocio el mes pasado (solo si P3056 = 1: tiene negocio de
         producción, comercio o servicios)
  P3058S1-S5  cuánto pagó el mes anterior para el funcionamiento del negocio: salarios u honorarios;
         insumos o mercancía; arriendo del local; servicios básicos; transporte, mantenimiento y alquiler de equipos
  P6915  en caso de enfermedad, cómo cubriría los costos médicos (una sola respuesta)
  P1805  si le ofrecieran un empleo asalariado ganando lo mismo y con prestaciones, ¿aceptaría?

Salida: resultados/{PREFIJO}_extras.json
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

PREFIJO = os.environ.get("PREFIJO", "grupos_naturales")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from agrupar_pequena import CRUDO, LLAVE_P, SALIDA, UNIVERSO  # noqa: E402

COLS = {"caracteristicas": ["P6080"], "ocupados": ["P6990", "P9450", "P6775", "P1805", "P6915", "P3056", "P3057"] + [f"P3058S{i}" for i in range(1, 6)],
        "hogar": ["P5090", "P5000", "P5010", "P5130", "P5140"] + [f"P5222S{i}" for i in range(1, 11)]}

SI_NO = {1: "Sí", 2: "No", 9: "No sabe"}
PREGUNTAS = {
    "etnia": ("Cómo se reconoce", "De acuerdo con su cultura, pueblo o rasgos físicos, ¿cómo se reconoce?", "P6080",
              {1: "Indígena", 2: "Gitano (Rom)", 3: "Raizal", 4: "Palenquero", 5: "Negro, mulato, afrodescendiente o afrocolombiano",
               6: "Ninguno de esos grupos"}),
    "arl": ("Riesgos laborales (ARL)", "¿Está afiliado, por una empresa o por su cuenta, a una aseguradora de riesgos laborales (accidentes de trabajo, enfermedad profesional)?", "P6990", SI_NO),
    "caja": ("Caja de compensación familiar", "¿Está afiliado a una caja de compensación familiar?", "P9450", SI_NO),
    "contabilidad": ("Lleva contabilidad", "¿El negocio lleva contabilidad (balance general y estado de pérdidas y ganancias cada año) o un libro de registro diario de operaciones? Solo se pregunta a quien tiene negocio.", "P6775",
                     {1: "Sí", 2: "No", 3: "No aplica", 4: "No sabe", 9: "No sabe"}),
    "enfermedad": ("Si se enferma, cómo cubriría los gastos", "En caso de enfermedad, ¿cómo cubriría los costos médicos y los medicamentos? Da una sola respuesta.", "P6915",
                   {1: "Por la EPS, como cotizante", 2: "Por el régimen subsidiado", 3: "Como beneficiario de otro afiliado", 4: "Con sus ahorros",
                    5: "Con ayuda de hijos o familiares", 6: "Con otro seguro o cubrimiento (prepagada, póliza)", 7: "Pidiendo prestado",
                    8: "Vendiendo su vivienda o bienes", 9: "Empeñando bienes del hogar", 10: "No lo ha pensado", 11: "No tiene recursos", 12: "Otro"}),
    "asalariado": ("Cambiaría su negocio por un empleo", "Si le ofrecieran un empleo como asalariado en el que ganara lo mismo que hoy, pero con prestaciones, ¿lo aceptaría?", "P1805", {1: "Sí", 2: "No"}),
}
PRODUCTOS = {1: "Cuenta corriente", 2: "Cuenta de ahorros", 3: "CDT", 4: "Préstamo para compra de vivienda",
             5: "Préstamo para compra de vehículo", 6: "Préstamo de libre inversión", 7: "Tarjeta de crédito", 8: "Otro"}


def base():
    p = pd.read_csv(SALIDA / UNIVERSO, usecols=LLAVE_P + ["mes_encuesta", "FEX_C18", "ventas_anuales"])
    p["grupo"] = pd.read_csv(SALIDA / f"{PREFIJO}_personas.csv")["grupo_natural"].values
    p["w"] = p["FEX_C18"] / 12
    ex = []
    for mes in p["mes_encuesta"].unique():
        x = p[p["mes_encuesta"] == mes][LLAVE_P + ["mes_encuesta"]]
        for mod, cols in COLS.items():
            m = pd.read_csv(CRUDO / mes / f"{mod}.csv", sep=";", low_memory=False, usecols=lambda c: c in LLAVE_P + cols)
            if mod == "hogar":
                x = x.merge(m.drop_duplicates(["DIRECTORIO", "SECUENCIA_P"]).drop(columns="ORDEN", errors="ignore"),
                            on=["DIRECTORIO", "SECUENCIA_P"], how="left")
            else:
                x = x.merge(m, on=LLAVE_P, how="left")
        ex.append(x)
    return p.merge(pd.concat(ex), on=LLAVE_P + ["mes_encuesta"], how="left")


GASTOS = {1: "Salarios u honorarios", 2: "Insumos o mercancía", 3: "Arriendo del local, bodega o sitio",
          4: "Agua, luz, gas, teléfono e internet", 5: "Transporte, mantenimiento y alquiler de equipos"}


def pesos(v):
    v = pd.to_numeric(v.astype(str).str.strip().replace({"": None, "nan": None}), errors="coerce")
    return v.where(~v.isin([98, 99]))


def gastos(x):
    """Ventas y gastos del mes pasado, solo para quien tiene negocio de producción, comercio o servicios (P3056 = 1)."""
    cols = [f"P3058S{i}" for i in GASTOS]
    g = pd.DataFrame({c: pesos(x[c]) for c in cols + ["P3057"]}, index=x.index)
    tot = g[cols].sum(axis=1, min_count=1)
    ok = tot.notna() & (tot > 0)
    w = x["w"]
    W = (tot[ok] * w[ok]).sum()
    ven = g["P3057"].where(g["P3057"] > 0)
    ven_mes = (x["ventas_anuales"] / 12).where(x["ventas_anuales"] > 0)  # la misma cifra de ventas del resto de la ficha
    # Las tres columnas de la tabla (vende, gasta, gasta de cada 100) salen de las mismas personas: las que reportan
    # ventas y gastos. Si no, en la micro se comparaba a todos los que venden (incluidas fincas, P3059) con solo los que gastan.
    ambos = ok & ven_mes.notna()
    return {"nombre": "Cuánto vende y en qué gasta su negocio",
            "pregunta": "¿Cuál fue el valor de las ventas o ingresos totales de su actividad o negocio el mes pasado? ¿Cuánto pagó el mes anterior para el funcionamiento del negocio en salarios u honorarios, insumos o mercancía, arriendo del local, servicios básicos y transporte o mantenimiento? Solo se pregunta a quien tiene un negocio de producción, comercio o servicios.",
            "casos": int(ok.sum()), "casos_ventas": int(ven.notna().sum()),
            "ventas_mediana": mediana(ven / 1e6, w), "gasto_mediana": mediana(tot.where(ok) / 1e6, w),
            "gasto_pct_ventas": mediana((tot / ven * 100).where(ok), w),
            "ventas": reparto_num(ven_mes.where(ambos) / 1e6, w), "gasto": reparto_num(tot.where(ambos) / 1e6, w),
            "gasto_ventas": reparto_num((tot / ven_mes * 100).where(ambos), w),
            "filas": sorted([{"cat": e, "pct": round(float((g.loc[ok, f"P3058S{i}"].fillna(0) * w[ok]).sum() / W * 100), 1) if W else 0,
                              "casos": int((g.loc[ok, f"P3058S{i}"] > 0).sum())} for i, e in GASTOS.items()], key=lambda f: -f["pct"])}


def cuantil(v, w, q):
    ok = v.notna()
    if not ok.any():
        return None
    v, w = v[ok].to_numpy(float), w[ok].to_numpy()
    o = v.argsort()
    acum = w[o].cumsum()
    return float(v[o][acum.searchsorted(acum[-1] * q)])


def reparto_num(v, w):
    """Máximo, 10 % de arriba, cuartiles, mediana, 10 % de abajo y mínimo (ponderados)."""
    ok = v.notna()
    if not ok.any():
        return None
    out = {k: cuantil(v, w, q) for k, q in [("p90", .9), ("p75", .75), ("mediana", .5), ("p25", .25), ("p10", .1)]}
    return {"casos": int(ok.sum()), "max": float(v[ok].max()), **out, "min": float(v[ok].min())}


def mediana(v, w):
    ok = v.notna()
    if not ok.any():
        return None
    v, w = v[ok].to_numpy(float), w[ok].to_numpy()
    o = v.argsort()
    acum = w[o].cumsum()
    return float(v[o][acum.searchsorted(acum[-1] / 2)])


def reparto(x, col, etiquetas):
    ok = x[col].notna()
    W = x.loc[ok, "w"].sum()
    t = x[ok].groupby(x.loc[ok, col].map(lambda v: etiquetas.get(int(v), str(v)))).agg(casos=("w", "size"), p=("w", "sum"))
    t = t.sort_values("p", ascending=False)
    return {"responden": int(ok.sum()), "filas": [{"cat": c, "pct": round(r.p / W * 100, 1), "casos": int(r.casos)} for c, r in t.iterrows()]}


def rangos(v, cortes):
    return v.map(lambda n: np.nan if pd.isna(n) else next(e for tope, e in cortes if n <= tope))


def resumen(x):
    out = {k: {"nombre": n, "pregunta": q, **reparto(x, col, et)} for k, (n, q, col, et) in PREGUNTAS.items()}
    hogar = x[x["P5090"].notna()]
    W = hogar["w"].sum()
    out["productos"] = {"nombre": "Productos financieros del hogar",
                        "pregunta": "¿Cuáles de estos productos financieros usa usted o alguien de su hogar? Puede marcar varios.",
                        "responden": int(len(hogar)),
                        "filas": sorted([{"cat": e, "pct": round(hogar.loc[hogar[f"P5222S{i}"] == 1, "w"].sum() / W * 100, 1),
                                          "casos": int((hogar[f"P5222S{i}"] == 1).sum())} for i, e in PRODUCTOS.items()],
                                        key=lambda f: -f["pct"])}
    out["productos"]["filas"].append({"cat": "Ninguno", "pct": round(hogar.loc[hogar["P5222S9"] == 1, "w"].sum() / W * 100, 1),
                                      "casos": int((hogar["P5222S9"] == 1).sum())})
    x = x.assign(cuartos=rangos(x["P5000"], [(2, "1 o 2"), (3, "3"), (4, "4"), (5, "5"), (99, "6 o más")]),
                 dormitorios=rangos(x["P5010"], [(1, "1"), (2, "2"), (3, "3"), (99, "4 o más")]))
    for k, n, q, col in [("cuartos", "Cuartos de la vivienda", "Contando sala y comedor, ¿de cuántos cuartos en total dispone el hogar?", "cuartos"),
                         ("dormitorios", "Cuartos para dormir", "¿En cuántos de esos cuartos duermen las personas del hogar?", "dormitorios")]:
        ok = x[col].notna()
        Wc = x.loc[ok, "w"].sum()
        orden = {"1 o 2": 0, "1": 0, "2": 1, "3": 2, "4": 3, "5": 4, "4 o más": 5, "6 o más": 6}
        t = x[ok].groupby(col).agg(casos=("w", "size"), p=("w", "sum"))
        out[k] = {"nombre": n, "pregunta": q, "responden": int(ok.sum()),
                  "mediana": mediana(x[{"cuartos": "P5000", "dormitorios": "P5010"}[k]], x["w"]),
                  "filas": [{"cat": c, "pct": round(r.p / Wc * 100, 1), "casos": int(r.casos)}
                            for c, r in sorted(t.iterrows(), key=lambda kv: orden.get(kv[0], 9))]}
    out["gastos"] = gastos(x)
    arr = x["P5140"].where(x["P5140"] > 1000).fillna(x["P5130"].where(x["P5130"] > 1000)) / 1e6
    paga = x["P5140"] > 1000
    out["arriendo"] = {"nombre": "Lo que vale su vivienda en arriendo",
                       "pregunta": "Si vive en arriendo: ¿cuánto paga al mes? Si no: ¿cuánto cree que tendría que pagar al mes si la arrendara? En millones de pesos.",
                       "responden": int(arr.notna().sum()), "mediana": mediana(arr, x["w"]),
                       "mediana_paga": mediana(arr.where(paga), x["w"]), "casos_paga": int(paga.sum()),
                       "mediana_estima": mediana(arr.where(~paga), x["w"]), "casos_estima": int((arr.notna() & ~paga).sum())}
    return out


def main():
    d = base()
    res = {str(g): resumen(x) for g, x in d.groupby("grupo")}
    res["Total"] = resumen(d)
    (SALIDA / f"{PREFIJO}_extras.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for g in res:
        r = res[g]
        print(g, "| etnia:", r["etnia"]["filas"][:2], "| arl:", r["arl"]["filas"][0], "| caja:", r["caja"]["filas"][0],
              "| conta:", r["contabilidad"]["filas"][0], r["contabilidad"]["responden"], "| prod:", [(f["cat"][:12], f["pct"]) for f in r["productos"]["filas"][:4]],
              "| gastos:", r["gastos"]["casos"], r["gastos"]["ventas_mediana"], r["gastos"]["gasto_mediana"], [(f["cat"][:10], f["pct"]) for f in r["gastos"]["filas"]],
              "| cuartos:", r["cuartos"]["mediana"], "dorm:", r["dormitorios"]["mediana"], "| arriendo:", r["arriendo"]["mediana"],
              r["arriendo"]["mediana_paga"], r["arriendo"]["mediana_estima"], "| asal:", r["asalariado"]["filas"][:2])


if __name__ == "__main__":
    main()
