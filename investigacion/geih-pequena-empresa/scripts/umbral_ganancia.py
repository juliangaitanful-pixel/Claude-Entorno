"""Traduce el piso de "pequeña empresa" (ventas en UVT, Decreto 957) a un piso de GANANCIA,
usando las encuestas anuales de empresas del DANE (EAM, EAS y EAC 2024).

Para cada empresa:
  ventas            = ventas o ingresos del año (EAM: VALORVEN; EAS: intio; EAC: VENTA)
  excedente (ganancia) = valor agregado - remuneración total del personal
                    (EAM: VALAGRI - c3r10c3; EAS: VALAGRE - TOTG; EAC: AGREGA - TOTREM)
Es el equivalente más cercano a la "ganancia neta" que reporta un dueño en la GEIH: lo que queda
del negocio después de pagar insumos, servicios y trabajadores.

Las empresas cuyas ventas caen en el rango de pequeña (UVT 2024 = $47.065) dan la relación
ganancia / ventas típica de una pequeña empresa por actividad. Con ella:
  piso de ganancia (UVT) = piso de ventas de pequeña (UVT) x margen
Ese piso se aplica a la ganancia de la GEIH (también en UVT, del año de la encuesta).

Salida: resultados/umbral_ganancia_pequena.csv
"""
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parents[1]
D = BASE / "datos" / "encuestas-empresas-2024"
UVT_2024 = 47_065  # Resolución DIAN 000187 de 2023
MILES = 1_000      # las tres encuestas reportan valores en miles de pesos

RANGOS_UVT = {  # techos de micro, pequeña y mediana (Decreto 957 de 2019)
    "manufactura": (23_563, 204_995, 1_736_565),
    "servicios": (32_988, 131_951, 483_034),
    "comercio": (44_769, 431_196, 2_160_692),
}


def cargar():
    eam = pd.read_csv(D / "EAM_2024.csv", low_memory=False)
    eam = pd.DataFrame({
        "encuesta": "EAM", "sector": "manufactura",
        "actividad": "CIIU " + (eam["ciiu4"] // 100).astype(int).astype(str).str.zfill(2),
        "ventas": eam["VALORVEN"], "valor_agregado": eam["VALAGRI"],
        "remuneracion": eam["c3r10c3"], "personal": eam["PERTOTAL"],
    })
    eas = pd.read_csv(D / "EAS_2024.csv")
    eas = pd.DataFrame({
        "encuesta": "EAS", "sector": "servicios",
        "actividad": "CIIU " + eas["Division"].astype(int).astype(str).str.zfill(2),
        "ventas": eas["intio"], "valor_agregado": eas["VALAGRE"],
        "remuneracion": eas["TOTG"], "personal": eas["pottot"],
    })
    eac = pd.read_csv(D / "EAC_2024.csv", sep=";", decimal=",")
    eac = pd.DataFrame({
        "encuesta": "EAC", "sector": "comercio",
        "actividad": "CIIU " + eac["CORRELA_16"].astype(str),
        "ventas": eac["VENTA"], "valor_agregado": eac["AGREGA"],
        "remuneracion": eac["TOTREM"], "personal": eac["TOTPERSO"],
    })
    df = pd.concat([eam, eas, eac], ignore_index=True)
    df = df[df["ventas"] > 0].copy()
    df["ventas_uvt"] = df["ventas"] * MILES / UVT_2024
    df["ganancia_uvt"] = (df["valor_agregado"] - df["remuneracion"]) * MILES / UVT_2024
    df["margen"] = df["ganancia_uvt"] / df["ventas_uvt"]
    df["tamano"] = [
        "micro" if v <= RANGOS_UVT[s][0] else "pequeña" if v <= RANGOS_UVT[s][1]
        else "mediana" if v <= RANGOS_UVT[s][2] else "grande"
        for v, s in zip(df["ventas_uvt"], df["sector"])
    ]
    return df


def main():
    df = cargar()
    print("Empresas por tamaño (ventas, Decreto 957):")
    print(pd.crosstab(df["encuesta"], df["tamano"]).to_string(), "\n")

    peq = df[df["tamano"] == "pequeña"]
    filas = []
    for (sect, act), g in list(peq.groupby(["sector", "actividad"])) + [((s, "TOTAL SECTOR"), g) for s, g in peq.groupby("sector")]:
        piso = RANGOS_UVT[sect][0]
        m = g["margen"]
        filas.append({
            "sector": sect, "actividad": act, "empresas_pequenas": len(g),
            "margen_p25": round(m.quantile(.25), 3), "margen_mediana": round(m.median(), 3),
            "personal_mediano": g["personal"].median(),
            "piso_ventas_uvt": piso,
            "piso_ganancia_uvt_p25": round(piso * m.quantile(.25)),
            "piso_ganancia_uvt_mediana": round(piso * m.median()),
            "ganancia_uvt_p10_observada": round(g["ganancia_uvt"].quantile(.10)),
        })
    out = pd.DataFrame(filas).sort_values(["sector", "actividad"])
    (BASE / "resultados").mkdir(exist_ok=True)
    out.to_csv(BASE / "resultados" / "umbral_ganancia_pequena.csv", index=False)
    print(out[out["actividad"] == "TOTAL SECTOR"].to_string(index=False))
    print("\nPor actividad (con al menos 15 pequeñas):")
    print(out[(out["actividad"] != "TOTAL SECTOR") & (out["empresas_pequenas"] >= 15)].to_string(index=False))


if __name__ == "__main__":
    main()
