"""Para cada grupo natural: cada variable de la agrupación (ordenada por cuánto pesa en separar
el grupo del resto) y sus 5 categorías más comunes, con % del grupo, casos y % en el total."""
import sys
import os
from pathlib import Path

import numpy as np
import pandas as pd

# PREFIJO=segmentos_v2 en el entorno genera la versión 2 (3 segmentos por reglas) sin tocar la 1.
PREFIJO = os.environ.get("PREFIJO", "grupos_naturales")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agrupar_pequena import SALIDA, armar_base  # noqa: E402

BASE = Path(__file__).resolve().parents[1]
CIIU2 = {1: "Agricultura y ganadería", 2: "Silvicultura", 3: "Pesca", 8: "Otras minas y canteras",
         7: "Minerales metalíferos", 38: "Recolección y tratamiento de desechos", 50: "Transporte acuático", 53: "Correo y mensajería",
         10: "Alimentos", 11: "Bebidas", 13: "Textiles", 14: "Confección de prendas", 15: "Cuero y calzado",
         16: "Madera", 17: "Papel", 18: "Impresión", 20: "Químicos", 22: "Caucho y plástico",
         23: "Minerales no metálicos", 25: "Productos metálicos", 28: "Maquinaria", 31: "Muebles",
         32: "Otras manufacturas", 33: "Reparación de maquinaria", 41: "Construcción de edificios",
         42: "Obras de ingeniería civil", 43: "Obras especializadas", 45: "Comercio y reparación de vehículos",
         46: "Comercio al por mayor", 47: "Comercio al por menor", 49: "Transporte terrestre",
         52: "Almacenamiento", 55: "Alojamiento", 56: "Restaurantes", 58: "Edición", 62: "Software",
         63: "Servicios de información", 64: "Servicios financieros", 66: "Act. auxiliares financieras",
         68: "Inmobiliarias", 69: "Jurídicas y contables", 70: "Consultoría de gestión",
         71: "Arquitectura e ingeniería", 72: "Investigación", 73: "Publicidad", 74: "Otras profesionales",
         75: "Veterinarias", 77: "Alquiler", 78: "Empleo", 79: "Agencias de viaje", 80: "Seguridad",
         81: "Servicios a edificios", 82: "Apoyo a empresas", 85: "Educación", 86: "Salud humana",
         87: "Atención residencial", 88: "Asistencia social", 90: "Artes", 93: "Deporte y recreación",
         94: "Asociaciones", 95: "Reparación de computadores y enseres", 96: "Otros servicios personales"}
P4005 = {1: "Casa", 2: "Apartamento", 3: "Cuarto", 4: "Vivienda tradicional indígena",
         5: "Vivienda tradicional étnica", 6: "Otro"}


def etiquetas():
    dic = pd.read_csv(BASE / "datos" / "diccionario_variables_resumen.csv").dropna(subset=["categorias"])
    out = {}
    for var, cat in dic.drop_duplicates("variable", keep="last")[["variable", "categorias"]].values:
        m = {}
        for par in str(cat).split(";"):
            if "=" in par:
                k, v = par.split("=", 1)
                try:
                    m.setdefault(float(k.strip()), v.strip().rstrip("?").strip())
                except ValueError:
                    pass
        out[var] = m
    return out


def rangos(x, cortes, nombres):
    return pd.cut(x, cortes, labels=nombres, right=False).astype(object)


# variable de origen -> (pregunta legible, columnas derivadas de la agrupación que la componen)
VARIABLES = [
    ("Posición y empleados (P6430, P1801S1)", "empleados", ["Unipersonal, sin empleados (P6430/P1801S1)", "Trabajadores pagados, log (P1801S1)"]),
    ("Sector del Decreto 957 (RAMA2D_R4)", "sector_decreto_957", ["Sector comercio (RAMA2D_R4)", "Sector servicios (RAMA2D_R4)", "Sector manufactura, construcción o agro (RAMA2D_R4)"]),
    ("Actividad, división CIIU (RAMA2D_R4)", "actividad", []),
    ("Forma de trabajo (P6765)", "P6765", ["Cobra por honorarios (P6765=1)"]),
    ("Dónde trabaja (P6880)", "P6880", ["Trabaja en local fijo u oficina (P6880=7)", "Trabaja en su vivienda (P6880=1)"]),
    ("Registro mercantil (P3067)", "P3067", ["Negocio con registro mercantil (P3067=1)"]),
    ("Quién decide qué vender (P3048)", "P3048", ["Decide qué vender con socios (P3048=2)"]),
    ("Por qué es independiente (P1879)", "P1879", ["Independiente por autonomía o flexibilidad (P1879=3,4)", "Independiente porque empezó su negocio (P1879=6,7)", "Independiente por necesidad (P1879=1,2)"]),
    ("Años en el negocio (P6426)", "antig", ["Antigüedad en años (P6426)"]),
    ("Horas a la semana (P6800)", "horas", ["Horas a la semana (P6800)"]),
    ("Ganancia al mes (P6750/P550)", "gan", ["Ganancia mensual, log (P6750/P550)"]),
    ("Sexo (P3271)", "P3271", ["Mujer (P3271=2)"]),
    ("Edad (P6040)", "edad", ["Edad (P6040)"]),
    ("Nivel educativo (P3042)", "P3042", ["Nivel educativo (P3042)"]),
    ("Estado civil (P6070)", "P6070", ["Vive en pareja (P6070=1,2,3)"]),
    ("Parentesco con el jefe de hogar (P6050)", "P6050", ["Jefe(a) de hogar (P6050=1)"]),
    ("Personas en el hogar (P6008)", "hogar", ["Personas en el hogar (P6008)"]),
    ("Departamento (DPTO)", "DPTO", ["Vive en Bogotá (DPTO=11)"]),
    ("Dónde nació (P3373)", "P3373", ["Nació en otro municipio (P3373=2)", "Nació en otro país (P3373=3)"]),
    ("Tipo de vivienda (P4005)", "P4005", ["Vive en apartamento (P4005=2)"]),
    ("Estrato (P4030S1A1)", "P4030S1A1", ["Estrato de la vivienda (P4030S1A1)"]),
    ("Tenencia de la vivienda (P5090)", "P5090", ["Vivienda propia pagada (P5090=1)", "Vivienda propia pagando (P5090=2)", "Vive en arriendo (P5090=3)"]),
    ("Salud (P6100)", "P6100", ["Salud régimen contributivo (P6100=1)"]),
    ("Pensión (P6920)", "P6920", ["Cotiza a pensión (P6920=1)"]),
    ("Productos financieros del hogar (P5222S3/S4/S7)", "financiero", ["Hogar con tarjeta de crédito (P5222S7)", "Hogar con crédito de vivienda (P5222S4)", "Hogar con CDT (P5222S3)"]),
    ("Arriendos y pensión recibidos (P7495, P7500S1/S2)", "rentas", ["Recibe arriendos (P7500S1=1)", "Recibe pensión (P7500S2=1)"]),
    ("Intereses o dividendos (P7505, P7510S5)", "P7510S5", ["Recibe intereses o dividendos (P7510S5=1)"]),
    ("Propietario de inmuebles (P3367)", "P3367", ["Es propietario de inmuebles (P3367=1)"]),
    ("Impuesto de vehículo (P3370)", "P3370", ["Pagó impuesto de vehículo (P3370=1)"]),
    ("Impuesto de renta (P3371)", "P3371", ["Pagó impuesto de renta (P3371=1)"]),
]


def categorias(d, lab):
    c = pd.DataFrame(index=d.index)
    sino = {1: "Sí", 2: "No", 9: "No sabe"}
    emp = d["P1801S1"].fillna(0)
    c["empleados"] = np.where(d["nivel1"] == "Unipersonal", "Sin empleados (trabaja solo)",
                              rangos(emp, [0, 1, 6, 11, 21, 51, 1e9], ["Patrón sin empleados pagados", "1 a 5 empleados", "6 a 10 empleados", "11 a 20 empleados", "21 a 50 empleados", "Más de 50 empleados"]))
    c["sector_decreto_957"] = d["sector_decreto_957"].map({"manufactura": "Manufactura, construcción o agro", "comercio": "Comercio", "servicios": "Servicios"})
    c["actividad"] = d["RAMA2D_R4"].map(lambda v: f"{int(v)} {CIIU2.get(int(v), '')}".strip())
    c["antig"] = rangos(d["P6426"] / 12, [0, 3, 6, 11, 21, 31, 200], ["Menos de 3 años", "3 a 5", "6 a 10", "11 a 20", "21 a 30", "Más de 30"])
    c["horas"] = rangos(d["P6800"], [0, 30, 41, 49, 61, 200], ["Menos de 30", "30 a 40", "41 a 48", "49 a 60", "Más de 60"])
    g = d["ganancia_anual"] / 12 / 1e6
    if PREFIJO.startswith("micro"):  # en la microempresa casi todos ganan menos de 5 millones: rangos más finos
        c["gan"] = rangos(g, [-1e9, 0.5, 1, 2, 3, 5, 1e9], ["Menos de medio millón", "0,5 a 1 millón", "1 a 2 millones", "2 a 3 millones", "3 a 5 millones", "5 millones o más"])
    else:
        c["gan"] = rangos(g, [-1e9, 5, 10, 20, 40, 1e9], ["Menos de 5 millones", "5 a 10 millones", "10 a 20 millones", "20 a 40 millones", "40 millones o más"])
    c["edad"] = rangos(d["P6040"], [0, 30, 40, 50, 60, 70, 200], ["Menos de 30", "30 a 39", "40 a 49", "50 a 59", "60 a 69", "70 o más"])
    c["hogar"] = d["P6008"].clip(upper=5).map(lambda v: "5 o más" if v == 5 else (f"{int(v)}" if pd.notna(v) else np.nan))
    c["P4005"] = d["P4005"].map(P4005)
    c["P4030S1A1"] = d["P4030S1A1"].map(lambda v: f"Estrato {int(v)}" if pd.notna(v) and 1 <= v <= 6 else ("Sin estrato o no sabe" if pd.notna(v) else np.nan))
    tiene = lambda col: (d[col] == 1) & d["P5090"].notna()  # noqa: E731
    c["financiero"] = np.select(
        [tiene("P5222S7") & tiene("P5222S4"), tiene("P5222S7"), tiene("P5222S4")],
        ["Tarjeta de crédito y crédito de vivienda", "Solo tarjeta de crédito", "Solo crédito de vivienda"], "Ninguno de los dos")
    c["rentas"] = np.select([(d["P7495"] == 2) | ((d["P7500S1"] != 1) & (d["P7500S2"] != 1)),
                             (d["P7500S1"] == 1) & (d["P7500S2"] == 1), d["P7500S1"] == 1],
                            ["No recibe", "Arriendos y pensión", "Arriendos"], "Pensión")
    c["P7510S5"] = np.where(d["P7505"] == 2, "No", d["P7510S5"].map(sino))
    for v in ["P6765", "P6880", "P3067", "P3048", "P1879", "P3271", "P3042", "P6070", "P6050", "DPTO",
              "P3373", "P5090", "P6100", "P6920", "P3367", "P3370", "P3371"]:
        m = lab.get(v, {})
        if v in ["P3067", "P3367", "P3370", "P3371"]:
            m = sino
        if v == "P3271":
            m = {1: "Hombre", 2: "Mujer"}
        c[v] = d[v].map(lambda x, m=m: m.get(float(x), str(int(x))) if pd.notna(x) else np.nan)
    return c.where(c.notna(), "Sin dato")


def main():
    d = armar_base()
    d["w"] = d["FEX_C18"] / 12
    d["grupo"] = pd.read_csv(SALIDA / f"{PREFIJO}_personas.csv")["grupo_natural"].values
    pesos = pd.read_csv(SALIDA / f"{PREFIJO}_pesos_variables.csv")
    cat = categorias(d, etiquetas())
    tot = d["w"].sum()
    filas = []
    for g in sorted(d["grupo"].unique()):
        dentro = d["grupo"] == g
        pg = pesos[pesos["grupo"] == g].set_index("variable")["peso"]
        for orden, (nombre, col, derivadas) in enumerate(VARIABLES):
            peso = pg.reindex(derivadas).sum() if derivadas else np.nan
            tab = pd.DataFrame({
                "casos": cat.loc[dentro, col].value_counts(),
                "personas": d.loc[dentro].groupby(cat.loc[dentro, col])["w"].sum(),
                "pct_total": d.groupby(cat[col])["w"].sum() / tot * 100,
            }).dropna(subset=["personas"])
            tab["pct_grupo"] = tab["personas"] / d.loc[dentro, "w"].sum() * 100
            for categoria, r in tab.sort_values("personas", ascending=False).head(5).iterrows():
                filas.append({"grupo": g, "variable": nombre, "peso_en_agrupacion": round(peso, 3),
                              "categoria": categoria, "casos": int(r["casos"]), "personas_mes": round(r["personas"]),
                              "pct_grupo": round(r["pct_grupo"], 1), "pct_total": round(r["pct_total"], 1)})
    out = pd.DataFrame(filas)
    out.to_csv(SALIDA / f"{PREFIJO}_distribucion.csv", index=False)
    return out


if __name__ == "__main__":
    o = main()
    g1 = o[o.grupo == 1].sort_values("peso_en_agrupacion", ascending=False, kind="stable")
    pd.set_option("display.width", 250)
    print(g1.to_string(index=False))
