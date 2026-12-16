"""Segmentación heavy/light de usuarios financieros digitales en Colombia
con los microdatos del Global Findex 2025 (Banco Mundial).

Uso: python segmentacion_findex.py RUTA/findex_microdata_2025_labelled_update112425.dta
La base no se guarda en el repo; se descarga del Microdata Library del Banco Mundial.

Ejes:
- Frecuencia: fin6 (frecuencia con que saca o envía plata de su cuenta). Alta = semanal.
  Solo se preguntó a quienes tienen cuenta en entidad financiera.
- Amplitud: número de funciones digitales usadas (0 a 6): consulta de saldo por
  celular/internet (fin9b), pago de facturas por celular/computador (fin26a),
  compra en línea (fin26b), pago en tienda con celular o tarjeta (fin25e2),
  préstamo pedido por celular (fin20), remesa digital enviada o recibida (fin28/fin29).
  Amplia = 3 o más.
Todos los porcentajes usan el factor de expansión wgt.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pyreadstat

OUT = Path(__file__).resolve().parents[1] / "resultados"
df, _ = pyreadstat.read_dta(sys.argv[1])
c = df[df.economy == "Colombia"].copy()
yes = lambda v: (c[v] == 1).astype(int)
c["f_saldo"] = yes("fin9b"); c["f_facturas"] = yes("fin26a"); c["f_online"] = yes("fin26b")
c["f_tienda"] = yes("fin25e2"); c["f_credito_cel"] = yes("fin20")
c["f_remesa_dig"] = ((c.fin28 == 1) | (c.fin29 == 1)).astype(int)
F = ["f_saldo", "f_facturas", "f_online", "f_tienda", "f_credito_cel", "f_remesa_dig"]
c["amplitud"] = c[F].sum(axis=1)
u = c[c.fin6.notna()].copy()
alta, amplia = u.fin6 == 1, u.amplitud >= 3
u["seg"] = np.select([alta & amplia, alta & ~amplia, ~alta & amplia, ~alta & ~amplia],
                     ["Heavy", "Frecuente de rutina", "Ocasional resolutivo", "Light"], default="")
p = lambda d, m: round(100 * d.wgt[m].sum() / d.wgt.sum(), 1)
segs = ["Heavy", "Frecuente de rutina", "Ocasional resolutivo", "Light"]
tam = pd.DataFrame({s: {"% del universo": p(u, u.seg == s),
                        "% de adultos": round(100 * u.wgt[u.seg == s].sum() / c.wgt.sum(), 1),
                        "n entrevistas": int((u.seg == s).sum())} for s in segs}).T
rows = {
 "Mujer": lambda d: d.female == 1, "Edad 15-24": lambda d: d.age < 25,
 "Edad 25-34": lambda d: d.age.between(25, 34), "Edad 35-54": lambda d: d.age.between(35, 54),
 "Edad 55+": lambda d: d.age >= 55, "Primaria o menos": lambda d: d.educ == 1,
 "Secundaria": lambda d: d.educ == 2, "Terciaria": lambda d: d.educ == 3,
 "Quintiles de ingreso 1-2": lambda d: d.inc_q <= 2, "Quintil de ingreso 5": lambda d: d.inc_q == 5,
 "Rural": lambda d: d.urbanicity == 1, "En fuerza laboral": lambda d: d.emp_in == 1,
 "Smartphone": lambda d: d.con9 == 1, "Internet a diario": lambda d: d.con26 == 1,
 "Tarjeta de crédito": lambda d: d.fin10 == 1, "Ahorró en entidad financiera": lambda d: d.fin17a == 1,
 "Ahorró en billetera móvil": lambda d: d.fin17b == 1, "Préstamo de entidad financiera": lambda d: d.fin22a == 1,
 "Pago digital en tienda semanal": lambda d: d.fin25e3 == 1, "Depósitos semanales": lambda d: d.fin5 == 1,
 "Salario en cuenta": lambda d: d.fin34a == 1,
 "Consulta saldo por celular/internet": lambda d: d.f_saldo == 1,
 "Paga facturas por celular/computador": lambda d: d.f_facturas == 1,
 "Compra en línea": lambda d: d.f_online == 1, "Paga en tienda con celular o tarjeta": lambda d: d.f_tienda == 1,
 "Pidió crédito por celular": lambda d: d.f_credito_cel == 1,
 "Remesas digitales": lambda d: d.f_remesa_dig == 1,
}
perfil = pd.DataFrame({s: {k: p(u[u.seg == s], f(u[u.seg == s])) for k, f in rows.items()} for s in segs})
perfil["Universo (cuenta en entidad financiera)"] = {k: p(u, f(u)) for k, f in rows.items()}
perfil["Todos los adultos"] = {k: p(c, f(c)) for k, f in rows.items()}
curva = (u.groupby("amplitud").wgt.sum() / u.wgt.sum() * 100).round(1)
freq = (u.fin6.map({1: "Semanal", 2: "Mensual", 3: "Menos de una vez al mes", 4: "Nunca"})
        .fillna("No sabe / no responde").pipe(lambda s: u.groupby(s).wgt.sum() / u.wgt.sum() * 100).round(1))
OUT.mkdir(exist_ok=True)
tam.to_csv(OUT / "tamano_segmentos.csv"); perfil.to_csv(OUT / "perfil_segmentos.csv")
curva.to_csv(OUT / "curva_amplitud.csv"); freq.to_csv(OUT / "frecuencia.csv")
print(tam, "\n", perfil, "\n", curva, "\n", freq)
