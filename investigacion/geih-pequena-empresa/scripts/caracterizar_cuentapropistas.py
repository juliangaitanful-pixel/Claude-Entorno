"""Caracteriza a los cuentapropistas con ganancia de pequeña empresa (grupo C de analisis_anual.py)
frente al resto de cuentapropistas, con enero de 2025 a octubre de 2026 juntos (22 meses).

Salida: resultados/caracterizacion_cuentapropistas_C.csv (% de personas expandidas por variable).
"""
import sys
import warnings
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analisis_anual as aa  # noqa: E402

warnings.filterwarnings("ignore")

ETIQUETAS = {
    "P6765": {1: "Honorarios o prestación de servicios", 2: "Por obra", 3: "A destajo", 4: "Por comisión",
              5: "Venta por catálogo", 6: "En su oficio", 7: "Tiene un negocio", 8: "Otro"},
    "P6880": {1: "En su vivienda", 2: "En otras viviendas", 3: "Kiosco", 4: "Vehículo", 5: "Puerta a puerta",
              6: "Calle", 7: "Local fijo u oficina", 8: "Campo", 9: "Obra en construcción", 10: "Mina", 11: "Otro"},
    "P3069": {1: "Trabaja solo", 2: "2 a 3", 3: "4 a 5", 4: "6 a 10", 5: "11 a 19", 6: "20 a 30", 7: "31 a 50",
              8: "51 a 100", 9: "101 a 200", 10: "201 o más"},
    "P3047": {1: "Usted", 2: "Usted y sus socios", 3: "Quien lo contrató", 4: "Su cliente o proveedor principal"},
    "P3048": {1: "Usted", 2: "Usted y sus socios", 3: "Quien lo contrató", 4: "Su cliente o proveedor principal"},
    "P3049": {1: "Usted", 2: "Usted y sus socios", 3: "Quien lo contrató", 4: "Su cliente o proveedor principal"},
    "autonomia": {},
    "P1879": {1: "No encontró trabajo como asalariado", 2: "Por despido", 3: "Más independencia",
              4: "Horario más flexible", 5: "Muy joven o muy viejo", 6: "Empezó su empresa o negocio",
              7: "Negocio familiar", 8: "Mejores ingresos", 9: "Otra"},
    "P6920": {1: "Cotiza a pensión", 2: "No cotiza", 3: "Pensionado"},
    "P1800": {1: "Tiene ayudantes o empleados", 2: "No tiene"},
    "oficio_2d": {"22": "Profesionales de la salud", "21": "Ciencias e ingeniería", "23": "Docentes",
                  "24": "Negocios y administración", "25": "Tecnologías de la información",
                  "26": "Derecho, ciencias sociales y cultura", "12": "Directores administrativos",
                  "13": "Directores de producción", "14": "Gerentes de comercio y hoteles",
                  "31": "Técnicos de ciencias e ingeniería", "32": "Técnicos de salud", "33": "Técnicos de negocios",
                  "34": "Técnicos jurídicos y culturales", "52": "Vendedores", "83": "Conductores"},
}


def main():
    u = pd.read_csv(aa.SALIDA / "umbral_ganancia_pequena.csv")
    piso = u[u["actividad"] == "TOTAL SECTOR"].set_index("sector")["piso_ganancia_uvt_mediana"]
    meses = [f"2025-{m:02d}" for m in range(1, 13)] + [f"2026-{m:02d}" for m in range(1, 11)]
    t = aa.clasificar(pd.concat([aa.cargar_mes(m) for m in meses], ignore_index=True), piso)
    cp = t[t["P6430"] == 4].copy()
    cp["oficio_2d"] = cp["OFICIO_C8"].dropna().astype(int).astype(str).str.zfill(4).str[:2]
    # Autonomía (criterios de la OIT para el "contratista dependiente"): si quien lo contrató o su
    # cliente principal decide el horario o el precio, es dependiente; si decide él, es autónomo.
    dep = cp["P3047"].isin([3, 4]) | cp["P3049"].isin([3, 4])
    aut = cp["P3047"].isin([1, 2]) & cp["P3049"].isin([1, 2])
    cp["autonomia"] = "Sin dato"
    cp.loc[aut, "autonomia"] = "Autónomo: decide horario y precio"
    cp.loc[dep, "autonomia"] = "Dependiente: el contratante o cliente principal decide horario o precio"
    cp["segmento"] = cp["grupo"].str.startswith("C").map({True: "C. Ganancia de pequeña", False: "Resto cuenta propia"})
    cp.loc[cp["segmento"].str.startswith("C") & cp["trabaja_solo"], "segmento"] = "C. Ganancia de pequeña, trabaja solo"

    filas = []
    for var in ["autonomia", "P3047", "P3049", "P3048", "P1879", "P6765", "P6880", "P3069", "P6920", "P1800", "oficio_2d", "RAMA2D_R4"]:
        tab = cp.groupby(["segmento", var])["FEX_C18"].sum().unstack(0).fillna(0)
        tab = (tab / tab.sum() * 100).round(1)
        tab.index = [f"{i} {ETIQUETAS.get(var, {}).get(i, '')}".strip() for i in tab.index]
        tab.insert(0, "variable", var)
        filas.append(tab)
    out = pd.concat(filas)
    out.index.name = "categoria"
    out.to_csv(aa.SALIDA / "caracterizacion_cuentapropistas_C.csv")
    print(out.to_string())


if __name__ == "__main__":
    main()
