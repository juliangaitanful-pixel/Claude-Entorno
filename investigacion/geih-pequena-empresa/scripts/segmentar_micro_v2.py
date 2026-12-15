"""Versión 2 de la microempresa: siete segmentos por reglas, según dónde trabaja la persona (P6880).

Por qué: los seis grupos naturales de la micro (fichas-micro/) se armaron por parecido en 30 preguntas,
pero en la micro ocho de esas preguntas casi no varían (renta, pensión, empleados, crédito...) y el
programa terminó juntando a la gente por su hogar y su vivienda, no por su trabajo. El resultado eran
grupos donde caben el albañil y la peluquera. Aquí cada persona cae en un solo segmento según una
respuesta suya, así que son excluyentes y cubren a todos (MECE):

  P6880 ¿Dónde realiza principalmente su trabajo?
    1 En esta vivienda                         -> Trabaja en su casa
    8 Campo, área rural, mar o río; 10 mina    -> En el campo
    7 Local fijo, oficina, fábrica; 3 kiosco   -> En un local o kiosco
    6 En la calle; 5 puerta a puerta; 11 otro  -> En la calle o de puerta en puerta
    4 En un vehículo                           -> En un vehículo
    2 En otras viviendas; 9 en una obra        -> se parte en dos con la actividad (RAMA2D_R4):
        obra, o construcción (divisiones 41, 42, 43)  -> Construcción, donde el cliente
        lo demás (aseo, cuidado, belleza, oficios)     -> Servicios en casas de otros

El número de cada segmento va de mayor a menor tamaño. Salida: resultados/micro_v2_personas.csv (mismo
formato que micro_personas.csv, para que los demás scripts corran con PREFIJO=micro_v2).
"""
import numpy as np
import pandas as pd

from agrupar_pequena import SALIDA

REGLAS = {
    "Trabaja en su casa": lambda d: d.P6880 == 1,
    "En el campo": lambda d: d.P6880.isin([8, 10]),
    "En un local o kiosco": lambda d: d.P6880.isin([7, 3]),
    "En la calle o de puerta en puerta": lambda d: d.P6880.isin([6, 5, 11]),
    "En un vehículo": lambda d: d.P6880 == 4,
    "Construcción, donde el cliente": lambda d: (d.P6880 == 9) | ((d.P6880 == 2) & d.RAMA2D_R4.isin([41, 42, 43])),
    "Servicios en casas de otros": lambda d: (d.P6880 == 2) & ~d.RAMA2D_R4.isin([41, 42, 43]),
}


def main():
    d = pd.read_csv(SALIDA / "micro_2025_personas.csv", usecols=["mes_encuesta", "DIRECTORIO", "SECUENCIA_P", "ORDEN", "FEX_C18", "P6880", "RAMA2D_R4"])
    d["w"] = d["FEX_C18"] / 12
    m = pd.DataFrame({k: f(d) for k, f in REGLAS.items()})
    assert (m.sum(axis=1) == 1).all(), "cada persona debe caer en un solo segmento"
    orden = sorted(REGLAS, key=lambda k: -d.loc[m[k], "w"].sum())
    d["grupo_natural"] = np.select([m[k] for k in orden], range(1, len(orden) + 1))

    filas = []
    for g, s in d.groupby("grupo_natural"):
        y = s.groupby(["mes_encuesta", "DIRECTORIO"])["w"].sum()
        filas.append({"segmento": g, "nombre": orden[g - 1], "casos": len(s), "personas_mes": round(s["w"].sum()),
                      "pct": round(s["w"].sum() / d["w"].sum() * 100, 1), "cv_%": round(np.sqrt((y ** 2).sum()) / s["w"].sum() * 100, 1)})
    print(pd.DataFrame(filas).to_string(index=False))

    base = pd.read_csv(SALIDA / "micro_personas.csv")
    assert (base[["mes_encuesta", "DIRECTORIO", "ORDEN"]].to_numpy() == d[["mes_encuesta", "DIRECTORIO", "ORDEN"]].to_numpy()).all()
    base["grupo_natural"] = d["grupo_natural"].to_numpy()
    base.to_csv(SALIDA / "micro_v2_personas.csv", index=False)


if __name__ == "__main__":
    main()
