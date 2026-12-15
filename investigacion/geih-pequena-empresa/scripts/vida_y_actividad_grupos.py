"""Por grupo natural: actividad (CIIU 4 dígitos), oficio (CIUO 4 dígitos), área metropolitana,
personas en el sitio de trabajo (P3069), segundo trabajo (P7040, P7050) y trabajo no pagado
del módulo de otras formas de trabajo (P3076-P3082 en su hogar, P3093, P3098, P3099)."""
import sys
import os
from pathlib import Path

import numpy as np
import pandas as pd

# PREFIJO=segmentos_v2 en el entorno genera la versión 2 (3 segmentos por reglas) sin tocar la 1.
PREFIJO = os.environ.get("PREFIJO", "grupos_naturales")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agrupar_pequena import CRUDO, LLAVE_P, SALIDA  # noqa: E402

NO_PAGO = {"Cocinar en su hogar (P3076S1)": "P3076S1", "Lavar o planchar ropa (P3077S1)": "P3077S1",
           "Limpiar la casa (P3078S1)": "P3078S1", "Cuidar niños menores de 5 (P3079S1)": "P3079S1",
           "Cuidar enfermos o adultos mayores (P3081S1)": "P3081S1", "Ayudar con tareas escolares (P3082S1)": "P3082S1",
           "Construir o ampliar su vivienda (P3093)": "P3093", "Trabajo comunitario (P3098)": "P3098",
           "Voluntariado (P3099)": "P3099"}


def base():
    p = pd.read_csv(SALIDA / os.environ.get("UNIVERSO", "segmentos_pequena_2025_personas.csv"))
    p["grupo"] = pd.read_csv(SALIDA / f"{PREFIJO}_personas.csv")["grupo_natural"].values
    p["w"] = p["FEX_C18"] / 12
    ex = []
    for mes in p["mes_encuesta"].unique():
        oc = pd.read_csv(CRUDO / mes / "ocupados.csv", sep=";", usecols=lambda c: c in LLAVE_P + ["AREA", "CLASE", "P7040", "P7050"]).rename(columns={"CLASE": "CLASE_viv"})
        of = pd.read_csv(CRUDO / mes / "otras_formas.csv", sep=";", low_memory=False)
        cols = [c for c in of if c.startswith(tuple(v[:5] for v in NO_PAGO.values()))]
        x = p[p["mes_encuesta"] == mes][LLAVE_P + ["mes_encuesta"]]
        ex.append(x.merge(oc, on=LLAVE_P, how="left").merge(of[LLAVE_P + cols], on=LLAVE_P, how="left"))
    return p.merge(pd.concat(ex), on=LLAVE_P + ["mes_encuesta"], how="left")


def main():
    d = base()
    # AREA solo trae las 23 ciudades con su área metropolitana y otras 9 capitales (diccionario DANE); vacío = otro
    # municipio. CLASE dice si la vivienda está en la cabecera (1) o en el resto: centros poblados y rural disperso (2).
    d["donde_vive"] = d["AREA"].where(d["AREA"].notna(), np.where(d["CLASE_viv"] == 2, 2, 1))
    filas = []
    for g, x in list(d.groupby("grupo")) + [("Total", d)]:
        W = x["w"].sum()
        for var, col in [("Actividad CIIU 4 dígitos", "RAMA4D_R4"), ("Oficio CIUO 4 dígitos", "OFICIO_C8"),
                         ("Dónde vive (AREA y CLASE)", "donde_vive"),
                         ("Personas en el sitio de trabajo (P3069)", "P3069"), ("Tiene segundo trabajo (P7040)", "P7040"),
                         ("Posición en el segundo trabajo (P7050)", "P7050")]:
            t = x.groupby(x[col].fillna(0)).agg(casos=("w", "size"), personas_mes=("w", "sum"))
            t["pct_grupo"] = t["personas_mes"] / W * 100
            for cat, r in t.sort_values("personas_mes", ascending=False).head(20).iterrows():
                filas.append({"grupo": g, "variable": var, "categoria": int(cat), "casos": int(r.casos),
                              "personas_mes": round(r.personas_mes), "pct_grupo": round(r.pct_grupo, 1)})
        for nombre, col in NO_PAGO.items():
            s = x[col] == 1
            horas = x[col + "A1"].fillna(0) * x[col + "A2"].fillna(0) if col + "A1" in x else None
            filas.append({"grupo": g, "variable": "Trabajo no pagado", "categoria": nombre, "casos": int(s.sum()),
                          "personas_mes": round(x.loc[s, "w"].sum()), "pct_grupo": round(x.loc[s, "w"].sum() / W * 100, 1),
                          "horas_semana_promedio": round(np.average(horas[s], weights=x.loc[s, "w"]), 1) if horas is not None and s.any() else np.nan})
    out = pd.DataFrame(filas)
    out.to_csv(SALIDA / f"{PREFIJO}_actividad_y_vida.csv", index=False)
    print(out[(out.grupo.astype(str).isin(["1", "Total"])) & (out.variable == "Trabajo no pagado")].to_string(index=False))


if __name__ == "__main__":
    main()
