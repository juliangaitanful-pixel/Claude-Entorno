"""Segmentación MECE de la pequeña empresa en la GEIH 2025 (enero a diciembre, promedio mensual).

Universo (15.242 personas al mes, 192 casos):
  - Grupo A: patrones o cuentapropistas (P6430 = 4 o 5) cuyas ventas anuales (P3057 x 12, o P3059)
    están en el rango de pequeña empresa del Decreto 957 para su sector (RAMA2D_R4).
  - Grupo C1: cuentapropistas (P6430 = 4) sin dato de ventas, cuya ganancia anual (P550, o
    P6750 / P6760 x 12) supera el piso de ganancia de una pequeña formal (EAM, EAS, EAC 2024)
    y que deciden ellos su horario y su precio (P3047 y P3049 = 1 o 2).

Árbol de segmentación (variables que DEFINEN los segmentos):
  Nivel 1, modelo de operación:
    Empresa con empleados: P6430 = 5 (patrón o empleador) o P1801S1 > 0 (trabajadores con pago).
    Unipersonal: el resto.
  Nivel 2:
    Empresas, por actividad (RAMA2D_R4, CIIU Rev. 4):
      1. Comercial 45-47 | 2. Construcción 41-43 | 3. Industrial 10-33 |
      4. Agropecuaria o minera 01-09 | 5. Servicios 49-99 (y 35-39)
    Unipersonales, por forma de trabajo (P6765):
      6. Profesional independiente por honorarios (P6765 = 1)
      7. Independiente de oficio o comercio (P6765 = 6 en su oficio, 7 negocio, u otro)

Margen de error: bootstrap de 1.000 réplicas, remuestreando hogares (DIRECTORIO) dentro de cada mes.
La base pública no trae los estratos del diseño, así que es una aproximación.

Salidas: resultados/segmentos_pequena_2025.csv, resultados/segmentos_pequena_2025_personas.csv,
resultados/perfil_segmentos_pequena_2025.csv
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analisis_anual as aa  # noqa: E402

warnings.filterwarnings("ignore")
MESES = [f"2025-{m:02d}" for m in range(1, 13)]


def segmento(x):
    r = x["RAMA2D_R4"]
    if x["P6430"] == 5 or (x["P1801S1"] if pd.notna(x["P1801S1"]) else 0) > 0:
        if 45 <= r <= 47:
            return "1. Empresa comercial"
        if 41 <= r <= 43:
            return "2. Empresa de construcción"
        if 10 <= r <= 33:
            return "3. Empresa industrial"
        if r <= 9:
            return "4. Empresa agropecuaria o minera"
        return "5. Empresa de servicios"
    if x["P6765"] == 1:
        return "6. Profesional independiente por honorarios"
    return "7. Independiente de oficio o comercio"


def pct(d, m):
    return round((d["w"] * m).sum() / d["w"].sum() * 100)


def main():
    u = pd.read_csv(aa.SALIDA / "umbral_ganancia_pequena.csv")
    piso = u[u["actividad"] == "TOTAL SECTOR"].set_index("sector")["piso_ganancia_uvt_mediana"]
    t = aa.clasificar(pd.concat([aa.cargar_mes(m) for m in MESES], ignore_index=True), piso)
    t["w"] = t["FEX_C18"] / len(MESES)
    autonomo = t["P3047"].isin([1, 2]) & t["P3049"].isin([1, 2])
    s = t[t["grupo"].str.startswith("A") | (t["grupo"].str.startswith("C") & autonomo)].copy()
    s["segmento"] = s.apply(segmento, axis=1)
    s["nivel1"] = np.where(s["segmento"].str[0].isin(list("12345")), "Empresa con empleados", "Unipersonal")

    # Margen de error
    t["clu"] = t["mes_encuesta"] + "_" + t["DIRECTORIO"].astype(str)
    s["clu"] = s["mes_encuesta"] + "_" + s["DIRECTORIO"].astype(str)
    marco = t[["clu", "mes_encuesta"]].drop_duplicates().set_index("clu")
    agg = s.groupby(["clu", "segmento"])["w"].sum().unstack(fill_value=0).reindex(marco.index, fill_value=0)
    rng = np.random.default_rng(2)
    bloques = [g.values for _, g in agg.groupby(marco["mes_encuesta"])]
    reps = pd.DataFrame([sum(v[rng.integers(0, len(v), len(v))].sum(0) for v in bloques) for _ in range(1000)],
                        columns=agg.columns)
    est = agg.sum()
    for nombre, cols in [("Empresa con empleados (1-5)", [c for c in agg if c[0] in "12345"]),
                         ("Unipersonal (6-7)", [c for c in agg if c[0] in "67"]),
                         ("TOTAL", list(agg.columns))]:
        reps[nombre] = reps[cols].sum(1)
        est[nombre] = est[cols].sum()
    se = reps.std()
    tabla = pd.DataFrame({
        "casos": s.groupby("segmento").size(), "personas_mes": est.round(0), "cv_%": (se / est * 100).round(1),
        "ic95_inf": reps.quantile(.025).round(0), "ic95_sup": reps.quantile(.975).round(0)})
    tabla.loc["TOTAL", "casos"] = len(s)
    tabla.to_csv(aa.SALIDA / "segmentos_pequena_2025.csv")
    print(tabla.to_string(), "\n")

    # Perfil descriptivo de cada segmento (variables que CARACTERIZAN, no que definen)
    filas = []
    for k, d in s.groupby("segmento"):
        filas.append({
            "segmento": k, "casos": len(d), "personas_mes": round(d["w"].sum()),
            "ventas_mediana_millones_año (P3057/P3059)": round(d["ventas_anuales"].median() / 1e6) if d["ventas_anuales"].notna().any() else None,
            "ganancia_mediana_millones_mes (P6750/P550)": round(d["ganancia_anual"].median() / 12 / 1e6, 1),
            "trabajadores_pagados_mediana (P1801S1)": d["P1801S1"].median(),
            "local_fijo_u_oficina_% (P6880=7)": pct(d, d["P6880"] == 7),
            "en_su_vivienda_% (P6880=1)": pct(d, d["P6880"] == 1),
            "registro_mercantil_% (P3067=1)": pct(d, d["P3067"] == 1),
            "lleva_contabilidad_% (P6775=1)": pct(d, d["P6775"] == 1),
            "cotiza_pension_% (P6920=1)": pct(d, d["P6920"] == 1),
            "universitario_o_posgrado_% (P3042>=10)": pct(d, d["P3042"] >= 10),
            "mujeres_% (P3271=2)": pct(d, d["P3271"] == 2),
            "edad_mediana (P6040)": d["P6040"].median(),
            "cabecera_municipal_% (CLASE=1)": pct(d, d["CLASE"] == 1),
            "independiente_por_independencia_% (P1879=3)": pct(d, d["P1879"] == 3),
            "independiente_porque_empezo_negocio_% (P1879=6)": pct(d, d["P1879"] == 6),
            "decide_que_vender_con_socios_% (P3048=2)": pct(d, d["P3048"] == 2),
            "antiguedad_mediana_años (P6426)": round(d["P6426"].median() / 12, 1),
            "horas_semana_mediana (P6800)": d["P6800"].median(),
        })
    perfil = pd.DataFrame(filas).set_index("segmento").T
    perfil.to_csv(aa.SALIDA / "perfil_segmentos_pequena_2025.csv")
    print(perfil.to_string())

    cols = ["mes_encuesta", "DIRECTORIO", "SECUENCIA_P", "ORDEN", "FEX_C18", "segmento", "nivel1", "grupo",
            "posicion", "sector_decreto_957", "RAMA2D_R4", "RAMA4D_R4", "OFICIO_C8", "P6765", "P6880", "P3069",
            "P1801S1", "P3067", "P6775", "P6920", "P3042", "P3271", "P6040", "CLASE", "DPTO", "P1879", "P3047",
            "P3048", "P3049", "P6426", "P6800", "ventas_anuales", "ventas_anuales_uvt", "ganancia_anual",
            "ganancia_anual_uvt"]
    s[[c for c in cols if c in s]].to_csv(aa.SALIDA / "segmentos_pequena_2025_personas.csv", index=False)


if __name__ == "__main__":
    main()
