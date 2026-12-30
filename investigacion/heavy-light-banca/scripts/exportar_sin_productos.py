"""Exporta a Excel los micronegocios (EMICRON 2025 cruzada con GEIH 2025) cuyo hogar NO usa ningún producto
financiero (P5222: ninguno de los 8: cuenta corriente, ahorros, CDT, crédito vivienda, vehículo, libre inversión,
tarjeta de crédito, billetera/cuenta móvil) pero que usan celular en el negocio (EMICRON P976 = 1).
Uso: python scripts/exportar_sin_productos.py
"""
import numpy as np, pandas as pd
from pathlib import Path
B = Path(__file__).resolve().parents[1]; D = B / "datos" / "emicron_2025"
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
g = pd.read_csv(B / "datos" / "geih_2025_cruce" / "duenos_productos.csv")
g = g.drop(columns=["MES_REF", "FEX_C18", "P6430", "RAMA2D_R4"], errors="ignore").rename(columns={"ORDEN": "SECUENCIA_ENCUESTA"})
total = d.F_EXP.sum()
d = d.merge(g, on=K, how="inner").copy()
d["F_EXP_cruce"] = d.F_EXP * total / d.F_EXP.sum()   # mismo reescalado que la visual
Pp = {"cuenta_corriente": 1, "cuenta_ahorros": 2, "cdt": 3, "credito_vivienda": 4, "credito_vehiculo": 5, "credito_libre_inversion": 6, "tarjeta_credito": 7, "billetera_movil": 11}
for k, v in Pp.items(): d["hogar_" + k] = (d[f"P5222S{v}"] == 1).astype(int)
d["hogar_n_productos"] = d[["hogar_" + k for k in Pp]].sum(axis=1)
d["hogar_respuesta_P5222"] = np.select([d.P5222S9 == 1, d.P5222S10 == 1], ["Ninguno", "No sabe"], "Sin marca")
# «Otro producto» (P5222S8, con su ¿cuál?) sí es un producto: esos hogares quedan fuera.
sel = d[(d.hogar_n_productos == 0) & (d.P5222S8 != 1) & (d.P976 == 1)].copy()
ciudad = {11: "Bogotá", 5: "Medellín y A.M.", 76: "Cali y A.M.", 8: "Barranquilla y A.M.", 68: "Bucaramanga y A.M."}
sel["ciudad"] = pd.to_numeric(sel.AREA, errors="coerce").map(ciudad).fillna("Otras 19 ciudades")
sel["sexo_dueno"] = sel.P35.map({1: "Hombre", 2: "Mujer"}); sel["edad_dueno"] = sel.P241
sel["usa_smartphone"] = (sel.P978 > 0).astype(int); sel["usa_internet"] = (sel.P2524 == 1).astype(int)
sel["usa_aplicaciones"] = (sel.P1006_8 == 1).astype(int); sel["usa_computador"] = ((sel.P1087.fillna(0) + sel.P1088.fillna(0)) > 0).astype(int)
sel["acepta_transferencias"] = sel.f_transfer.astype(int); sel["acepta_tarjeta"] = sel.f_tarjeta.astype(int)
sel["usa_banca_internet"] = sel.f_banca.astype(int); sel["vende_por_internet"] = sel.f_online.astype(int)
sel["ahorro_en_banco"] = sel.f_ahorro.astype(int); sel["credito_banco_cooperativa"] = sel.f_credito.astype(int)
c = pd.read_excel(B / "datos" / "geih_2025_cruce" / "CIIU_Rev4AC_2022_estructura.xlsx", header=None, dtype=str)
cl = c[c[2].notna() & c[2].str.fullmatch(r"\d{4}")]; dv = c[c[0].notna() & c[0].str.fullmatch(r"\d{2}")]
nom4 = {int(a): b.strip() for a, b in zip(cl[2], cl[3])}; nom2 = {int(a): b.strip() for a, b in zip(dv[0], dv[3])}
sel["ciiu_clase_4d"] = pd.to_numeric(sel.RAMA4D_R4, errors="coerce").astype("Int64")
sel["ciiu_clase_descripcion"] = sel.ciiu_clase_4d.map(nom4)
sel["ciiu_division_2d"] = (sel.ciiu_clase_4d // 100).astype("Int64")
sel["ciiu_division_descripcion"] = sel.ciiu_division_2d.map(nom2)
sel["sector"] = sel.GRUPOS4.map({1: "Agro", 2: "Industria", 3: "Comercio", 4: "Servicios"})
sel["tiene_RUT"] = (sel.P1633 == 1).astype(int); sel["registrado_camara_comercio"] = (sel.P1055 == 1).astype(int)
sel["personas_que_trabajan"] = sel.P3091
sel["P3053_donde_funciona"] = sel.P3053; sel["P3055_codigo"] = sel.P3055; sel["P469_codigo"] = sel.P469
sel["donde_funciona_texto"] = sel.P3053.map({1: "En la vivienda", 2: "Local, tienda u oficina", 3: "Puerta a puerta", 4: "Ambulante o en la calle", 5: "En un vehículo", 6: "Obra, finca u otro (código 6)", 7: "Obra, finca u otro (código 7)", 8: "Obra, finca u otro (código 8)"})
for i in range(1, 14): sel[f"P1006_{i}"] = sel[f"P1006_{i}"]
cols = {"DIRECTORIO": "DIRECTORIO", "SECUENCIA_P": "SECUENCIA_P", "SECUENCIA_ENCUESTA": "SECUENCIA_ENCUESTA", "F_EXP": "factor_expansion_emicron", "F_EXP_cruce": "factor_expansion_cruce",
        "seg": "grupo_digital_emicron", "indice": "usos_digitales_de_6", "ciudad": "ciudad", "sexo_dueno": "sexo_dueno", "edad_dueno": "edad_dueno", "sector": "sector", "ciiu_clase_4d": "ciiu_rev4ac_clase_4_digitos", "ciiu_clase_descripcion": "ciiu_clase_descripcion",
        "personas_que_trabajan": "personas_que_trabajan_codigo_P3091", "tiene_RUT": "tiene_RUT", "registrado_camara_comercio": "registrado_camara_comercio",
        "usa_smartphone": "usa_smartphone", "usa_internet": "usa_internet", "usa_aplicaciones": "usa_aplicaciones", "usa_computador": "usa_computador",
        "acepta_transferencias": "acepta_transferencias", "acepta_tarjeta": "acepta_tarjeta", "usa_banca_internet": "usa_banca_internet", "vende_por_internet": "vende_por_internet",
        "ahorro_en_banco": "ahorro_en_banco", "credito_banco_cooperativa": "credito_banco_cooperativa", "VENTAS_MES_ANTERIOR": "ventas_mes_anterior", "hogar_n_productos": "hogar_n_productos", "hogar_respuesta_P5222": "hogar_respuesta_P5222",
        "P3053_donde_funciona": "P3053_donde_funciona_codigo_1_a_8", "donde_funciona_texto": "donde_funciona_texto", "P3055_codigo": "P3055_codigo", "P469_codigo": "P469_codigo", **{f"P1006_{i}": f"P1006_{i}" for i in range(1, 14)}}
out = sel[list(cols)].rename(columns=cols)
w = sel.F_EXP_cruce
def res(mask_name, m):
    return [mask_name, int(m.sum()), round(float(w[m].sum())), round(100 * float(w[m].sum()) / float(w.sum()), 1)]
filas = [res("Todos (hogar sin productos y celular en el negocio)", w > 0), res("Usan smartphone", sel.usa_smartphone == 1), res("Usan internet", sel.usa_internet == 1),
         res("Usan aplicaciones", sel.usa_aplicaciones == 1), res("Aceptan transferencias", sel.acepta_transferencias == 1), res("Usan banca por internet", sel.usa_banca_internet == 1)]
filas += [res("Grupo: " + s, sel.seg == s) for s in ["Solo efectivo", "Digital básico", "Digital intermedio", "Digital amplio"]]
resumen = pd.DataFrame(filas, columns=["Grupo", "Encuestas (n)", "Estimado de micronegocios", "% del total de este archivo"])
nota = pd.DataFrame({"Nota": [
 "Micronegocios urbanos (24 ciudades) de la EMICRON 2025 (DANE, catálogo 914) cruzados con la GEIH 2025 (DANE, catálogo 853): https://microdatos.dane.gov.co/index.php/catalog/914 y https://microdatos.dane.gov.co/index.php/catalog/853",
 "Criterio: el hogar del dueño no usa ninguno de los 8 productos de la pregunta P5222 de la GEIH (cuenta corriente, ahorros, CDT, crédito de vivienda, de vehículo o libre inversión, tarjeta de crédito, billetera o cuenta móvil) Y el negocio usa celular (EMICRON P976 = 1). Se excluyen los hogares que marcaron «otro producto financiero» (P5222S8), porque sí tienen uno. La columna hogar_respuesta_P5222 distingue «Ninguno» (marcó explícitamente que no usa ninguno), «No sabe» y «Sin marca» (no marcó nada); filtre por «Ninguno» si quiere solo los explícitos.",
 "P5222 es una pregunta del HOGAR («¿Cuáles de los siguientes productos financieros utiliza usted o algún miembro del hogar actualmente?»): no separa los productos del negocio.",
 "Incluye todos los grupos digitales de la EMICRON, también «Solo efectivo». Para replicar la visual, filtre grupo_digital_emicron distinto de «Solo efectivo».",
 "Para estimar totales use factor_expansion_cruce (EMICRON reescalada al universo cruzado). Los datos son estimaciones de encuesta.",
 "CIIU Rev. 4 A.C. 2022 (DANE, https://www.dane.gov.co/index.php/servicios-al-ciudadano/servicios-informacion/nomenclaturas-y-clasificaciones/clasificaciones/clasificacion-industrial-internacional-uniforme-de-todas-las-actividades-economicas-ciiu): viene de la GEIH (rama de la ocupación principal del dueño, RAMA4D_R4), no de la EMICRON. Incluye el código de clase a 4 dígitos con su descripción.",
 "Códigos originales de la EMICRON incluidos tal cual vienen: P3053 (dónde funciona el negocio, códigos 1 a 8; el texto de 1 a 5 es el de la visual, 6 a 8 se agruparon allí como «obra, finca u otro»), P3055 (código 3 = paga arriendo por el sitio, como en la visual), P469 (código 1 = el negocio es visible al público) y P1006_1 a P1006_13 (para qué usa el negocio internet o tecnología; 1 = sí; la 13 es chat o mensajería con clientes o proveedores). El DANE no trae etiquetas dentro del archivo: consulte el diccionario del módulo en el catálogo 914.",
 "Llaves para cruzar con otras bases del DANE: DIRECTORIO, SECUENCIA_P, SECUENCIA_ENCUESTA (= ORDEN en la GEIH)."]})
ruta = B / "resultados" / "micronegocios_hogar_sin_productos_con_celular.xlsx"
with pd.ExcelWriter(ruta, engine="openpyxl") as x:
    nota.to_excel(x, "Leeme", index=False); resumen.to_excel(x, "Resumen", index=False); out.to_excel(x, "Datos", index=False)
    for s, wd in (("Leeme", 150), ("Resumen", 45)): x.sheets[s].column_dimensions["A"].width = wd
    x.sheets["Datos"].freeze_panes = "A2"
print(ruta, len(out)); print(resumen.to_string())
