"""Agrupación natural (clustering) de las personas de la pequeña empresa (universo de
segmentar_pequena.py: 192 casos de 2025, 15.242 personas al mes) según cómo trabajan y cómo viven.

Variables (GEIH 2025): módulos de ocupados, características generales, vivienda y hogar, otros
ingresos y migración. Método: distancia de Gower (mezcla variables numéricas y de categorías) y
k-medoides (PAM). Se prueba de 3 a 8 grupos y se elige el número con mejor silueta entre las
soluciones cuyo grupo más chico tenga al menos 15 casos.

Salidas: resultados/grupos_naturales_tamano.csv, resultados/grupos_naturales_perfil.csv,
resultados/grupos_naturales_personas.csv
"""
import warnings
from pathlib import Path

import os
import numpy as np
import pandas as pd
from sklearn.metrics import silhouette_score

warnings.filterwarnings("ignore")
BASE = Path(__file__).resolve().parents[1]
CRUDO = BASE / "datos" / "geih-crudo"
SALIDA = BASE / "resultados"
LLAVE_P = ["DIRECTORIO", "SECUENCIA_P", "ORDEN"]
MIN_CASOS = 15
# UNIVERSO y PREFIJO en el entorno permiten correr lo mismo sobre otro universo (por ejemplo, la
# microempresa: UNIVERSO=micro_2025_personas.csv PREFIJO=micro) sin tocar los archivos de la pequeña.
UNIVERSO = os.environ.get("UNIVERSO", "segmentos_pequena_2025_personas.csv")
PREFIJO = os.environ.get("PREFIJO", "grupos_naturales")
# Con más de MAX_PAM casos la matriz completa de distancias no cabe en memoria: se usa CLARA
# (k-medoides sobre muestras, y cada persona va al medoide más cercano).
MAX_PAM = 4000


def leer(mes, modulo, cols):
    df = pd.read_csv(CRUDO / mes / f"{modulo}.csv", sep=";", low_memory=False,
                     usecols=lambda c: c in cols)
    return df.assign(mes_encuesta=mes)


def armar_base():
    p = pd.read_csv(SALIDA / UNIVERSO)
    extra = []
    for mes in sorted(p["mes_encuesta"].unique()):
        ca = leer(mes, "caracteristicas", LLAVE_P + ["P6050", "P6070", "P6100"])
        ho = leer(mes, "hogar", ["DIRECTORIO", "SECUENCIA_P", "P4005", "P4030S1A1", "P5090", "P6008",
                                 "P5222S3", "P5222S4", "P5222S5", "P5222S7"])
        oi = leer(mes, "otros_ingresos", LLAVE_P + ["P7495", "P7500S1", "P7500S2", "P7505", "P7510S5", "P3367", "P3370", "P3371"])
        mi = leer(mes, "migracion", LLAVE_P + ["P3373"])
        x = p[p["mes_encuesta"] == mes][LLAVE_P + ["mes_encuesta"]]
        x = x.merge(ca, on=LLAVE_P + ["mes_encuesta"], how="left")
        x = x.merge(ho.drop_duplicates(["DIRECTORIO", "SECUENCIA_P"]), on=["DIRECTORIO", "SECUENCIA_P", "mes_encuesta"], how="left")
        x = x.merge(oi, on=LLAVE_P + ["mes_encuesta"], how="left").merge(mi, on=LLAVE_P + ["mes_encuesta"], how="left")
        extra.append(x)
    return p.merge(pd.concat(extra), on=LLAVE_P + ["mes_encuesta"], how="left")


def variables(d):
    """Devuelve (numéricas, binarias) con nombres legibles y su variable de origen."""
    si = lambda col, v=1: (d[col] == v).astype(float).where(d[col].notna())  # noqa: E731
    # P5222Sx son casillas de selección múltiple: vacío = el hogar no tiene el producto.
    marca = lambda col: (d[col] == 1).astype(float).where(d["P5090"].notna())  # noqa: E731
    # P7500Sx solo se pregunta si P7495=1; P7510Sx solo si P7505=1. Si la filtro es "No", es 0.
    filtro = lambda col, f: (d[col] == 1).astype(float).where(d[f].isin([1, 2])).where(~((d[f] == 1) & d[col].isin([9]) | (d[f] == 1) & d[col].isna()))  # noqa: E731
    estrato = d["P4030S1A1"].where(d["P4030S1A1"].between(1, 6))
    num = pd.DataFrame({
        "Edad (P6040)": d["P6040"],
        "Ganancia mensual, log (P6750/P550)": np.log1p(d["ganancia_anual"].clip(lower=0) / 12),
        "Trabajadores pagados, log (P1801S1)": np.log1p(d["P1801S1"].fillna(0)),
        "Antigüedad en años (P6426)": d["P6426"] / 12,
        "Horas a la semana (P6800)": d["P6800"],
        "Personas en el hogar (P6008)": d["P6008"],
        "Estrato de la vivienda (P4030S1A1)": estrato,
        "Nivel educativo (P3042)": d["P3042"],
    })
    binv = pd.DataFrame({
        "Unipersonal, sin empleados (P6430/P1801S1)": (d["nivel1"] == "Unipersonal").astype(float),
        "Sector comercio (RAMA2D_R4)": (d["sector_decreto_957"] == "comercio").astype(float),
        "Sector servicios (RAMA2D_R4)": (d["sector_decreto_957"] == "servicios").astype(float),
        "Sector manufactura, construcción o agro (RAMA2D_R4)": (d["sector_decreto_957"] == "manufactura").astype(float),
        "Cobra por honorarios (P6765=1)": si("P6765", 1),
        "Trabaja en local fijo u oficina (P6880=7)": si("P6880", 7),
        "Trabaja en su vivienda (P6880=1)": si("P6880", 1),
        "Negocio con registro mercantil (P3067=1)": si("P3067", 1),
        "Decide qué vender con socios (P3048=2)": si("P3048", 2),
        "Mujer (P3271=2)": si("P3271", 2),
        "Vive en pareja (P6070=1,2,3)": d["P6070"].isin([1, 2, 3]).astype(float).where(d["P6070"].notna()),
        "Jefe(a) de hogar (P6050=1)": si("P6050", 1),
        "Salud régimen contributivo (P6100=1)": si("P6100", 1),
        "Cotiza a pensión (P6920=1)": si("P6920", 1),
        "Vive en apartamento (P4005=2)": si("P4005", 2),
        "Vivienda propia pagada (P5090=1)": si("P5090", 1),
        "Vivienda propia pagando (P5090=2)": si("P5090", 2),
        "Vive en arriendo (P5090=3)": si("P5090", 3),
        "Hogar con tarjeta de crédito (P5222S7)": marca("P5222S7"),
        "Hogar con crédito de vivienda (P5222S4)": marca("P5222S4"),
        "Hogar con CDT (P5222S3)": marca("P5222S3"),
        "Recibe arriendos (P7500S1=1)": filtro("P7500S1", "P7495"),
        "Recibe pensión (P7500S2=1)": filtro("P7500S2", "P7495"),
        "Recibe intereses o dividendos (P7510S5=1)": filtro("P7510S5", "P7505"),
        "Es propietario de inmuebles (P3367=1)": si("P3367", 1),
        "Pagó impuesto de vehículo (P3370=1)": si("P3370", 1),
        "Pagó impuesto de renta (P3371=1)": si("P3371", 1),
        "Nació en otro municipio (P3373=2)": si("P3373", 2),
        "Nació en otro país (P3373=3)": si("P3373", 3),
        "Vive en Bogotá (DPTO=11)": (d["DPTO"] == 11).astype(float),
        "Independiente por autonomía o flexibilidad (P1879=3,4)": d["P1879"].isin([3, 4]).astype(float).where(d["P1879"].notna()),
        "Independiente porque empezó su negocio (P1879=6,7)": d["P1879"].isin([6, 7]).astype(float).where(d["P1879"].notna()),
        "Independiente por necesidad (P1879=1,2)": d["P1879"].isin([1, 2]).astype(float).where(d["P1879"].notna()),
    })
    return num, binv


def gower(num, binv, filas=None, cols=None, rangos=None):
    """Distancia de Gower entre las filas `filas` y las filas `cols` (por defecto, todas contra todas).
    Los rangos de las variables numéricas salen de toda la base, para que las distancias sean comparables."""
    filas = np.arange(len(num)) if filas is None else np.asarray(filas)
    cols = filas if cols is None else np.asarray(cols)
    tot = np.zeros((len(filas), len(cols)))
    cnt = np.zeros((len(filas), len(cols)))
    for c in num:
        v = num[c].to_numpy(float)
        rango = (rangos or {}).get(c) or (np.nanmax(v) - np.nanmin(v)) or 1
        dif = np.abs(v[filas][:, None] - v[cols][None, :]) / rango
        ok = ~np.isnan(dif)
        tot += np.where(ok, dif, 0)
        cnt += ok
    for c in binv:
        v = binv[c].to_numpy(float)
        a, b = v[filas], v[cols]
        dif = (a[:, None] != b[None, :]).astype(float)
        ok = ~(np.isnan(a)[:, None] | np.isnan(b)[None, :])
        tot += np.where(ok, dif, 0)
        cnt += ok
    return tot / np.maximum(cnt, 1)


def clara(num, binv, w, k, muestras=5, tam=2500, semilla=0):
    """k-medoides para bases grandes: PAM sobre muestras (con probabilidad proporcional al factor de
    expansión) y cada persona al medoide más cercano. Se queda con la solución de menor costo ponderado."""
    rng = np.random.default_rng(semilla)
    p = w / w.sum()
    mejor = None
    for m in range(muestras):
        idx = rng.choice(len(num), tam, replace=False, p=p)
        Dm = gower(num, binv, idx)
        lab_m, _ = min((pam(Dm, k, s) for s in range(8)), key=lambda r: r[1])
        meds = np.array([idx[np.where(lab_m == j)[0][Dm[np.ix_(lab_m == j, lab_m == j)].sum(1).argmin()]] for j in range(k)])
        Dall = np.vstack([gower(num, binv, ch, meds) for ch in np.array_split(np.arange(len(num)), 20)])
        lab = Dall.argmin(1)
        costo = (Dall.min(1) * w).sum()
        if mejor is None or costo < mejor[1]:
            mejor = (lab, costo, meds)
    return mejor


def pam(D, k, semilla):
    rng = np.random.default_rng(semilla)
    med = rng.choice(len(D), k, replace=False)
    for _ in range(100):
        lab = D[:, med].argmin(1)
        nuevo = np.array([np.where(lab == j)[0][D[np.ix_(lab == j, lab == j)].sum(1).argmin()] for j in range(k)])
        if set(nuevo) == set(med):
            break
        med = nuevo
    lab = D[:, med].argmin(1)
    return lab, D[np.arange(len(D)), med[lab]].sum()


def main():
    d = armar_base()
    d["w"] = d["FEX_C18"] / 12
    num, binv = variables(d)
    grande = len(d) > MAX_PAM
    mejores = {}
    if grande:
        # Silueta sobre una submuestra fija de 3.000 personas (la silueta completa no cabe en memoria)
        sub = np.random.default_rng(1).choice(len(d), 3000, replace=False)
        Ds = gower(num, binv, sub)
        for k in range(3, 9):
            lab, costo, meds = clara(num, binv, d["w"].to_numpy(), k)
            tam = np.bincount(lab, minlength=k)
            sil = silhouette_score(Ds, lab[sub], metric="precomputed")
            mejores[k] = (lab, sil, tam.min())
            pes = pd.Series(d["w"].values).groupby(lab).sum()
            print(f"k={k}: silueta {sil:.3f}, grupo más chico {tam.min()} casos, "
                  f"personas por grupo {sorted((pes / 1e3).round().astype(int).tolist(), reverse=True)} mil", flush=True)
    else:
        D = gower(num, binv)
        for k in range(3, 9):
            lab, costo = min((pam(D, k, s) for s in range(30)), key=lambda r: r[1])
            tam = np.bincount(lab)
            sil = silhouette_score(D, lab, metric="precomputed")
            mejores[k] = (lab, sil, tam.min())
            print(f"k={k}: silueta {sil:.3f}, grupo más chico {tam.min()} casos")
    validos = {k: v for k, v in mejores.items() if v[2] >= MIN_CASOS}
    # Las siluetas de k=3..8 salen casi empatadas (0,10-0,12): no hay una k "verdadera".
    # Se propone k=6 (silueta 0,110 frente a 0,117 de k=3, todos los grupos con 18+ casos)
    # porque separa perfiles de vida distintos. K=n en el entorno cambia la k.
    k = int(os.environ.get("K", 6))
    if k not in validos:
        print(f"Aviso: con k={k} hay un grupo con menos de {MIN_CASOS} casos")
    lab = mejores[k][0]
    base = SALIDA / "grupos_naturales_base192.csv"
    if PREFIJO == "grupos_naturales" and base.exists() and not os.environ.get("REAGRUPAR"):
        # Grupos fijos: los 6 grupos se definieron con los 192 casos del universo original.
        # Al sumar a quienes quedaban hasta 5 % por debajo del piso (tolerancia por redondeo,
        # ver analisis_anual.py), un k-medoides desde cero reordena los grupos aunque solo
        # entren 10 casos: señal de que los grupos son frágiles. Para no cambiar los retratos,
        # los 192 conservan su grupo y cada caso nuevo va al grupo de la persona tipo (medoide)
        # más parecida. REAGRUPAR=1 en el entorno vuelve a agrupar desde cero.
        b = pd.read_csv(base)
        llave = ["mes_encuesta"] + LLAVE_P
        previo = d[llave].merge(b[llave + ["grupo_natural"]], on=llave, how="left")["grupo_natural"].values
        conocidos = ~np.isnan(previo)
        meds = {}
        for g in np.unique(previo[conocidos]):
            idx = np.where(previo == g)[0]
            meds[g] = idx[D[np.ix_(idx, idx)].sum(1).argmin()]
        gs = np.array(list(meds)); mi = np.array([meds[g] for g in gs])
        lab = np.where(conocidos, previo, gs[D[:, mi].argmin(1)]).astype(int)
        print(f"Grupos fijos ({base.name}): {conocidos.sum()} casos conservan su grupo, "
              f"{(~conocidos).sum()} nuevos asignados al medoide más cercano; "
              f"silueta {silhouette_score(D, lab, metric='precomputed'):.3f}")
        print(pd.Series(lab[~conocidos]).value_counts().sort_index().to_string())
        d["grupo_natural"] = lab
    else:
        orden = pd.Series(d["w"].values).groupby(lab).sum().sort_values(ascending=False).index
        d["grupo_natural"] = pd.Series(lab).map({g: i + 1 for i, g in enumerate(orden)}).values
    # numerar los grupos de mayor a menor tamaño expandido
    print(f"\nElegido: {k} grupos\n")

    # Perfil: % (o promedio) ponderado de cada variable en el grupo frente al total
    X = pd.concat([num, binv], axis=1)
    X["Ganancia mensual promedio, millones"] = d["ganancia_anual"] / 12 / 1e6
    X = X.drop(columns=["Ganancia mensual, log (P6750/P550)", "Trabajadores pagados, log (P1801S1)"])
    X["Trabajadores pagados (P1801S1)"] = d["P1801S1"].fillna(0)

    def media(x, w):
        ok = x.notna()
        return np.average(x[ok], weights=w[ok]) if ok.any() else np.nan

    filas = {}
    for g, sub in d.groupby("grupo_natural"):
        filas[f"Grupo {g}"] = {c: media(X.loc[sub.index, c], sub["w"]) for c in X}
    filas["Total"] = {c: media(X[c], d["w"]) for c in X}
    perfil = pd.DataFrame(filas)
    binarias = list(binv.columns)
    perfil.loc[binarias] = perfil.loc[binarias] * 100
    def mediana(x, w):
        o = np.argsort(x.values)
        acum = np.cumsum(w.values[o])
        return x.values[o][np.searchsorted(acum, acum[-1] / 2)]
    gan = d["ganancia_anual"] / 12 / 1e6
    perfil.loc["Ganancia mensual mediana, millones"] = [
        mediana(gan[d["grupo_natural"] == int(c.split()[1])], d["w"][d["grupo_natural"] == int(c.split()[1])])
        if c != "Total" else mediana(gan, d["w"]) for c in perfil.columns]
    perfil = perfil.round(1)
    perfil.to_csv(SALIDA / f"{PREFIJO}_perfil.csv")

    tam = d.groupby("grupo_natural").agg(casos=("w", "size"), personas_mes=("w", "sum")).round(0)
    tam.to_csv(SALIDA / f"{PREFIJO}_tamano.csv")
    print(tam.to_string(), "\n")
    print(perfil.to_string())

    # Rasgos distintivos: diferencias más grandes frente al total
    for g in tam.index:
        col = f"Grupo {g}"
        dif = (perfil.loc[binarias, col] - perfil.loc[binarias, "Total"]).sort_values()
        print(f"\n== {col}: más que el total ==")
        print(dif.tail(8)[::-1].to_string())
        print(f"-- menos que el total --")
        print(dif.head(5).to_string())

    cols = ["mes_encuesta"] + LLAVE_P + ["FEX_C18", "grupo_natural", "segmento"]
    pd.concat([d[cols], X], axis=1).to_csv(SALIDA / f"{PREFIJO}_personas.csv", index=False)


if __name__ == "__main__":
    main()
