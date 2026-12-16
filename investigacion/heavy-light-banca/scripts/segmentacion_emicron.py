"""Segmentación por uso de canales financieros digitales en micronegocios con la EMICRON 2025 (DANE).
Fuente: https://microdatos.dane.gov.co/index.php/catalog/914 . Unidad: el micronegocio de las 24 ciudades principales y sus áreas metropolitanas (la base pública
solo trae cabeceras urbanas), descrito por su
propietario(a). La EMICRON no pregunta frecuencia de uso, así que aquí solo hay un eje: amplitud.

Índice de uso financiero digital (0 a 6):
 1. Acepta transferencia bancaria o pagos por internet (P1764_3)
 2. Acepta tarjeta débito o crédito (P1764_5, P1764_6)
 3. Usa internet en el negocio para banca electrónica y otros servicios financieros (P1006_2)
 4. Ahorró en una institución financiera / cuenta de ahorro (P1771 = 1)
 5. Pidió crédito a una institución financiera regulada (P1569 = 1)
 6. Vende a clientes por internet en una plataforma de comercio electrónico (P1006_7)
"""
from pathlib import Path
import numpy as np, pandas as pd

D = Path(__file__).resolve().parents[1] / "datos" / "emicron_2025"
OUT = Path(__file__).resolve().parents[1] / "resultados"
K = ["DIRECTORIO", "SECUENCIA_P", "SECUENCIA_ENCUESTA"]
rd = lambda n: pd.read_csv(D / n, sep=None, engine="python")
ide = rd("Módulo de identificación.csv")
inc = rd("Módulo de inclusión financiera.csv").drop(columns=["CLASE_TE", "COD_DEPTO", "AREA", "F_EXP"])
tic = rd("Módulo de TIC.csv").drop(columns=["CLASE_TE", "COD_DEPTO", "AREA", "F_EXP"])
car = rd("Módulo de características del micronegocio.csv").drop(columns=["CLASE_TE", "COD_DEPTO", "AREA", "F_EXP"])
ven = rd("Módulo de ventas o ingresos.csv")[K + ["VENTAS_MES_ANTERIOR", "P3072"]]
d = ide.merge(inc, on=K, how="left").merge(tic, on=K, how="left").merge(car, on=K, how="left").merge(ven, on=K, how="left")
d = d.copy()
d["f_transfer"] = (d.P1764_3 == 1).astype(int)
d["f_tarjeta"] = ((d.P1764_5 == 1) | (d.P1764_6 == 1)).astype(int)
d["f_banca_internet"] = (d.P1006_2 == 1).astype(int)
d["f_ahorro_if"] = (d.P1771 == 1).astype(int)
d["f_credito_if"] = (d.P1569 == 1).astype(int)
d["f_vende_online"] = (d.P1006_7 == 1).astype(int)
F = ["f_transfer", "f_tarjeta", "f_banca_internet", "f_ahorro_if", "f_credito_if", "f_vende_online"]
d["indice"] = d[F].sum(axis=1)
d["seg"] = np.select([d.indice == 0, d.indice.between(1, 2), d.indice == 3, d.indice >= 4],
                     ["Solo efectivo", "Digital básico", "Digital intermedio", "Digital amplio"], default="")
segs = ["Solo efectivo", "Digital básico", "Digital intermedio", "Digital amplio"]
w = "F_EXP"
p = lambda x, m: round(100 * x[w][m].sum() / x[w].sum(), 1)
tam = pd.DataFrame({s: {"% de micronegocios": p(d, d.seg == s), "micronegocios (miles)": round(d[w][d.seg == s].sum() / 1000),
                        "n encuestas": int((d.seg == s).sum())} for s in segs}).T
curva = (d.groupby("indice")[w].sum() / d[w].sum() * 100).round(1)
rows = {
    "Propietaria mujer": lambda x: x.P35 == 2, "Propietario(a) 18-34 años": lambda x: x.P241.between(18, 34),
    "35-54 años": lambda x: x.P241.between(35, 54), "55+ años": lambda x: x.P241 >= 55,
    "Comercio": lambda x: x.GRUPOS4 == 3, "Servicios": lambda x: x.GRUPOS4 == 4,
    "Industria": lambda x: x.GRUPOS4 == 2, "Agro": lambda x: x.GRUPOS4 == 1,
    "Trabaja solo(a)": lambda x: x.P3031 == 2, "Tiene RUT": lambda x: x.P1633 == 1,
    "Registrado en Cámara de Comercio": lambda x: x.P1055 == 1, "Tiene correo electrónico": lambda x: x.P3000 == 1,
    "Usa celular en el negocio": lambda x: x.P976 == 1, "Usa internet en el negocio": lambda x: x.P2524 == 1,
    "Tiene redes sociales del negocio": lambda x: x.P1559 == 1, "Usa aplicaciones en el negocio": lambda x: x.P1006_8 == 1,
    "Acepta transferencias o pagos por internet": lambda x: x.f_transfer == 1,
    "Acepta tarjeta": lambda x: x.f_tarjeta == 1, "Banca por internet": lambda x: x.f_banca_internet == 1,
    "Ahorró en entidad financiera": lambda x: x.f_ahorro_if == 1, "Ahorró en su vivienda": lambda x: x.P1771 == 6,
    "Crédito de entidad financiera": lambda x: x.f_credito_if == 1,
    "Crédito de prestamista (gota a gota)": lambda x: x.P1569 == 5, "Vende por internet": lambda x: x.f_vende_online == 1,
}
perfil = pd.DataFrame({s: {k: p(d[d.seg == s], f(d[d.seg == s])) for k, f in rows.items()} for s in segs})
perfil["Todos los micronegocios"] = {k: p(d, f(d)) for k, f in rows.items()}
def mediana(x, col):
    x = x[x[col].notna() & (x[col] > 0)].sort_values(col)
    if x.empty: return np.nan
    cw = x[w].cumsum(); return float(x[col][cw >= x[w].sum() / 2].iloc[0])
med = pd.DataFrame({s: {"Edad mediana": mediana(d[d.seg == s], "P241"),
                        "Ventas mensuales medianas, $": mediana(d[d.seg == s], "VENTAS_MES_ANTERIOR"),
                        "Lo que le deja el negocio al mes (mediana), $": mediana(d[d.seg == s], "P3072"),
                        "Meses en el negocio (mediana)": mediana(d[d.seg == s], "P3034")} for s in segs})
OUT.mkdir(exist_ok=True)
tam.to_csv(OUT / "emicron_tamano_segmentos.csv"); perfil.to_csv(OUT / "emicron_perfil_segmentos.csv")
curva.to_csv(OUT / "emicron_curva_indice.csv"); med.to_csv(OUT / "emicron_medianas.csv")
pd.set_option("display.width", 250, "display.max_columns", 20)
print(tam, "\n", curva, "\n", perfil, "\n", med)
