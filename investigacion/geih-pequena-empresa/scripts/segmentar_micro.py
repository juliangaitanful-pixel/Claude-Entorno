"""Universo de la MICROempresa en la GEIH 2025 (enero a diciembre, promedio mensual), con la misma
lógica que la pequeña (segmentar_pequena.py) pero del lado de abajo del Decreto 957:

  - Grupo A: patrones o cuentapropistas (P6430 = 4 o 5) con ventas anuales (P3057 x 12, o P3059)
    mayores que cero y por debajo del tope de microempresa de su sector (RAMA2D_R4), en UVT.
  - Grupo C: cuentapropistas (P6430 = 4) sin dato de ventas, con ganancia anual (P550, o
    P6750 / P6760 x 12) mayor que cero y por debajo del piso de ganancia de una pequeña formal,
    y que deciden ellos su horario y su precio (P3047 y P3049 = 1 o 2).

Se usa la misma tolerancia por redondeo (analisis_anual.TOLERANCIA): quien queda hasta 5 % por debajo
del piso de pequeña se cuenta como pequeña, no como micro, así que los dos universos no se cruzan.

Salida: resultados/micro_2025_personas.csv (mismas columnas que segmentos_pequena_2025_personas.csv)
"""
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analisis_anual as aa  # noqa: E402
from segmentar_pequena import MESES, segmento  # noqa: E402

warnings.filterwarnings("ignore")


def main():
    u = pd.read_csv(aa.SALIDA / "umbral_ganancia_pequena.csv")
    piso = u[u["actividad"] == "TOTAL SECTOR"].set_index("sector")["piso_ganancia_uvt_mediana"]
    t = aa.clasificar(pd.concat([aa.cargar_mes(m) for m in MESES], ignore_index=True), piso)
    t["w"] = t["FEX_C18"] / len(MESES)
    autonomo = t["P3047"].isin([1, 2]) & t["P3049"].isin([1, 2])
    sin_ventas = t["ventas_anuales"].isna()
    a = (t["tamano_ventas"] == "micro") & (t["ventas_anuales"] > 0)
    c = (sin_ventas & (t["P6430"] == 4) & autonomo & (t["ganancia_anual"] > 0)
         & (t["ganancia_anual_uvt"] < t["piso_ganancia_pequena_uvt"] * aa.TOLERANCIA))
    t.loc[a, "grupo"] = "A. Microempresa por ventas reales"
    t.loc[c & ~a, "grupo"] = "C. Cuenta propia sin ventas, ganancia de microempresa"
    s = t[a | c].copy()
    s["segmento"] = s.apply(segmento, axis=1)
    s["nivel1"] = np.where(s["segmento"].str[0].isin(list("12345")), "Empresa con empleados", "Unipersonal")
    r = s.groupby("grupo").agg(casos=("w", "size"), personas_mes=("w", "sum")).round(0)
    r.loc["TOTAL"] = [len(s), round(s["w"].sum())]
    print(r.to_string())
    cols = ["mes_encuesta", "DIRECTORIO", "SECUENCIA_P", "ORDEN", "FEX_C18", "segmento", "nivel1", "grupo",
            "posicion", "sector_decreto_957", "RAMA2D_R4", "RAMA4D_R4", "OFICIO_C8", "P6765", "P6880", "P3069",
            "P1801S1", "P3067", "P6775", "P6920", "P3042", "P3271", "P6040", "CLASE", "DPTO", "P1879", "P3047",
            "P3048", "P3049", "P6426", "P6800", "ventas_anuales", "ventas_anuales_uvt", "ganancia_anual",
            "ganancia_anual_uvt"]
    s[[c for c in cols if c in s]].to_csv(aa.SALIDA / "micro_2025_personas.csv", index=False)


if __name__ == "__main__":
    main()
