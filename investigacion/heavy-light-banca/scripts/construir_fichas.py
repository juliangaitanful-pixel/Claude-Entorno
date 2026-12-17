"""Construye resultados/fichas.json: segmentos light→heavy de tres encuestas, con categorías fijas,
cifras absolutas y los rasgos que más distinguen a cada segmento.

Uso: python construir_fichas.py RUTA/findex_microdata_2025_labelled_update112425.dta
Fuentes:
- Global Findex 2025 (Banco Mundial): https://microdata.worldbank.org/catalog/7885
- GEIH octubre 2026 (DANE): https://microdatos.dane.gov.co/index.php/catalog/900
- EMICRON 2025 (DANE): https://microdatos.dane.gov.co/index.php/catalog/914
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

B = Path(__file__).resolve().parents[1]
RAIZ = B.parents[0]
OUT = B / "resultados"

# ---------------------------------------------------------------- utilidades
def wmed(x, w):
    m = x.notna() & (x > 0)
    x, w = x[m], w[m]
    if len(x) == 0: return None
    o = np.argsort(x.values); cw = np.cumsum(w.values[o])
    return float(x.values[o][np.searchsorted(cw, cw[-1] / 2)])


# Etiquetas legibles para "En qué se destaca": las opciones de una distribución llevan su pregunta.
PREFIJO = {"Edad": "Tiene", "Educación": "Estudió", "Ingreso del hogar (quintiles del país)": "Su hogar está en el",
           "De dónde sacaría plata en una emergencia": "En una emergencia sacaría la plata de", "Su mayor preocupación con la plata": "Lo que más le preocupa es",
           "Sexo": "Son", "Sexo del dueño(a)": "Son", "Ciudad": "Está en", "Dónde funciona": "El negocio funciona", "Sector": "Su negocio es de",
           "Tiempo funcionando": "El negocio lleva", "Por qué lo montó": "Lo montó porque", "Con qué plata empezó": "Lo empezó con",
           "Usos financieros digitales del negocio (de 6)": "", "Cuántas personas trabajan en el negocio": "", "Región": "Vive en", "Estrato": "Vive en", "La vivienda es": "Su vivienda es"}
RELABEL = {"Le sería muy difícil conseguir esa plata": "Le sería muy difícil conseguir plata para una emergencia",
           "Ninguno: solo efectivo": "el negocio cobra solo en efectivo", "No tenía otra opción de ingresos": "no tenía otra opción de ingresos",
           "Otras 19 ciudades": "una ciudad distinta a las cinco más grandes", "40 % más pobre": "40 % de hogares con menos ingresos del país",
           "Familia o amigos": "familia o amigos", "Salud": "la salud", "Vejez": "la vejez", "Gastos del mes": "los gastos del mes", "Estudio": "el estudio", "Su negocio": "su negocio",
           "Tarjeta débito": "Tiene tarjeta débito", "Solo el dueño(a)": "el dueño trabaja solo, sin nadie más", "1 o 2": "tiene 1 o 2 usos financieros digitales", "Tarjeta de crédito": "Tiene tarjeta de crédito", "Billetera (cuenta de dinero móvil)": "Tiene billetera (Nequi, Daviplata u otra)",
           "Está en la fuerza laboral": "Trabaja o busca trabajo", "Paga un seguro": "Tiene un seguro",
           "Paga digital en tienda cada semana": "Paga cada semana en tiendas con el celular o con tarjeta",
           "Registrado en Cámara de Comercio": "Su negocio está registrado en la Cámara de Comercio",
           "El dueño pagó salud o pensión el mes pasado": "El dueño paga su salud o su pensión",
           "Medellín y área metropolitana": "Medellín o su área metropolitana", "Barranquilla y área metropolitana": "Barranquilla o su área metropolitana",
           "Cali y área metropolitana": "Cali o su área metropolitana", "Bucaramanga y área metropolitana": "Bucaramanga o su área metropolitana"}
def regla(v):
    """Misma regla de cifras que la página (regla_cifras.md)."""
    if v >= 95: return "casi todos"
    if v >= 9.5: return f"{int(v / 10 + 0.5)} de cada 10"
    if v >= 1: return f"{max(1, int(v + 0.5))} de cada 100"
    return "casi nadie"

def etiqueta(x):
    t = RELABEL.get(x["t"], x["t"])
    g = x.get("grupo")
    if not g: return t
    p = PREFIJO.get(g, g + ":")
    if p == "": return t[0].upper() + t[1:]
    if g in ("Edad",) and not t.endswith("años"): t = t + " años"
    return f"{p} {t[0].lower() + t[1:] if p and not p.endswith(':') and t[:1].isupper() and t.split()[0] not in ('Bogotá','Medellín','Cali','Barranquilla','Bucaramanga') else t}"

def armar(df, w, seg_col, orden, cats, items, medianas, abs_fn, n_min=30):
    """items: lista de dict(cat, t, f=mask fn, def=bool, grupo=None para distribuciones).
    Devuelve segmentos con valores, referencia del universo y rasgos que más distinguen."""
    tot = df[w].sum()
    ref = {}
    for it in items:
        m = it["f"](df).fillna(False).astype(bool)
        ref[it["t"]] = 100 * df[w][m].sum() / tot
    planos = set()
    for it in items:
        if it.get("grupo") or it.get("def"): continue
        textos = {regla(ref[it["t"]])}
        for s_ in orden:
            d_ = df[df[seg_col] == s_]; sw_ = d_[w].sum()
            m_ = it["f"](d_).fillna(False).astype(bool)
            textos.add(regla(100 * d_[w][m_].sum() / sw_ if sw_ else 0))
        if len(textos) == 1: planos.add(it["t"])
    # Lo que tienen en común todos los grupos: rasgos de la mayoría (la mitad o más) que cambian poco entre grupos.
    comunes = []
    for it in items:
        if it.get("def") or ref[it["t"]] < 50: continue
        vs = []
        for s_ in orden:
            d_ = df[df[seg_col] == s_]; sw_ = d_[w].sum()
            vs.append(100 * d_[w][it["f"](d_).fillna(False).astype(bool)].sum() / sw_ if sw_ else 0)
        if max(vs) - min(vs) <= 15:
            comunes.append({"t": it["t"], "etiqueta": etiqueta(it), "ref": round(ref[it["t"]], 1), "min": round(min(vs), 1), "max": round(max(vs), 1)})
    items = [it for it in items if it["t"] not in planos]
    segs = []
    for s in orden:
        d = df[df[seg_col] == s]
        sw = d[w].sum()
        vals = []
        for it in items:
            m = it["f"](d).fillna(False).astype(bool)
            v = 100 * d[w][m].sum() / sw if sw else 0
            vals.append({"cat": it["cat"], "t": it["t"], "v": round(v, 1), "ref": round(ref[it["t"]], 1),
                         "grupo": it.get("grupo"), "def": bool(it.get("def", False))})
        # Solo rasgos en los que el grupo está POR ENCIMA del promedio (lo que lo caracteriza),
        # con al menos 1 de cada 10 del grupo y 5 puntos por encima; lo que hace "menos" no se presenta como rasgo.
        cand = [x for x in vals if not x["def"] and x["v"] >= 10 and x["v"] - x["ref"] >= 5 and regla(x["v"]) != regla(x["ref"])]
        top = sorted(cand, key=lambda x: -(x["v"] - x["ref"]))[:5]
        def ctx(lista):
            # Para opciones de una distribución (sector, edad, ciudad...): cuál es la opción más común del grupo
            out = []
            for x in lista:
                v = next(y for y in vals if y["t"] == x["t"])
                if v["grupo"]:
                    g = [y for y in vals if y["grupo"] == v["grupo"]]
                    top = max(g, key=lambda y: y["v"])
                    x = dict(x, grupo=v["grupo"], es_mayor=top["t"] == x["t"], mayor=RELABEL.get(top["t"], top["t"]), mayor_v=top["v"])
                out.append(x)
            return out
        segs.append({"nombre": s, "pct": round(100 * sw / tot, 1), "abs": abs_fn(sw), "n": int(len(d)),
                     "muestra_pequena": len(d) < n_min,
                     "valores": vals,
                     "le_falta": ctx([{"t": x["t"], "etiqueta": etiqueta(x), "v": x["v"], "ref": x["ref"], "dif": round(x["v"] - x["ref"], 1), "cat": x["cat"]}
                                  for x in sorted([y for y in vals if not y["def"] and y["ref"] >= 10 and y["ref"] - y["v"] >= 5 and regla(y["v"]) != regla(y["ref"]) and y["v"] <= 0.75 * y["ref"]],
                                                  key=lambda y: -(y["ref"] - y["v"]))[:4]]),
                     "distingue": ctx([{"t": x["t"], "etiqueta": etiqueta(x), "v": x["v"], "ref": x["ref"], "dif": round(x["v"] - x["ref"], 1), "cat": x["cat"]} for x in top]),
                     "medianas": [{"t": k, "v": fn(d)} for k, fn in medianas]})
    univ = {"abs": abs_fn(tot), "n": int(len(df)), "medianas": [{"t": k, "v": fn(df)} for k, fn in medianas]}
    return {"categorias": cats, "segmentos": segs, "universo": univ, "comunes": sorted(comunes, key=lambda c: -c["ref"])}

def dist(cat, grupo, col_fn, etiquetas):
    return [{"cat": cat, "grupo": grupo, "t": lab, "f": (lambda d, fn=fn: fn(d))} for lab, fn in etiquetas]


def con_fuera(df, w, seg_col, excluido, orden, cats, items, med, nombre_fuera):
    """Saca del espectro al segmento que no usa nada (no es light) y lo deja como franja de no medidos."""
    tot = df[w].sum()
    u = df[df[seg_col] != excluido]
    res = armar(u, w, seg_col, [o for o in orden if o != excluido], cats, items, med, lambda sw: round(sw))
    share = u[w].sum() / tot
    res["fuera"] = {"nombre": nombre_fuera, "pct_total": round(100 * (1 - share), 1), "abs": round(tot - u[w].sum()), "n": int((df[seg_col] == excluido).sum())}
    res["universo"]["pct_total"] = round(100 * share, 1)
    res["universo"]["abs_total"] = round(tot)
    for x in res["segmentos"]:
        x["pct_total"] = round(100 * x["abs"] / tot, 1)
    return res


def nombres_ciiu():
    x = pd.read_excel(B / "datos" / "geih_2025_cruce" / "CIIU_Rev4AC_2022_estructura.xlsx", header=None, dtype=str)
    x = x[x[2].notna() & x[2].str.fullmatch(r"\d{4}")]
    return {int(c): d.strip() for c, d in zip(x[2], x[3])}

def actividades(d, w, seg_col, orden, abs_seg, n_top=5):
    """Top de actividades económicas (CIIU Rev. 4 A.C., 4 dígitos, de la GEIH 2025) por grupo."""
    nom = nombres_ciiu()
    out = {}
    for s_ in orden + ["__todos__"]:
        x = d if s_ == "__todos__" else d[d[seg_col] == s_]
        x = x[x.RAMA4D_R4.notna()]
        if x.empty: continue
        tot = x[w].sum()
        g = (x.groupby("RAMA4D_R4")[w].sum() / tot * 100).sort_values(ascending=False)
        base = abs_seg.get(s_)
        filas = [{"codigo": f"{int(c):04d}", "nombre": nom.get(int(c), f"Actividad {int(c):04d}"), "pct": round(v, 1),
                  "abs": round(base * v / 100) if base else None} for c, v in g.head(n_top).items()]
        resto = round(100 - sum(f["pct"] for f in filas), 1)
        out[s_] = {"top": filas, "otras_pct": resto, "otras_abs": round(base * resto / 100) if base else None, "n_con_dato": int(len(x))}
    return out

# ---------------------------------------------------------------- Global Findex
def findex(ruta):
    import pyreadstat
    df, _ = pyreadstat.read_dta(ruta)
    c = df[df.economy == "Colombia"].copy()
    pop = float(c.pop_adult.iloc[0])
    W = "wgt"
    c["w_adultos"] = c[W] / c[W].sum()
    y = lambda v: (lambda d: d[v] == 1)
    c["f_saldo"] = c.fin9b == 1; c["f_facturas"] = c.fin26a == 1; c["f_online"] = c.fin26b == 1
    c["f_tienda"] = c.fin25e2 == 1; c["f_credito_cel"] = c.fin20 == 1
    c["f_remesa_dig"] = (c.fin28 == 1) | (c.fin29 == 1)
    F = ["f_saldo", "f_facturas", "f_online", "f_tienda", "f_credito_cel", "f_remesa_dig"]
    c["amplitud"] = c[F].sum(axis=1)
    u = c[c.fin6.notna()].copy()
    alta, amplia = u.fin6 == 1, u.amplitud >= 3
    u["seg"] = np.select([alta & amplia, alta & ~amplia, ~alta & amplia], ["Heavy", "Frecuente de rutina", "Ocasional resolutivo"], "Light")
    share_univ = u[W].sum() / c[W].sum()
    abs_fn = lambda sw: round(pop * share_univ * sw / u[W].sum())
    cats = [
        {"id": "quien", "nombre": "Quién es", "cuenta": "Sexo, edad, nivel educativo y en qué parte de la escala de ingresos del país está su hogar."},
        {"id": "donde", "nombre": "Dónde vive", "cuenta": "Si vive en zona rural según la definición del Findex. No trae región ni ciudad."},
        {"id": "vida", "nombre": "Cómo se gana la vida", "cuenta": "Si trabaja, cómo le pagan el salario y si recibe plata del gobierno."},
        {"id": "conexion", "nombre": "Cómo se conecta", "cuenta": "Tipo de celular, qué tan seguido usa internet y para qué."},
        {"id": "productos", "nombre": "Qué productos tiene", "cuenta": "Además de la cuenta en entidad financiera, que tienen todos: billetera, tarjetas y seguro."},
        {"id": "plata", "nombre": "Qué hace con la plata", "cuenta": "Cada cuánto mueve su cuenta y qué hace desde el celular o con tarjeta."},
        {"id": "ahorro", "nombre": "Cómo ahorra y se endeuda", "cuenta": "Dónde ahorró y a quién le pidió prestado en el último año."},
        {"id": "golpe", "nombre": "Qué tan resistente es a un golpe", "cuenta": "De dónde sacaría plata en una emergencia, qué tanto aguantaría y qué le preocupa."},
        {"id": "confianza", "nombre": "Confianza y seguridad", "cuenta": "Estafas y claves en el celular."},
    ]
    I = []
    I += dist("quien", "Sexo", None, [("Hombres", lambda d: d.female != 1), ("Mujeres", lambda d: d.female == 1)])
    I += dist("quien", "Edad", None, [("15 a 24 años", lambda d: d.age < 25), ("25 a 34", lambda d: d.age.between(25, 34)), ("35 a 54", lambda d: d.age.between(35, 54)), ("55 o más", lambda d: d.age >= 55)])
    I += dist("quien", "Educación", None, [("Primaria o menos", lambda d: d.educ == 1), ("Secundaria", lambda d: d.educ == 2), ("Terciaria", lambda d: d.educ == 3)])
    I += dist("quien", "Ingreso del hogar (quintiles del país)", None, [("40 % más pobre", lambda d: d.inc_q <= 2), ("40 % del medio", lambda d: d.inc_q.isin([3, 4])), ("20 % más rico", lambda d: d.inc_q == 5)])
    I += [{"cat": "donde", "t": "Vive en zona rural", "f": lambda d: d.urbanicity == 1}]
    I += [{"cat": "vida", "t": "Está en la fuerza laboral", "f": lambda d: d.emp_in == 1},
          {"cat": "vida", "t": "Recibió salario en el último año", "f": y("fin32")},
          {"cat": "vida", "t": "Recibe el salario en una cuenta", "f": y("fin34a")},
          {"cat": "vida", "t": "Recibe el salario en el celular", "f": y("fin34b")},
          {"cat": "vida", "t": "Trabaja para el gobierno", "f": y("fin33")},
          {"cat": "vida", "t": "Recibió subsidio del gobierno", "f": y("fin37")},
          {"cat": "vida", "t": "Recibe pensión pública", "f": y("fin38")}]
    I += [{"cat": "conexion", "t": "Tiene smartphone", "f": lambda d: d.con9 == 1},
          {"cat": "conexion", "t": "Usa internet a diario", "f": lambda d: d.con26 == 1},
          {"cat": "conexion", "t": "Solo se conecta con wifi gratis", "f": y("con29")},
          {"cat": "conexion", "t": "Usa redes sociales en el celular", "f": y("con30c")},
          {"cat": "conexion", "t": "Lee noticias en línea", "f": y("con30d")},
          {"cat": "conexion", "t": "Hace trámites del gobierno en línea", "f": y("con30g")},
          {"cat": "conexion", "t": "Busca trabajo en línea", "f": y("con30h")},
          {"cat": "conexion", "t": "Gana plata en línea", "f": y("con30f")}]
    I += [{"cat": "productos", "t": "Billetera (cuenta de dinero móvil)", "f": y("account_mob")},
          {"cat": "productos", "t": "Tarjeta débito", "f": y("fin2")},
          {"cat": "productos", "t": "Tarjeta de crédito", "f": y("fin10")},
          {"cat": "productos", "t": "Paga un seguro", "f": y("fin19")}]
    I += [{"cat": "plata", "t": "Saca o envía plata cada semana", "f": lambda d: d.fin6 == 1, "def": True},
          {"cat": "plata", "t": "Le consignan cada semana", "f": lambda d: d.fin5 == 1},
          {"cat": "plata", "t": "Consulta el saldo por celular o internet", "f": lambda d: d.f_saldo, "def": True},
          {"cat": "plata", "t": "Paga facturas por celular o computador", "f": lambda d: d.f_facturas, "def": True},
          {"cat": "plata", "t": "Paga en tienda con celular o tarjeta", "f": lambda d: d.f_tienda, "def": True},
          {"cat": "plata", "t": "Paga digital en tienda cada semana", "f": lambda d: d.fin25e3 == 1},
          {"cat": "plata", "t": "Compra en línea", "f": lambda d: d.f_online, "def": True},
          {"cat": "plata", "t": "Envía o recibe remesas digitales", "f": lambda d: d.f_remesa_dig, "def": True},
          {"cat": "plata", "t": "Pidió un crédito por el celular", "f": lambda d: d.f_credito_cel, "def": True}]
    I += [{"cat": "ahorro", "t": "Ahorró en banco o entidad financiera", "f": y("fin17a")},
          {"cat": "ahorro", "t": "Ahorró en billetera", "f": y("fin17b")},
          {"cat": "ahorro", "t": "Ahorró en natillera, cadena o con otra persona", "f": y("fin17c")},
          {"cat": "ahorro", "t": "Ahorró para la vejez", "f": y("fin17f")},
          {"cat": "ahorro", "t": "Pidió prestado a una entidad financiera", "f": y("fin22a")},
          {"cat": "ahorro", "t": "Pidió prestado a una billetera", "f": y("fin22a_1")},
          {"cat": "ahorro", "t": "Pidió prestado a familia o amigos", "f": y("fin22b")},
          {"cat": "ahorro", "t": "Compró comida fiada", "f": y("fin22f")},
          {"cat": "ahorro", "t": "Pidió prestado para salud", "f": y("fin22d")},
          {"cat": "ahorro", "t": "Pidió prestado para un negocio", "f": y("fin22e")}]
    I += dist("golpe", "De dónde sacaría plata en una emergencia", None, [("Ahorros", lambda d: d.fin24 == 1), ("Familia o amigos", lambda d: d.fin24 == 2), ("Trabajando", lambda d: d.fin24 == 3), ("Un préstamo", lambda d: d.fin24 == 4), ("Vendiendo algo", lambda d: d.fin24 == 5), ("No podría conseguirla", lambda d: d.fin24 == 7)])
    I += [{"cat": "golpe", "t": "Le sería muy difícil conseguir esa plata", "f": lambda d: d.fin24a == 1},
          {"cat": "golpe", "t": "Aguantaría menos de dos semanas sin su ingreso", "f": lambda d: d.fin24b == 1}]
    I += dist("golpe", "Su mayor preocupación con la plata", None, [("Gastos del mes", lambda d: d.fin45 == 4), ("Salud", lambda d: d.fin45 == 3), ("Vejez", lambda d: d.fin45 == 1), ("Estudio", lambda d: d.fin45 == 5), ("Su negocio", lambda d: d.fin45 == 2)])
    I += [{"cat": "confianza", "t": "Recibió mensajes o llamadas de estafa", "f": y("con21")},
          {"cat": "confianza", "t": "Le mandó plata a un estafador", "f": y("con22")},
          {"cat": "confianza", "t": "Tiene clave en el celular", "f": y("con18")},
          ]
    med = [("Edad mediana", lambda d: wmed(d.age, d[W]))]
    res = armar(u, W, "seg", ["Light", "Frecuente de rutina", "Ocasional resolutivo", "Heavy"], cats, I, med, abs_fn)
    res["universo"]["pct_adultos"] = round(100 * share_univ, 1)
    res["universo"]["poblacion_adulta"] = round(pop)
    res["fuera"] = {"nombre": "Sin cuenta en entidad financiera (no medidos)", "pct_adultos": round(100 * (1 - share_univ), 1), "abs": round(pop * (1 - share_univ))}
    for s in res["segmentos"]:
        s["pct_adultos"] = round(s["pct"] * share_univ, 1)
    return res

# ---------------------------------------------------------------- GEIH
def geih():
    sys.path.insert(0, str(RAIZ / "geih-pequena-empresa" / "scripts"))
    from filtrar import RANGOS_UVT, UVT_2026, sector, NO_SABE
    G = RAIZ / "geih-pequena-empresa" / "datos" / "geih-2026-10"
    K = ["DIRECTORIO", "SECUENCIA_P"]
    oc = pd.read_csv(G / "ocupados.csv", sep=";", low_memory=False)
    f = oc[oc.P6430.isin([4, 5])].copy()
    p550 = f.P550.where(~f.P550.isin(NO_SABE)); p6750 = f.P6750.where(~f.P6750.isin(NO_SABE))
    f["gan"] = p550.fillna(p6750 / f.P6760.fillna(1).clip(lower=1) * 12)
    f["ven"] = (f.P3057.where(~f.P3057.isin(NO_SABE)) * 12).fillna(f.P3059.where(~f.P3059.isin(NO_SABE)))
    f["ref_ing"] = f.ven.fillna(f.gan)
    f["sec"] = f.RAMA2D_R4.map(sector)
    techo = f.sec.map(lambda s: RANGOS_UVT[s][1] * UVT_2026 if s else np.nan)
    filtro = {"total": float(f.FEX_C18.sum()), "sin_dato": float(f.FEX_C18[f.ref_ing.isna() | f.sec.isna()].sum()),
              "fuera": float(f.FEX_C18[f.ref_ing > techo * 1.05].sum()),
              "por_redondeo": float(f.FEX_C18[(f.ref_ing > techo) & (f.ref_ing <= techo * 1.05)].sum())}
    f = f[f.ref_ing.notna() & f.sec.notna() & (f.ref_ing <= techo * 1.05)].copy()
    ca = pd.read_csv(G / "caracteristicas_generales_seguridad_social_en_salud_y_educacion.csv", sep=";", low_memory=False,
                     usecols=K + ["ORDEN", "P3271", "P6040", "P3042", "P6050", "P6080", "P6100"])
    h = pd.read_csv(G / "datos_del_hogar_y_la_vivienda.csv", sep=";", low_memory=False)
    h = h[K + ["P4030S1A1", "P5090", "P6008"] + [f"P5222S{i}" for i in range(1, 12)]]
    oi = pd.read_csv(G / "otros_ingresos_e_impuestos.csv", sep=";", low_memory=False,
                     usecols=K + ["ORDEN", "P7500S1", "P7500S2", "P7510S1", "P7510S2", "P7510S3"])
    mi = pd.read_csv(G / "migracion.csv", sep=";", low_memory=False, usecols=K + ["ORDEN", "P3373"])
    d = f.merge(ca, on=K + ["ORDEN"], how="left").merge(h, on=K, how="left").merge(oi, on=K + ["ORDEN"], how="left").merge(mi, on=K + ["ORDEN"], how="left")
    P = {"corriente": 1, "ahorros": 2, "cdt": 3, "cred_viv": 4, "cred_veh": 5, "libre": 6, "tc": 7, "movil": 11}
    for k, v in P.items(): d[k] = d[f"P5222S{v}"] == 1
    d["cuenta"] = d.corriente | d.ahorros
    d["credito"] = d.cred_viv | d.cred_veh | d.libre | d.tc | d.cdt
    d["n_prod"] = d[list(P)].sum(axis=1)
    d["seg"] = np.select([d.n_prod == 0, d.movil & ~d.cuenta & ~d.credito, d.cuenta & ~d.movil & ~d.credito, d.cuenta & d.movil & ~d.credito, d.credito & ~d.movil],
                         ["Sin productos", "Solo billetera", "Solo banco tradicional", "Banco + billetera", "Crédito sin billetera"], "Crédito + billetera")
    reg = {11: "Bogotá", 5: "Antioquia", 76: "Valle del Cauca"}
    for k in [8, 13, 20, 23, 44, 47, 70, 88]: reg[k] = "Caribe"
    for k in [15, 17, 25, 41, 63, 66, 73]: reg[k] = "Centro y Eje Cafetero"
    for k in [54, 68]: reg[k] = "Santanderes"
    for k in [19, 27, 52]: reg[k] = "Pacífico"
    d["region"] = d.DPTO.map(reg).fillna("Orinoquía y Amazonía")
    r2 = d.RAMA2D_R4
    cats = [
        {"id": "quien", "nombre": "Quién es", "cuenta": "Sexo, edad, educación, autorreconocimiento étnico y si es jefe(a) de su hogar."},
        {"id": "donde", "nombre": "Dónde vive", "cuenta": "Región, zona rural o cabecera y estrato de la vivienda."},
        {"id": "vivienda", "nombre": "Su vivienda y su hogar", "cuenta": "Si la vivienda es propia, la está pagando o es arrendada."},
        {"id": "vida", "nombre": "Cómo se gana la vida", "cuenta": "Sector, dónde trabaja, si trabaja solo, si su negocio está registrado y si cotiza a pensión."},
        {"id": "otros", "nombre": "Otros ingresos y origen", "cuenta": "Remesas, ayudas, arriendos o pensiones que recibe, y si nació en otro país."},
        {"id": "productos", "nombre": "Qué productos tiene el hogar", "cuenta": "Productos financieros que usa alguien del hogar. Con esto se arman los segmentos."},
    ]
    I = dist("quien", "Sexo", None, [("Hombres", lambda x: x.P3271 == 1), ("Mujeres", lambda x: x.P3271 == 2)])
    I += dist("quien", "Edad", None, [("Menos de 35 años", lambda x: x.P6040 < 35), ("35 a 54", lambda x: x.P6040.between(35, 54)), ("55 o más", lambda x: x.P6040 >= 55)])
    I += dist("quien", "Educación", None, [("Primaria o menos", lambda x: x.P3042.isin([1, 2, 3])), ("Bachillerato", lambda x: x.P3042.isin([4, 5, 6])), ("Técnica o tecnológica", lambda x: x.P3042.isin([7, 8, 9])), ("Universitaria o posgrado", lambda x: x.P3042.isin([10, 11, 12, 13]))])
    I += [{"cat": "quien", "t": "Se reconoce afrodescendiente, negro(a) o mulato(a)", "f": lambda x: x.P6080 == 5},
          {"cat": "quien", "t": "Se reconoce indígena", "f": lambda x: x.P6080 == 1},
          {"cat": "quien", "t": "Es jefe(a) de su hogar", "f": lambda x: x.P6050 == 1}]
    I += dist("donde", "Región", None, [(r, (lambda x, r=r: x.region == r)) for r in ["Bogotá", "Antioquia", "Valle del Cauca", "Caribe", "Centro y Eje Cafetero", "Santanderes", "Pacífico", "Orinoquía y Amazonía"]])
    I += [{"cat": "donde", "t": "Vive en zona rural (resto)", "f": lambda x: x.CLASE == 2}]
    I += dist("donde", "Estrato", None, [("Estrato 1", lambda x: x.P4030S1A1 == 1), ("Estrato 2", lambda x: x.P4030S1A1 == 2), ("Estrato 3", lambda x: x.P4030S1A1 == 3), ("Estrato 4 o más", lambda x: x.P4030S1A1.between(4, 6))])
    I += dist("vivienda", "La vivienda es", None, [("Propia, pagada", lambda x: x.P5090 == 1), ("Propia, la están pagando", lambda x: x.P5090 == 2), ("En arriendo", lambda x: x.P5090 == 3), ("Otra (usufructo, posesión, colectiva)", lambda x: x.P5090.isin([4, 5, 6, 7]))])
    I += dist("vida", "Posición", None, [("Cuenta propia", lambda x: x.P6430 == 4), ("Patrón o empleador", lambda x: x.P6430 == 5)])
    I += dist("vida", "Sector", None, [("Comercio", lambda x: x.RAMA2D_R4.between(45, 47)), ("Servicios", lambda x: x.RAMA2D_R4 >= 49), ("Industria", lambda x: x.RAMA2D_R4.between(10, 33)), ("Construcción", lambda x: x.RAMA2D_R4.between(41, 43)), ("Agro y minería", lambda x: x.RAMA2D_R4 <= 9)])
    I += dist("vida", "Dónde trabaja", None, [("En su vivienda", lambda x: x.P6880 == 1), ("Local fijo u oficina", lambda x: x.P6880 == 7), ("En la calle, kiosco o vehículo", lambda x: x.P6880.isin([3, 4, 6])), ("Puerta a puerta u otras viviendas", lambda x: x.P6880.isin([2, 5])), ("Campo, obra o mina", lambda x: x.P6880.isin([8, 9, 10]))])
    I += [{"cat": "vida", "t": "Trabaja solo", "f": lambda x: x.P3069 == 1},
          {"cat": "vida", "t": "Tiene empleados o ayudantes", "f": lambda x: x.P1800 == 1},
          {"cat": "vida", "t": "Su negocio tiene RUT", "f": lambda x: x.P3562 == 1},
          {"cat": "vida", "t": "Lleva contabilidad", "f": lambda x: x.P6775 == 1},
          {"cat": "vida", "t": "Su negocio está en Cámara de Comercio", "f": lambda x: x.P3067 == 1},
          {"cat": "vida", "t": "Cotiza a pensión", "f": lambda x: x.P6920 == 1},
          {"cat": "vida", "t": "Salud por régimen contributivo", "f": lambda x: x.P6100 == 1}]
    I += [{"cat": "otros", "t": "Recibió plata de otros hogares en Colombia", "f": lambda x: x.P7510S1 == 1},
          {"cat": "otros", "t": "Recibió remesas del exterior", "f": lambda x: x.P7510S2 == 1},
          {"cat": "otros", "t": "Recibió ayudas en dinero de instituciones", "f": lambda x: x.P7510S3 == 1},
          {"cat": "otros", "t": "Recibe arriendos", "f": lambda x: x.P7500S1 == 1},
          {"cat": "otros", "t": "Recibe pensión", "f": lambda x: x.P7500S2 == 1},
          {"cat": "otros", "t": "Nació en otro país", "f": lambda x: x.P3373 == 3}]
    I += [{"cat": "productos", "t": t, "f": (lambda x, k=k: x[k]), "def": True} for t, k in [("Cuenta de ahorros", "ahorros"), ("Cuenta corriente", "corriente"), ("Billetera (Nequi, Daviplata, etc.)", "movil"), ("Tarjeta de crédito", "tc"), ("Crédito de libre inversión", "libre"), ("Crédito de vivienda", "cred_viv"), ("Crédito de vehículo", "cred_veh"), ("CDT", "cdt")]]
    W = "FEX_C18"
    med = [("Edad mediana", lambda x: wmed(x.P6040, x[W])), ("Ganancia mensual mediana", lambda x: wmed(x.INGLABO, x[W])),
           ("Horas de trabajo a la semana (mediana)", lambda x: wmed(x.P6800, x[W])), ("Personas en el hogar (mediana)", lambda x: wmed(x.P6008, x[W]))]
    orden = ["Sin productos", "Solo billetera", "Solo banco tradicional", "Banco + billetera", "Crédito sin billetera", "Crédito + billetera"]
    out = {}
    for nombre, cod in [("cuenta_propia", 4), ("patrones", 5)]:
        x = d[d.P6430 == cod]
        I2 = [i for i in I if i.get("grupo") != "Posición"]
        if cod == 4:  # RUT, Cámara y contabilidad solo se preguntan a quien declara tener un negocio (10 % de cuenta propia)
            I2 = [i for i in I2 if i["t"] not in ("Su negocio tiene RUT", "Su negocio está en Cámara de Comercio", "Lleva contabilidad")]
        else:  # constantes por definición en patrones
            I2 = [i for i in I2 if i["t"] not in ("Trabaja solo", "Tiene empleados o ayudantes")]
        out[nombre] = con_fuera(x, W, "seg", "Sin productos", orden, cats, I2, med, "Sin productos financieros en el hogar (no se miden)")
    out["filtro"] = {k: round(v) for k, v in filtro.items()}
    out["patrones"]["nota_registro"] = "RUT, Cámara de Comercio y contabilidad solo se preguntan a quien declara tener un negocio (83 % de los patrones); el porcentaje es sobre todos los patrones del segmento."
    return out

# ---------------------------------------------------------------- EMICRON
def emicron(cruce=False):
    D = B / "datos" / "emicron_2025"
    K = ["DIRECTORIO", "SECUENCIA_P", "SECUENCIA_ENCUESTA"]
    rd = lambda n, drop=True: pd.read_csv(D / n, sep=None, engine="python").drop(columns=(["CLASE_TE", "COD_DEPTO", "AREA", "F_EXP"] if drop else []))
    d = rd("Módulo de identificación.csv", False)
    for n in ["Módulo de inclusión financiera.csv", "Módulo de TIC.csv", "Módulo de características del micronegocio.csv",
              "Módulo de emprendimiento.csv", "Módulo de sitio o ubicación.csv", "Módulo personal ocupado (propietario(a)).csv"]:
        d = d.merge(rd(n), on=K, how="left")
    d = d.merge(pd.read_csv(D / "Módulo de ventas o ingresos.csv", sep=None, engine="python")[K + ["VENTAS_MES_ANTERIOR", "P3072"]], on=K, how="left").copy()
    d["f_transfer"] = d.P1764_3 == 1; d["f_tarjeta"] = (d.P1764_5 == 1) | (d.P1764_6 == 1)
    d["f_banca"] = d.P1006_2 == 1; d["f_ahorro"] = d.P1771 == 1; d["f_credito"] = d.P1569 == 1; d["f_online"] = d.P1006_7 == 1
    d["indice"] = d[["f_transfer", "f_tarjeta", "f_banca", "f_ahorro", "f_credito", "f_online"]].sum(axis=1)
    d["seg"] = np.select([d.indice == 0, d.indice.between(1, 2), d.indice == 3], ["Solo efectivo", "Digital básico", "Digital intermedio"], "Digital amplio")
    if cruce:
        # Cruce con la GEIH 2025: la EMICRON sale de la muestra de la GEIH. Mismo DIRECTORIO, SECUENCIA_P y
        # ORDEN (= SECUENCIA_ENCUESTA); el mes de referencia de la EMICRON es el mes siguiente a la entrevista GEIH.
        g = pd.read_csv(B / "datos" / "geih_2025_cruce" / "duenos_productos.csv")
        g = g.drop(columns=["MES_REF", "FEX_C18", "P6430", "RAMA2D_R4"], errors="ignore").rename(columns={"ORDEN": "SECUENCIA_ENCUESTA"})
        total = d.F_EXP.sum()
        d = d.merge(g, on=K, how="inner").copy()
        d["F_EXP"] = d.F_EXP * total / d.F_EXP.sum()  # se reescala al total de micronegocios de la EMICRON
        Pp = {"corriente": 1, "ahorros": 2, "cdt": 3, "cred_viv": 4, "cred_veh": 5, "libre": 6, "tc": 7, "movil": 11}
        for k, v in Pp.items(): d["h_" + k] = d[f"P5222S{v}"] == 1
        cuenta = d.h_corriente | d.h_ahorros
        credito = d.h_cred_viv | d.h_cred_veh | d.h_libre | d.h_tc | d.h_cdt
        d["seg"] = np.select([~(cuenta | credito | d.h_movil), d.h_movil & ~cuenta & ~credito, cuenta & ~d.h_movil & ~credito, cuenta & d.h_movil & ~credito],
                             ["Sin productos", "Solo billetera", "Solo banco tradicional", "Banco + billetera"], "Con crédito o CDT")
    area = pd.to_numeric(d.AREA, errors="coerce")
    ciudad = {11: "Bogotá", 5: "Medellín y área metropolitana", 76: "Cali y área metropolitana", 8: "Barranquilla y área metropolitana", 68: "Bucaramanga y área metropolitana"}
    d["ciudad"] = area.map(ciudad).fillna("Otras 19 ciudades")
    cats = [
        {"id": "quien", "nombre": "Quién es el dueño(a)", "cuenta": "Sexo y edad. La EMICRON pública no trae su nivel educativo."},
        {"id": "donde", "nombre": "Dónde está el negocio", "cuenta": "Ciudad, dónde funciona (casa, local, calle, puerta a puerta) y si el local es propio o arrendado."},
        {"id": "negocio", "nombre": "Qué negocio es", "cuenta": "Sector, años funcionando, si tiene ayudantes, si está registrado y si el dueño paga salud o pensión."},
        {"id": "origen", "nombre": "Por qué y con qué empezó", "cuenta": "Motivo para montar el negocio y de dónde salió la plata para empezarlo."},
        {"id": "conexion", "nombre": "Cómo se conecta", "cuenta": "Celular, computador, internet, redes y para qué usa internet en el negocio."},
        {"id": "pago", "nombre": "Cómo le pagan", "cuenta": "Formas de pago que acepta. Transferencias y tarjeta definen los segmentos."},
        {"id": "ahorro", "nombre": "Cómo ahorra y se endeuda", "cuenta": "Dónde ahorró y a quién le pidió prestado para el negocio en el último año."},
    ]
    I = dist("quien", "Sexo del dueño(a)", None, [("Hombres", lambda x: x.P35 == 1), ("Mujeres", lambda x: x.P35 == 2)])
    I += dist("quien", "Edad", None, [("Menos de 35 años", lambda x: x.P241 < 35), ("35 a 54", lambda x: x.P241.between(35, 54)), ("55 o más", lambda x: x.P241 >= 55)])
    I += dist("donde", "Ciudad", None, [(c, (lambda x, c=c: x.ciudad == c)) for c in ["Bogotá", "Medellín y área metropolitana", "Cali y área metropolitana", "Barranquilla y área metropolitana", "Bucaramanga y área metropolitana", "Otras 19 ciudades"]])
    I += dist("donde", "Dónde funciona", None, [("En la vivienda", lambda x: x.P3053 == 1), ("Local, tienda u oficina", lambda x: x.P3053 == 2), ("Puerta a puerta", lambda x: x.P3053 == 3), ("Ambulante o en la calle", lambda x: x.P3053 == 4), ("En un vehículo", lambda x: x.P3053 == 5), ("Obra, finca u otro", lambda x: x.P3053.isin([6, 7, 8]))])
    I += [{"cat": "donde", "t": "Paga arriendo por el sitio del negocio", "f": lambda x: x.P3055 == 3},
          {"cat": "donde", "t": "El negocio es visible al público", "f": lambda x: x.P469 == 1}]
    I += dist("negocio", "Sector", None, [("Comercio", lambda x: x.GRUPOS4 == 3), ("Servicios", lambda x: x.GRUPOS4 == 4), ("Industria", lambda x: x.GRUPOS4 == 2), ("Agro", lambda x: x.GRUPOS4 == 1)])
    I += dist("negocio", "Tiempo funcionando", None, [("Menos de 3 años", lambda x: x.P639.isin([1, 2])), ("3 a 10 años", lambda x: x.P639.isin([3, 4])), ("10 años o más", lambda x: x.P639 == 5)])
    I += dist("negocio", "Cuántas personas trabajan en el negocio", None, [("Solo el dueño(a)", lambda x: x.P3091 == 1), ("2 personas", lambda x: x.P3091 == 2), ("3 o más personas", lambda x: x.P3091 >= 3)])
    I += [
          {"cat": "negocio", "t": "Tiene RUT", "f": lambda x: x.P1633 == 1},
          {"cat": "negocio", "t": "Registrado en Cámara de Comercio", "f": lambda x: x.P1055 == 1},
          {"cat": "negocio", "t": "El dueño pagó salud o pensión el mes pasado", "f": lambda x: x.P3088 == 1},
          {"cat": "negocio", "t": "Tiene nombre comercial", "f": lambda x: x.P3035 == 1}]
    I += dist("origen", "Por qué lo montó", None, [("No tenía otra opción de ingresos", lambda x: x.P3051.isin([1, 6])), ("Vio una oportunidad de negocio", lambda x: x.P3051 == 2), ("Para complementar el ingreso", lambda x: x.P3051 == 4), ("Para ejercer su oficio o profesión", lambda x: x.P3051 == 5), ("Tradición familiar o herencia", lambda x: x.P3051 == 3)])
    I += dist("origen", "Con qué plata empezó", None, [("Ahorros personales", lambda x: x.P3052 == 1), ("Préstamo de familiares", lambda x: x.P3052 == 2), ("Préstamo bancario", lambda x: x.P3052 == 3), ("Prestamista", lambda x: x.P3052 == 4), ("No necesitó plata", lambda x: x.P3052 == 6)])
    I += [{"cat": "conexion", "t": "Usa celular en el negocio", "f": lambda x: x.P976 == 1},
          {"cat": "conexion", "t": "Usa smartphone en el negocio", "f": lambda x: x.P978 > 0},
          {"cat": "conexion", "t": "Usa computador en el negocio", "f": lambda x: (x.P1087.fillna(0) + x.P1088.fillna(0)) > 0},
          {"cat": "conexion", "t": "Usa internet en el negocio", "f": lambda x: x.P2524 == 1},
          {"cat": "conexion", "t": "Tiene redes sociales del negocio", "f": lambda x: x.P1559 == 1},
          {"cat": "conexion", "t": "Tiene página web", "f": lambda x: x.P2532 == 1},
          {"cat": "conexion", "t": "Usa aplicaciones", "f": lambda x: x.P1006_8 == 1},
          {"cat": "conexion", "t": "Usa chat o mensajería con clientes o proveedores", "f": lambda x: x.P1006_13 == 1},
          {"cat": "conexion", "t": "Usa banca por internet", "f": lambda x: x.f_banca, "def": True},
          {"cat": "conexion", "t": "Compra a proveedores por internet", "f": lambda x: x.P1006_6 == 1},
          {"cat": "conexion", "t": "Vende por internet", "f": lambda x: x.f_online, "def": True}]
    I += [{"cat": "pago", "t": "Acepta efectivo", "f": lambda x: x.P1764_1 == 1},
          {"cat": "pago", "t": "Acepta transferencias o pagos por internet", "f": lambda x: x.f_transfer, "def": True},
          {"cat": "pago", "t": "Acepta tarjeta débito o crédito", "f": lambda x: x.f_tarjeta, "def": True},
          {"cat": "pago", "t": "Vende con factura a 15, 30 o más días", "f": lambda x: x.P1764_4 == 1}]
    I += [{"cat": "ahorro", "t": "Ahorró en banco o entidad financiera", "f": lambda x: x.f_ahorro, "def": True},
          {"cat": "ahorro", "t": "Ahorró en cooperativa o fondo de empleados", "f": lambda x: x.P1771 == 2},
          {"cat": "ahorro", "t": "Ahorró en natillera o cadena", "f": lambda x: x.P1771 == 3},
          {"cat": "ahorro", "t": "Ahorró en su casa", "f": lambda x: x.P1771 == 6},
          {"cat": "ahorro", "t": "Pidió crédito a banco o cooperativa", "f": lambda x: x.f_credito, "def": True},
          {"cat": "ahorro", "t": "Pidió crédito a proveedores", "f": lambda x: x.P1569 == 2},
          {"cat": "ahorro", "t": "Pidió crédito a una ONG de microcrédito", "f": lambda x: x.P1569 == 4},
          {"cat": "ahorro", "t": "Pidió al gota a gota", "f": lambda x: x.P1569 == 5},
          {"cat": "ahorro", "t": "Pidió prestado a familia o amigos", "f": lambda x: x.P1569 == 6}]
    W = "F_EXP"
    if cruce:
        for it in I: it["def"] = False
        cats = cats + [{"id": "productos", "nombre": "Qué productos financieros hay en su hogar", "cuenta": "Productos que usa alguien del hogar del dueño, según la GEIH. Con esto se arman los grupos."},
                       {"id": "digital", "nombre": "Cuánto usa lo digital en el negocio", "cuenta": "Cuántos de seis usos financieros digitales tiene el negocio, según la EMICRON."}]
        I += [{"cat": "productos", "t": t, "f": (lambda x, k=k: x["h_" + k]), "def": True} for t, k in [("Cuenta de ahorros", "ahorros"), ("Cuenta corriente", "corriente"), ("Billetera (Nequi, Daviplata, etc.)", "movil"), ("Tarjeta de crédito", "tc"), ("Crédito de libre inversión", "libre"), ("Crédito de vivienda", "cred_viv"), ("Crédito de vehículo", "cred_veh"), ("CDT", "cdt")]]
        I += dist("digital", "Usos financieros digitales del negocio (de 6)", None, [("Ninguno: solo efectivo", lambda x: x.indice == 0), ("1 o 2", lambda x: x.indice.between(1, 2)), ("3", lambda x: x.indice == 3), ("4 o más", lambda x: x.indice >= 4)])
        med = [("Edad mediana del dueño(a)", lambda x: wmed(x.P241, x[W])), ("Ventas al mes (mediana)", lambda x: wmed(x.VENTAS_MES_ANTERIOR, x[W])),
               ("Lo que le deja el negocio al mes (mediana)", lambda x: wmed(x.P3072, x[W])),
               ("Usos financieros digitales del negocio (promedio, de 6)", lambda x: round(float((x.indice * x[W]).sum() / x[W].sum()), 1))]
        res = con_fuera(d, W, "seg", "Sin productos", ["Sin productos", "Solo billetera", "Solo banco tradicional", "Banco + billetera", "Con crédito o CDT"], cats, I, med,
                        "Sin productos financieros en el hogar (no se miden)")
        res["actividades"] = actividades(d[d.seg != "Sin productos"], W, "seg", [x["nombre"] for x in res["segmentos"]], {**{x["nombre"]: x["abs"] for x in res["segmentos"]}, "__todos__": res["universo"]["abs"]})
        res["cruce"] = {"n_cruzados": int(len(d)), "n_emicron": 53624, "nota": "Se cruzan los micronegocios de la EMICRON 2025 con la GEIH 2025 (mismo hogar y persona; la EMICRON se refiere al mes siguiente a la entrevista de la GEIH). No se cruzan los de enero, que vienen de la GEIH de diciembre de 2024. Los factores de expansión se reescalan al total de micronegocios de la EMICRON."}
        return res
    med = [("Edad mediana del dueño(a)", lambda x: wmed(x.P241, x[W])), ("Ventas al mes (mediana)", lambda x: wmed(x.VENTAS_MES_ANTERIOR, x[W])),
           ("Lo que le deja el negocio al mes (mediana)", lambda x: wmed(x.P3072, x[W]))]
    ga = pd.read_csv(B / "datos" / "geih_2025_cruce" / "duenos_productos.csv")[["DIRECTORIO", "SECUENCIA_P", "ORDEN", "RAMA4D_R4"]].rename(columns={"ORDEN": "SECUENCIA_ENCUESTA"})
    ga = ga.drop_duplicates(K)
    res = con_fuera(d, W, "seg", "Solo efectivo", ["Solo efectivo", "Digital básico", "Digital intermedio", "Digital amplio"], cats, I, med, "Solo efectivo: ningún uso financiero digital (no se miden)")
    da = d.merge(ga, on=K, how="left")
    res["actividades"] = actividades(da[da.seg != "Solo efectivo"], W, "seg", [x["nombre"] for x in res["segmentos"]], {**{x["nombre"]: x["abs"] for x in res["segmentos"]}, "__todos__": res["universo"]["abs"]})
    return res

if __name__ == "__main__":
    res = {"findex": findex(sys.argv[1]), "geih": geih(), "emicron": emicron(), "micro_cruce": emicron(cruce=True)}
    OUT.mkdir(exist_ok=True)
    (OUT / "fichas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for k in ["findex", "emicron", "micro_cruce"]:
        print(k, [(s["nombre"], s["pct"], s["abs"], s["n"]) for s in res[k]["segmentos"]])
    for k in ["cuenta_propia", "patrones"]:
        print(k, [(s["nombre"], s["pct"], s["abs"], s["n"]) for s in res["geih"][k]["segmentos"]])
    print(res["geih"]["filtro"], res["findex"]["universo"], res["findex"]["fuera"])
