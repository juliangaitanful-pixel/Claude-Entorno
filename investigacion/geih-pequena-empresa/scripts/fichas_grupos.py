"""Ficha de cada grupo natural: variables que más lo separan del resto, rango de ingresos
y la persona más representativa (el medoide: el caso real más parecido a todos los de su grupo)."""
import sys
import os
from pathlib import Path

import numpy as np
import pandas as pd

# PREFIJO=segmentos_v2 en el entorno genera la versión 2 (3 segmentos por reglas) sin tocar la 1.
PREFIJO = os.environ.get("PREFIJO", "grupos_naturales")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agrupar_pequena import MAX_PAM, SALIDA, armar_base, variables  # noqa: E402


def dist_variable(v, numerica, rango):
    if numerica:
        dif = np.abs(v[:, None] - v[None, :]) / rango
    else:
        dif = (v[:, None] != v[None, :]).astype(float)
    dif[np.isnan(v)[:, None] | np.isnan(v)[None, :]] = np.nan
    return dif.astype(np.float32)


def pctl(x, w, q):
    o = np.argsort(x)
    acum = np.cumsum(w[o])
    return x[o][np.searchsorted(acum, q * acum[-1])]


def main():
    d = armar_base()
    g = pd.read_csv(SALIDA / f"{PREFIJO}_personas.csv")["grupo_natural"].to_numpy()
    w = (d["FEX_C18"] / 12).to_numpy()
    num, binv = variables(d)
    # Con un universo grande (microempresa) las distancias se miden en una muestra de hasta 400
    # personas por grupo, sacada con probabilidad proporcional al factor de expansión.
    rng = np.random.default_rng(3)
    if len(d) > MAX_PAM:
        m = np.concatenate([rng.choice(np.where(g == k)[0], min(400, (g == k).sum()), replace=False,
                                       p=w[g == k] / w[g == k].sum()) for k in sorted(set(g))])
    else:
        m = np.arange(len(d))
    gm = g[m]
    dists = {}
    for c in num:
        v = num[c].to_numpy(float)
        dists[c] = dist_variable(v[m], True, (np.nanmax(v) - np.nanmin(v)) or 1)
    for c in binv:
        dists[c] = dist_variable(binv[c].to_numpy(float)[m], False, 1)
    tot = np.zeros((len(m), len(m)), np.float32)
    cnt = np.zeros((len(m), len(m)), np.float32)
    for M in dists.values():
        ok = ~np.isnan(M)
        tot += np.where(ok, M, 0)
        cnt += ok
    D = tot / np.maximum(cnt, 1)

    filas, pesos = [], []
    for k in sorted(set(g)):
        dentro = g == k
        # Peso de la variable: cuánto más lejos están los del grupo de los de afuera que entre ellos
        dm = gm == k
        for c, M in dists.items():
            intra = np.nanmean(M[np.ix_(dm, dm)])
            entre = np.nanmean(M[np.ix_(dm, ~dm)])
            pesos.append({"grupo": k, "variable": c, "dist_dentro": intra, "dist_al_resto": entre,
                          "peso": entre - intra})
        gan_t = (d["ganancia_anual"] / 12 / 1e6).to_numpy()[dentro]
        okg = ~np.isnan(gan_t)
        gan = gan_t[okg]
        ven = (d["ventas_anuales"] / 12 / 1e6).to_numpy()[dentro]
        ww = w[dentro]
        okv = ~np.isnan(ven)
        idx = np.where(dm)[0]
        medoide = m[idx[D[np.ix_(idx, idx)].sum(1).argmin()]]
        filas.append({
            "grupo": k, "casos": dentro.sum(), "personas_mes": round(ww.sum()),
            "casos_con_ganancia": okg.sum(),
            "ganancia_mes_min": gan.min(), "ganancia_mes_p10": pctl(gan, ww[okg], .1),
            "ganancia_mes_mediana": pctl(gan, ww[okg], .5), "ganancia_mes_p90": pctl(gan, ww[okg], .9),
            "ganancia_mes_max": gan.max(),
            "casos_con_ventas": okv.sum(),
            "ventas_mes_min": ven[okv].min() if okv.any() else np.nan,
            "ventas_mes_mediana": pctl(ven[okv], ww[okv], .5) if okv.any() else np.nan,
            "ventas_mes_max": ven[okv].max() if okv.any() else np.nan,
            "medoide_fila": medoide,
        })
    fichas = pd.DataFrame(filas).round(3)  # plata en millones con precisión de mil pesos
    pesos = pd.DataFrame(pesos).round(3).sort_values(["grupo", "peso"], ascending=[True, False])
    fichas.to_csv(SALIDA / f"{PREFIJO}_fichas.csv", index=False)
    pesos.to_csv(SALIDA / f"{PREFIJO}_pesos_variables.csv", index=False)
    cols = ["P6040", "P3271", "P3042", "RAMA4D_R4", "OFICIO_C8", "P6765", "P6880", "P1801S1", "P3069",
            "P6426", "P6800", "P3048", "P1879", "DPTO", "CLASE", "P6070", "P6050", "P6008", "P4005",
            "P4030S1A1", "P5090", "P3367", "P3371", "P3373", "P6920", "P6100", "ganancia_anual",
            "ventas_anuales", "P5222S7", "P5222S4", "P7500S1", "P7500S2"]
    med = d.iloc[fichas["medoide_fila"]][[c for c in cols if c in d]]
    med.insert(0, "grupo", fichas["grupo"].values)
    med.to_csv(SALIDA / f"{PREFIJO}_persona_tipo.csv", index=False)
    print(fichas.to_string())
    for k in sorted(set(g)):
        print(f"\n== Grupo {k}"); print(pesos[pesos.grupo == k].head(10).to_string(index=False))
    print(med.T.to_string())


if __name__ == "__main__":
    main()
