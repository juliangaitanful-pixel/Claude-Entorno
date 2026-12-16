"""Segmentación por tenencia de productos financieros con la GEIH del DANE (octubre de 2026).

Pregunta usada (módulo de vivienda y hogar, P5222): "¿Cuáles de los siguientes productos financieros
utiliza usted o algún miembro del hogar actualmente?". Es una pregunta del HOGAR, no de la persona,
y mide tenencia, no frecuencia de uso. Cada hogar se describe con las características de su jefe(a).
Fuente: https://microdatos.dane.gov.co/index.php/catalog/900 (archivo "Octubre 2026.zip").
Uso: python segmentacion_geih.py  (lee los CSV de investigacion/geih-pequena-empresa/datos/geih-2026-10)
"""
from pathlib import Path
import numpy as np, pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
G = RAIZ / "geih-pequena-empresa" / "datos" / "geih-2026-10"
OUT = Path(__file__).resolve().parents[1] / "resultados"
K = ["DIRECTORIO", "SECUENCIA_P", "HOGAR"]
h = pd.read_csv(G / "datos_del_hogar_y_la_vivienda.csv", sep=";")
c = pd.read_csv(G / "caracteristicas_generales_seguridad_social_en_salud_y_educacion.csv", sep=";",
                usecols=K + ["ORDEN", "P6050", "P3271", "P6040", "P3042"])
o = pd.read_csv(G / "ocupados.csv", sep=";", usecols=K + ["ORDEN", "P6430", "INGLABO", "P6920"])
jefe = c[c.P6050 == 1].merge(o, on=K + ["ORDEN"], how="left")
d = h.merge(jefe, on=K, how="left")
P = {"corriente": "P5222S1", "ahorros": "P5222S2", "cdt": "P5222S3", "cred_viv": "P5222S4",
     "cred_veh": "P5222S5", "libre": "P5222S6", "tc": "P5222S7", "movil": "P5222S11"}
for k, v in P.items():
    d[k] = (d[v] == 1).astype(int)
d["cuenta"] = d[["corriente", "ahorros"]].max(axis=1)
d["credito"] = d[["cred_viv", "cred_veh", "libre", "tc", "cdt"]].max(axis=1)
d["n_productos"] = d[list(P)].sum(axis=1)
d["seg"] = np.select(
    [d.n_productos == 0,
     (d.movil == 1) & (d.cuenta == 0) & (d.credito == 0),
     (d.cuenta == 1) & (d.movil == 0) & (d.credito == 0),
     (d.cuenta == 1) & (d.movil == 1) & (d.credito == 0),
     (d.credito == 1) & (d.movil == 1),
     (d.credito == 1) & (d.movil == 0)],
    ["Sin productos", "Solo billetera", "Solo banco tradicional", "Banco + billetera",
     "Crédito + billetera", "Crédito sin billetera"], default="Otro")
segs = ["Sin productos", "Solo billetera", "Solo banco tradicional", "Banco + billetera",
        "Crédito + billetera", "Crédito sin billetera"]
w = "FEX_C18"
p = lambda x, m: round(100 * x[w][m].sum() / x[w].sum(), 1)
tam = pd.DataFrame({s: {"% de hogares": p(d, d.seg == s), "hogares (miles)": round(d[w][d.seg == s].sum() / 1000),
                        "n encuestas": int((d.seg == s).sum())} for s in segs}).T
ed = d.P3042
rows = {
    "Jefa mujer": lambda x: x.P3271 == 2, "Jefe(a) 18-34 años": lambda x: x.P6040.between(18, 34),
    "Jefe(a) 35-54": lambda x: x.P6040.between(35, 54), "Jefe(a) 55+": lambda x: x.P6040 >= 55,
    "Primaria o menos": lambda x: x.P3042.isin([1, 2, 3]), "Bachillerato": lambda x: x.P3042.isin([4, 5, 6]),
    "Técnica o tecnológica": lambda x: x.P3042.isin([7, 8, 9]), "Universitaria o posgrado": lambda x: x.P3042.isin([10, 11, 12, 13]),
    "Zona rural (resto)": lambda x: x.CLASE == 2,
    "Jefe(a) asalariado(a)": lambda x: x.P6430.isin([1, 2]), "Jefe(a) cuenta propia": lambda x: x.P6430 == 4,
    "Jefe(a) patrón o empleador": lambda x: x.P6430 == 5, "Jefe(a) no ocupado(a)": lambda x: x.P6430.isna(),
    "Jefe(a) cotiza a pensión": lambda x: x.P6920 == 1,
    "Cuenta de ahorros": lambda x: x.ahorros == 1, "Billetera (Nequi, Daviplata, etc.)": lambda x: x.movil == 1,
    "Tarjeta de crédito": lambda x: x.tc == 1, "Crédito de libre inversión": lambda x: x.libre == 1,
    "Crédito de vivienda": lambda x: x.cred_viv == 1,
}
perfil = pd.DataFrame({s: {k: p(d[d.seg == s], f(d[d.seg == s])) for k, f in rows.items()} for s in segs})
perfil["Todos los hogares"] = {k: p(d, f(d)) for k, f in rows.items()}
def mediana(x, col):
    x = x[x[col].notna() & (x[col] > 0)]
    if x.empty: return np.nan
    x = x.sort_values(col); cw = x[w].cumsum()
    return float(x[col][cw >= x[w].sum() / 2].iloc[0])
med = pd.DataFrame({s: {"Edad mediana del jefe(a)": mediana(d[d.seg == s], "P6040"),
                        "Ingreso laboral mediano del jefe(a), $ al mes": mediana(d[d.seg == s], "INGLABO")} for s in segs})
OUT.mkdir(exist_ok=True)
tam.to_csv(OUT / "geih_tamano_segmentos.csv"); perfil.to_csv(OUT / "geih_perfil_segmentos.csv"); med.to_csv(OUT / "geih_medianas.csv")
pd.set_option("display.width", 250)
print(tam, "\n", perfil, "\n", med)
