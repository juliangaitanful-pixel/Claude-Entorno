"""Filtra autoempleados (cuenta propia) y dueños de empresa (patrón o empleador)
de la GEIH y los clasifica por tamaño empresarial según el Decreto 957 de 2019 (UVT).

Uso (desde la raíz del repositorio):
    python3 investigacion/geih-pequena-empresa/scripts/filtrar.py
    python3 investigacion/geih-pequena-empresa/scripts/filtrar.py --margen 0.10

--margen: supuesto de margen de ganancia para estimar los ingresos anuales a partir de la
ganancia neta (ingresos ≈ ganancia / margen). Por defecto 1.0, es decir, se compara la
ganancia directamente con los rangos de UVT (criterio más estricto, ver README).
"""
import argparse
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
DATOS = BASE / "datos" / "geih-2026-10"
SALIDA = BASE / "resultados"

UVT_2026 = 52_374  # Resolución DIAN 000238 de 2025

# Decreto 957 de 2019 (art. 2.2.1.13.2.2 del Decreto 1074 de 2015): ingresos anuales por
# actividades ordinarias, en UVT. Límites superiores de micro, pequeña y mediana.
RANGOS_UVT = {
    "manufactura": (23_563, 204_995, 1_736_565),
    "servicios": (32_988, 131_951, 483_034),
    "comercio": (44_769, 431_196, 2_160_692),
}

POSICION = {4: "Trabajador por cuenta propia", 5: "Patrón o empleador"}
PERSONAS = {
    1: "Trabaja solo", 2: "2 a 3", 3: "4 a 5", 4: "6 a 10", 5: "11 a 19",
    6: "20 a 30", 7: "31 a 50", 8: "51 a 100", 9: "101 a 200", 10: "201 o más",
}
NO_SABE = {98, 99}


def sector(rama2d):
    """Sector del Decreto 957 según la división CIIU Rev. 4 (2 dígitos).

    Comercio: sección G (45-47). Servicios: secciones H a U (49-99).
    Secciones A-F (agro, minas, manufactura, energía, agua, construcción): rangos de
    manufactura, por la regla de la Resolución conjunta 2225 de 2019 para actividades sin
    correspondencia exclusiva con servicios o comercio. Aproximación por sección; el anexo
    oficial asigna clase por clase (4 dígitos).
    """
    if pd.isna(rama2d):
        return None
    r = int(rama2d)
    if 45 <= r <= 47:
        return "comercio"
    if r >= 49:
        return "servicios"
    return "manufactura"


def tamano(ingreso_anual, sect):
    if pd.isna(ingreso_anual) or sect is None:
        return "sin dato"
    micro, peq, med = (u * UVT_2026 for u in RANGOS_UVT[sect])
    if ingreso_anual <= micro:
        return "micro"
    if ingreso_anual <= peq:
        return "pequeña"
    if ingreso_anual <= med:
        return "mediana"
    return "grande"


def tamano_por_personas(p3069):
    # Criterio anterior (Ley 905 de 2004): micro hasta 10, pequeña 11-50, mediana 51-200.
    if pd.isna(p3069):
        return "sin dato"
    p = int(p3069)
    return "micro" if p <= 4 else "pequeña" if p <= 7 else "mediana" if p <= 9 else "grande"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--margen", type=float, default=1.0)
    args = ap.parse_args()

    oc = pd.read_csv(DATOS / "ocupados.csv", sep=";", low_memory=False)
    ca = pd.read_csv(
        DATOS / "caracteristicas_generales_seguridad_social_en_salud_y_educacion.csv",
        sep=";", low_memory=False,
        usecols=["DIRECTORIO", "SECUENCIA_P", "ORDEN", "P3271", "P6040", "P3042"],
    )

    # Filtro 1: autoempleados (cuenta propia) y dueños (patrón o empleador).
    f = oc[oc["P6430"].isin(POSICION)].copy()
    f = f.merge(ca, on=["DIRECTORIO", "SECUENCIA_P", "ORDEN"], how="left")

    # Ganancia neta anual: P550 (últimos 12 meses); si falta, P6750 mensualizada x 12.
    p550 = f["P550"].where(~f["P550"].isin(NO_SABE))
    p6750 = f["P6750"].where(~f["P6750"].isin(NO_SABE))
    meses = f["P6760"].fillna(1).clip(lower=1)
    f["ganancia_mensual"] = p6750 / meses
    f["ganancia_anual"] = p550.fillna(f["ganancia_mensual"] * 12)
    f["ganancia_anual_uvt"] = f["ganancia_anual"] / UVT_2026
    f["ingreso_anual_estimado"] = f["ganancia_anual"] / args.margen

    # Ventas reales: solo se preguntan a quien "tiene un negocio" (P6765 = 7).
    # P3057: ventas o ingresos totales del mes pasado (negocios no agropecuarios), x 12.
    # P3059: ventas de los últimos 12 meses (agropecuarios y mineros).
    p3057 = f["P3057"].where(~f["P3057"].isin(NO_SABE))
    p3059 = f["P3059"].where(~f["P3059"].isin(NO_SABE))
    f["ventas_anuales"] = (p3057 * 12).fillna(p3059)
    f["ventas_anuales_uvt"] = f["ventas_anuales"] / UVT_2026
    costos_mes = f[["P3058S1", "P3058S2", "P3058S3", "P3058S4", "P3058S5"]].where(lambda d: ~d.isin(NO_SABE)).sum(axis=1, min_count=1)
    costos_ano = f[[f"P3062S{i}" for i in range(1, 10)]].where(lambda d: ~d.isin(NO_SABE)).sum(axis=1, min_count=1)
    f["costos_anuales"] = (costos_mes * 12).where(p3057.notna(), costos_ano)
    f["margen_observado"] = (f["ventas_anuales"] - f["costos_anuales"]) / f["ventas_anuales"].where(f["ventas_anuales"] > 0)

    f["posicion"] = f["P6430"].map(POSICION)
    f["personas_empresa"] = f["P3069"].map(PERSONAS)
    f["sector_decreto_957"] = f["RAMA2D_R4"].map(sector)
    f["tamano_uvt"] = [tamano(i, s) for i, s in zip(f["ingreso_anual_estimado"], f["sector_decreto_957"])]
    f["tamano_personas"] = f["P3069"].map(tamano_por_personas)
    f["tamano_ventas"] = [tamano(v, s) for v, s in zip(f["ventas_anuales"], f["sector_decreto_957"])]

    # Para quien no reporta ventas: piso de GANANCIA de pequeña empresa, calculado con la EAM,
    # la EAS y la EAC 2024 (scripts/umbral_ganancia.py): piso de ventas x margen mediano de las
    # pequeñas formales del sector. Es una señal de "candidato", no una clasificación.
    umbral = SALIDA / "umbral_ganancia_pequena.csv"
    if umbral.exists():
        u = pd.read_csv(umbral)
        piso = u[u["actividad"] == "TOTAL SECTOR"].set_index("sector")["piso_ganancia_uvt_mediana"]
        f["piso_ganancia_pequena_uvt"] = f["sector_decreto_957"].map(piso)
        f["candidato_pequena_por_ganancia"] = (
            f["ventas_anuales"].isna() & (f["ganancia_anual_uvt"] >= f["piso_ganancia_pequena_uvt"])
        )

    cols = [
        "DIRECTORIO", "SECUENCIA_P", "ORDEN", "HOGAR", "MES", "DPTO", "AREA", "CLASE", "FEX_C18",
        "P3271", "P6040", "P3042", "P6430", "posicion", "RAMA2D_R4", "RAMA4D_R4",
        "sector_decreto_957", "P3069", "personas_empresa", "P6765", "P6880", "P3045S1",
        "P3045S2", "P3046", "P3067", "P3562", "P6775", "P1800", "P1801S1", "P1801S2", "P1801S3", "P3056", "P3057",
        "P3058S1", "P3058S2", "P3058S3", "P3058S4", "P3058S5", "P3059", "P6750", "P6760", "P550", "INGLABO", "ganancia_mensual",
        "ganancia_anual", "ganancia_anual_uvt", "ingreso_anual_estimado", "ventas_anuales", "ventas_anuales_uvt", "costos_anuales",
        "margen_observado", "tamano_ventas", "piso_ganancia_pequena_uvt", "candidato_pequena_por_ganancia", "tamano_uvt",
        "tamano_personas",
    ]
    f = f[[c for c in cols if c in f.columns]]

    SALIDA.mkdir(exist_ok=True)
    sufijo = "" if args.margen == 1.0 else f"_margen{int(args.margen * 100)}"
    f.to_csv(SALIDA / "autoempleados_y_duenos.csv", index=False)
    peq = f[f["tamano_uvt"] == "pequeña"]
    if args.margen != 1.0:
        peq.to_csv(SALIDA / f"pequena_empresa_uvt{sufijo}.csv", index=False)
    f[f["tamano_ventas"] == "pequeña"].to_csv(SALIDA / "pequena_empresa_ventas.csv", index=False)
    f[f["tamano_personas"] == "pequeña"].to_csv(SALIDA / "pequena_empresa_personas.csv", index=False)

    def resumen(col):
        g = f.groupby(["posicion", col])
        return pd.DataFrame({"casos_muestra": g.size(), "personas_expandidas": g["FEX_C18"].sum().round()})

    print(f"Margen supuesto: {args.margen:.0%} | UVT 2026: ${UVT_2026:,}")
    print(f"Autoempleados y dueños: {len(f):,} casos ({f['FEX_C18'].sum():,.0f} personas expandidas)")
    print("\nTamaño por VENTAS reales (P3057/P3059, solo quien tiene negocio):\n", resumen("tamano_ventas").to_string())
    print("\nTamaño por ingresos (UVT, Decreto 957):\n", resumen("tamano_uvt").to_string())
    print("\nTamaño por personas (criterio Ley 905):\n", resumen("tamano_personas").to_string())
    if "candidato_pequena_por_ganancia" in f:
        c = f[f["candidato_pequena_por_ganancia"]]
        c.to_csv(SALIDA / "candidatos_pequena_por_ganancia.csv", index=False)
        print(f"\nSin dato de ventas, con ganancia sobre el piso de pequeña: {len(c)} casos "
              f"({c['FEX_C18'].sum():,.0f} personas expandidas)")


if __name__ == "__main__":
    main()
