"""Margen de ganancia (ganancia / ventas) por grupo natural, solo con casos que reportan ambas."""
import os
from pathlib import Path

import numpy as np
import pandas as pd

# PREFIJO=segmentos_v2 en el entorno genera la versión 2 (3 segmentos por reglas) sin tocar la 1.
PREFIJO = os.environ.get("PREFIJO", "grupos_naturales")

SALIDA = Path(__file__).resolve().parents[1] / "resultados"


def pctl(x, w, q):
    o = np.argsort(x)
    acum = np.cumsum(w[o])
    return x[o][np.searchsorted(acum, q * acum[-1])]


p = pd.read_csv(SALIDA / os.environ.get("UNIVERSO", "segmentos_pequena_2025_personas.csv"))
p["grupo"] = pd.read_csv(SALIDA / f"{PREFIJO}_personas.csv")["grupo_natural"].values
p["w"] = p["FEX_C18"] / 12
p["margen"] = p["ganancia_anual"] / p["ventas_anuales"] * 100
filas = []
for g, x in [(k, v) for k, v in p.groupby("grupo")] + [("Total", p)]:
    x = x[x["margen"].notna() & (x["ventas_anuales"] > 0)]
    m, w = x["margen"].to_numpy(), x["w"].to_numpy()
    filas.append({"grupo": g, "casos_con_ambas": len(x), "margen_min": m.min(), "margen_p10": pctl(m, w, .1),
                  "margen_p25": pctl(m, w, .25), "margen_mediana": pctl(m, w, .5),
                  "margen_p75": pctl(m, w, .75), "margen_p90": pctl(m, w, .9), "margen_max": m.max(),
                  "casos_margen_menor_5": int((m < 5).sum()), "casos_margen_mayor_50": int((m > 50).sum())})
r = pd.DataFrame(filas).round(1)
r.to_csv(SALIDA / f"{PREFIJO}_margen.csv", index=False)
print(r.to_string(index=False))
x = p[(p.grupo == 1) & p.margen.notna()]
print(x.groupby("segmento").apply(lambda s: pd.Series({"casos": len(s), "mediana": pctl(s.margen.values, s.w.values, .5)})).round(1))
print(x.sort_values("margen")[["RAMA4D_R4", "P1801S1", "ventas_anuales", "ganancia_anual", "margen", "w"]].head(6).round(1).to_string())
