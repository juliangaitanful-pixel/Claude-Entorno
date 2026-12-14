"""Análisis de un año completo de la GEIH: noviembre de 2025 a octubre de 2026 (12 meses), más una
comparación de octubre de 2025 contra octubre de 2026.

Grupos (excluyentes):
  A. Pequeña empresa por VENTAS reales (P3057 x 12 o P3059), dentro del rango del Decreto 957.
  B. Cuentapropistas SIN dato de ventas cuya ganancia neta anual YA alcanza el piso de ventas de
     pequeña empresa. Es el criterio estricto: para un independiente que trabaja solo, con pocos
     costos (honorarios, oficio), la ganancia es casi igual a lo que factura.
  C. Cuentapropistas SIN dato de ventas cuya ganancia supera el piso de GANANCIA de una pequeña
     formal (piso de ventas x margen mediano de las pequeñas en la EAM, EAS y EAC 2024), sin
     llegar al criterio B. Son candidatos, no pequeñas confirmadas.
  D. Patrones SIN dato de ventas con ganancia sobre ese mismo piso de ganancia (referencia).

Personas expandidas: promedio mensual del año (FEX_C18 / 12).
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
ANIO = ["2025-11", "2025-12"] + [f"2026-{m:02d}" for m in range(1, 11)]
COLS_CA = ["DIRECTORIO", "SECUENCIA_P", "ORDEN", "P3271", "P6040", "P3042"]


def cargar_mes(mes):
    d = CRUDO / mes
    oc = pd.read_csv(d / "ocupados.csv", sep=";", low_memory=False)
    ca = pd.read_csv(d / "caracteristicas.csv", sep=";", low_memory=False, usecols=lambda c: c in COLS_CA)
    f = oc[oc["P6430"].isin(POSICION)].merge(ca, on=["DIRECTORIO", "SECUENCIA_P", "ORDEN"], how="left")
    f["mes_encuesta"] = mes
    uvt = UVT[int(mes[:4])]

    def limpio(c):
        return f[c].where(~f[c].isin(NO_SABE)) if c in f else pd.Series(float("nan"), index=f.index)

    gan_mes = limpio("P6750") / f["P6760"].fillna(1).clip(lower=1)
    f["ganancia_anual"] = limpio("P550").fillna(gan_mes * 12)
    f["ventas_anuales"] = (limpio("P3057") * 12).fillna(limpio("P3059"))
    f["ganancia_anual_uvt"] = f["ganancia_anual"] / uvt
    f["ventas_anuales_uvt"] = f["ventas_anuales"] / uvt
    return f


def tamano_uvt(v, sect):
    if pd.isna(v) or sect is None:
        return "sin dato"
    micro, peq, med = RANGOS_UVT[sect]
    return "micro" if v <= micro else "pequeña" if v <= peq else "mediana" if v <= med else "grande"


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
    sobre_piso_gan = (f["ganancia_anual_uvt"] >= f["piso_ganancia_pequena_uvt"]) & (f["ganancia_anual_uvt"] <= techo_peq)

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


def main():
    u = pd.read_csv(SALIDA / "umbral_ganancia_pequena.csv")
    piso = u[u["actividad"] == "TOTAL SECTOR"].set_index("sector")["piso_ganancia_uvt_mediana"]

    anio = clasificar(pd.concat([cargar_mes(m) for m in ANIO], ignore_index=True), piso)
    print(f"Autoempleados y dueños, nov-2025 a oct-2026: {len(anio):,} casos, "
          f"{anio['FEX_C18'].sum() / 12:,.0f} personas en promedio al mes\n")
    print(resumen(anio, 12, ["grupo"]).to_string(), "\n")
    print(resumen(anio, 12, ["grupo", "posicion", "trabaja_solo"]).to_string(), "\n")
    print(resumen(anio, 12, ["grupo", "sector_decreto_957"]).to_string(), "\n")

    sel = anio[anio["grupo"] != "resto"]
    sel.to_csv(SALIDA / "anual_pequena_y_candidatos.csv", index=False)
    resumen(anio, 12, ["grupo", "posicion", "trabaja_solo", "sector_decreto_957"]).to_csv(
        SALIDA / "anual_resumen_grupos.csv")

    # Octubre contra octubre: ¿desaparecieron pequeñas empresas?
    oct25 = clasificar(cargar_mes("2025-10"), piso)
    oct26 = anio[anio["mes_encuesta"] == "2026-10"]
    comp = pd.concat({"oct-2025": resumen(oct25, 1, ["grupo"]), "oct-2026": resumen(oct26, 1, ["grupo"])}, axis=1)
    comp.to_csv(SALIDA / "comparacion_octubre_2025_2026.csv")
    print("Octubre 2025 vs octubre 2026:\n", comp.to_string())


if __name__ == "__main__":
    main()
