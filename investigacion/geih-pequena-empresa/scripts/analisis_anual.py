"""Análisis por periodos de la GEIH: línea base 2025 (enero a diciembre) y comparación de
enero-octubre 2026 contra enero-octubre 2025.

La GEIH encuesta hogares distintos cada mes: no sigue a las mismas personas. Por eso no se puede
saber qué empresa concreta "se perdió"; lo que se compara es cuántas hay en promedio en cada periodo.

Grupos (excluyentes):
  A. Pequeña empresa por VENTAS reales (P3057 x 12 o P3059), dentro del rango del Decreto 957.
  B. Cuentapropistas SIN dato de ventas cuya ganancia neta anual YA alcanza el piso de ventas de
     pequeña empresa (criterio estricto: para un independiente con pocos costos, la ganancia es
     casi igual a lo que factura).
  C. Cuentapropistas SIN dato de ventas cuya ganancia supera el piso de GANANCIA de una pequeña
     formal (piso de ventas x margen mediano de las pequeñas en la EAM, EAS y EAC 2024), sin
     llegar al criterio B.
  D. Patrones SIN dato de ventas con ganancia sobre ese mismo piso (referencia).
Ganancia anual: P550 (ganancia de los últimos 12 meses) cuando la encuesta la pregunta; si no,
P6750 (ganancia del mes) x 12. Personas expandidas: promedio mensual del periodo (FEX_C18 / meses).
Requiere haber corrido scripts/descargar_geih.py y scripts/umbral_ganancia.py.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from filtrar import NO_SABE, POSICION, PERSONAS, RANGOS_UVT, sector

BASE = Path(__file__).resolve().parents[1]
CRUDO = BASE / "datos" / "geih-crudo"
SALIDA = BASE / "resultados"
UVT = {2025: 49_799, 2026: 52_374}
# Tolerancia por redondeo: la gente declara cifras cerradas (79 % de las ventas en múltiplos de
# 10 millones, 84 % de las ganancias en millones exactos). Quien queda hasta 5 % por debajo del
# piso de entrada (ventas de pequeña o ganancia de pequeña) se cuenta adentro: por ejemplo, quien
# dice 18 millones de ganancia cuando el piso de servicios es 18,5. Solo afecta el piso, no el techo.
TOLERANCIA = 0.95
ANIO = ["2025-11", "2025-12"] + [f"2026-{m:02d}" for m in range(1, 11)]
COLS_CA = ["DIRECTORIO", "SECUENCIA_P", "ORDEN", "P3271", "P6040", "P3042"]


def cargar_mes(mes):
    d = CRUDO / mes
    oc = pd.read_csv(d / "ocupados.csv", sep=";", low_memory=False)
    ca = pd.read_csv(d / "caracteristicas.csv", sep=";", low_memory=False, usecols=lambda c: c in COLS_CA)
    f = oc[oc["P6430"].isin(POSICION)].copy().merge(ca, on=["DIRECTORIO", "SECUENCIA_P", "ORDEN"], how="left")
    f = f.assign(mes_encuesta=mes)
    uvt = UVT[int(mes[:4])]

    def limpio(c):
        return f[c].where(~f[c].isin(NO_SABE)) if c in f else pd.Series(float("nan"), index=f.index)

    gan_mes = limpio("P6750") / f["P6760"].fillna(1).clip(lower=1)
    f["ganancia_anual"] = limpio("P550").fillna(gan_mes * 12)
    f["ventas_anuales"] = (limpio("P3057") * 12).fillna(limpio("P3059"))
    f["ganancia_anual_uvt"] = f["ganancia_anual"] / uvt
    f["ventas_anuales_uvt"] = f["ventas_anuales"] / uvt
    return f.copy()


def tamano_uvt(v, sect):
    if pd.isna(v) or sect is None:
        return "sin dato"
    micro, peq, med = RANGOS_UVT[sect]
    return "micro" if v < micro * TOLERANCIA else "pequeña" if v <= peq else "mediana" if v <= med else "grande"


def clasificar(f, piso_ganancia):
    f = f.copy()
    f["posicion"] = f["P6430"].map(POSICION)
    f["personas_empresa"] = f["P3069"].map(PERSONAS)
    f["trabaja_solo"] = f["P3069"] == 1
    f["sector_decreto_957"] = f["RAMA2D_R4"].map(sector)
    f["tamano_ventas"] = [tamano_uvt(v, s) for v, s in zip(f["ventas_anuales_uvt"], f["sector_decreto_957"])]
    f["tamano_ganancia_como_ventas"] = [tamano_uvt(v, s) for v, s in zip(f["ganancia_anual_uvt"], f["sector_decreto_957"])]
    f["piso_ganancia_pequena_uvt"] = f["sector_decreto_957"].map(piso_ganancia)
    techo_peq = f["sector_decreto_957"].map({s: r[1] for s, r in RANGOS_UVT.items()})
    sin_ventas = f["ventas_anuales"].isna()
    cp = f["P6430"] == 4
    sobre_piso_gan = (f["ganancia_anual_uvt"] >= f["piso_ganancia_pequena_uvt"] * TOLERANCIA) & (f["ganancia_anual_uvt"] <= techo_peq)

    f["grupo"] = "resto"
    f.loc[sin_ventas & ~cp & sobre_piso_gan, "grupo"] = "D. Patrón sin ventas, ganancia sobre piso de pequeña"
    f.loc[sin_ventas & cp & sobre_piso_gan, "grupo"] = "C. Cuenta propia sin ventas, ganancia sobre piso de pequeña (candidato)"
    f.loc[sin_ventas & cp & (f["tamano_ganancia_como_ventas"] == "pequeña"), "grupo"] = "B. Cuenta propia sin ventas, ganancia ya en rango de ventas de pequeña"
    f.loc[f["tamano_ventas"] == "pequeña", "grupo"] = "A. Pequeña empresa por ventas reales"
    return f


def resumen(f, meses, por):
    g = f[f["grupo"] != "resto"].groupby(por)
    return pd.DataFrame({
        "casos_muestra": g.size(),
        "personas_promedio_mes": (g["FEX_C18"].sum() / meses).round(),
    })


PERIODOS = {
    "2025 (ene-dic)": [f"2025-{m:02d}" for m in range(1, 13)],
    "2025 (ene-oct)": [f"2025-{m:02d}" for m in range(1, 11)],
    "2026 (ene-oct)": [f"2026-{m:02d}" for m in range(1, 11)],
}
NOMBRES_CORTOS = {
    "A": "A. Pequeña por ventas", "B": "B. Cuenta propia, ganancia en rango de ventas",
    "C": "C. Cuenta propia, ganancia de pequeña", "D": "D. Patrón sin ventas, ganancia de pequeña",
}


def main():
    u = pd.read_csv(SALIDA / "umbral_ganancia_pequena.csv")
    piso = u[u["actividad"] == "TOTAL SECTOR"].set_index("sector")["piso_ganancia_uvt_mediana"]
    meses = sorted({m for ms in PERIODOS.values() for m in ms})
    todo = clasificar(pd.concat([cargar_mes(m) for m in meses], ignore_index=True), piso)
    todo["fuente_ganancia_anual"] = todo["P550"].where(~todo["P550"].isin(NO_SABE)).notna().map(
        {True: "P550 (12 meses)", False: "P6750 (mes) x 12"})

    filas = {}
    for nombre, ms in PERIODOS.items():
        f = todo[todo["mes_encuesta"].isin(ms)]
        r = resumen(f, len(ms), ["grupo"])
        r.loc["Total autoempleados y dueños"] = [len(f), round(f["FEX_C18"].sum() / len(ms))]
        filas[nombre] = r
    comp = pd.concat(filas, axis=1)
    comp.to_csv(SALIDA / "comparacion_periodos.csv")
    print(comp.to_string(), "\n")

    base = todo[todo["mes_encuesta"].isin(PERIODOS["2025 (ene-dic)"])]
    print(resumen(base, 12, ["grupo", "posicion", "trabaja_solo"]).to_string(), "\n")
    print(resumen(base, 12, ["grupo", "fuente_ganancia_anual"]).to_string(), "\n")
    base[base["grupo"] != "resto"].to_csv(SALIDA / "base2025_pequena_y_candidatos.csv", index=False)
    resumen(base, 12, ["grupo", "posicion", "trabaja_solo", "sector_decreto_957"]).to_csv(
        SALIDA / "base2025_resumen_grupos.csv")
    return todo


if __name__ == "__main__":
    main()
