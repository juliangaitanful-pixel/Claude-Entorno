"""Versión 2 de los segmentos: tres segmentos por reglas explícitas, en vez de seis grupos naturales.

Por qué: con 192 entrevistados, los seis grupos naturales tienen un margen de error (coeficiente de
variación) de 24 % a 42 % en su tamaño. Con k-medoides, incluso 2 o 3 grupos quedan en 18-28 % y
sus fronteras no se pueden explicar con una regla. Aquí cada persona cae en un solo segmento según
dos preguntas de la encuesta, así que son excluyentes y cubren a todos (MECE):

  1. Con empleados, en industria, construcción o agro (sector del Decreto 957 = manufactura)
  2. Con empleados, en comercio o servicios
  3. Trabaja solo, sin empleados (cualquier sector)

"Con empleados" y "trabaja solo" vienen de segmentar_pequena.py (nivel1). Margen de error:
aproximación con los hogares de cada mes como conglomerados (igual que fichas_html.precision).

Salida: resultados/segmentos_v2_personas.csv (mismo formato que grupos_naturales_personas.csv, para
que los demás scripts corran con PREFIJO=segmentos_v2).
"""
import numpy as np
import pandas as pd

from agrupar_pequena import SALIDA, armar_base

NOMBRES = {1: "Con empleados, en industria, construcción o agro",
           2: "Con empleados, en comercio o servicios",
           3: "Trabaja solo, sin empleados"}


def main():
    d = armar_base()
    d["w"] = d["FEX_C18"] / 12
    solo = d["nivel1"] == "Unipersonal"
    industria = d["sector_decreto_957"] == "manufactura"
    d["grupo_natural"] = np.select([~solo & industria, ~solo & ~industria, solo], [1, 2, 3])
    assert (d["grupo_natural"] > 0).all()

    filas = []
    for g, s in d.groupby("grupo_natural"):
        y = s.groupby(["mes_encuesta", "DIRECTORIO"])["w"].sum()
        cv = np.sqrt((y ** 2).sum()) / s["w"].sum() * 100
        filas.append({"segmento": g, "nombre": NOMBRES[g], "casos": len(s), "personas_mes": round(s["w"].sum()), "cv_%": round(cv, 1)})
    print(pd.DataFrame(filas).to_string(index=False))

    base = pd.read_csv(SALIDA / "grupos_naturales_personas.csv")
    llave = ["mes_encuesta", "DIRECTORIO", "SECUENCIA_P", "ORDEN"]
    nuevo = base.drop(columns="grupo_natural").merge(d[llave + ["grupo_natural"]], on=llave, how="left", validate="1:1")
    assert len(nuevo) == len(base) and nuevo["grupo_natural"].notna().all()
    nuevo.to_csv(SALIDA / "segmentos_v2_personas.csv", index=False)


if __name__ == "__main__":
    main()
