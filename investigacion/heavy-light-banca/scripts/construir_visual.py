"""Construye index.html (visual interactiva) a partir de las tablas de resultados/.
Uso: python construir_visual.py"""
import json
from pathlib import Path
import pandas as pd

B = Path(__file__).resolve().parents[1]
R = B / "resultados"
rc = lambda n: pd.read_csv(R / n, index_col=0)

def traits(perfil, seg, total_col, items):
    out = []
    for grupo, filas in items:
        out.append({"grupo": grupo, "filas": [{"t": f, "v": float(perfil.loc[f, seg]), "ref": float(perfil.loc[f, total_col])} for f in filas]})
    return out

# ---------- Global Findex ----------
fp, ft = rc("perfil_segmentos.csv"), rc("tamano_segmentos.csv")
F_ITEMS = [("Quién es", ["Mujer", "Edad 15-24", "Edad 25-34", "Edad 55+", "Terciaria", "Quintiles de ingreso 1-2", "Quintil de ingreso 5", "En fuerza laboral"]),
           ("Conexión", ["Smartphone", "Internet a diario"]),
           ("Qué hace", ["Consulta saldo por celular/internet", "Paga facturas por celular/computador", "Paga en tienda con celular o tarjeta", "Compra en línea", "Remesas digitales", "Pidió crédito por celular", "Pago digital en tienda semanal"]),
           ("Qué tiene", ["Salario en cuenta", "Ahorró en billetera móvil", "Ahorró en entidad financiera", "Tarjeta de crédito", "Préstamo de entidad financiera"])]
F_TXT = {
 "Light": "Tiene cuenta en una entidad financiera, pero no la mueve cada semana y usa pocas funciones digitales. Frente a los otros grupos hay más mujeres, más mayores de 55 y más personas de ingresos bajos. Tres de cada cuatro tienen smartphone, así que no le falta el aparato. Lo que más hace es consultar el saldo, y solo el 30 % lo hace.",
 "Frecuente de rutina": "Mueve plata cada semana, pero hace pocas cosas con la cuenta. Es el grupo más joven: el 42 % tiene entre 15 y 24 años. Recibe y saca plata seguido, pero solo el 17 % paga facturas por celular y el 11 % compra en línea.",
 "Ocasional resolutivo": "Usa muchas funciones, pero no mueve plata cada semana. Es adulto joven (43 % entre 25 y 34 años) y el 62 % recibe el salario en una cuenta. Paga facturas por celular (90 %) y compra en línea (75 %). Es el grupo que más se parece al heavy en lo que hace; le falta la frecuencia.",
 "Heavy": "Mueve plata cada semana y usa tres o más funciones digitales. Hay más hombres, tiene entre 25 y 54 años y casi la mitad está en el quintil de ingresos más alto. Todos tienen smartphone. Ahorra en billetera (74 %) y en banco (69 %), y el 58 % paga en tienda de forma digital cada semana.",
}
fseg = ["Light", "Frecuente de rutina", "Ocasional resolutivo", "Heavy"]
findex = {
 "id": "findex", "nombre": "Global Findex 2025", "entidad": "Banco Mundial",
 "link": "https://microdata.worldbank.org/catalog/7885",
 "que_es": "Encuesta del Banco Mundial sobre cómo los adultos usan servicios financieros. En Colombia son 1.000 entrevistas a personas de 15 años o más, representativas del país.",
 "unidad": "Personas adultas con cuenta en una entidad financiera (38,6 % de los adultos; 366 entrevistas).",
 "ejes": "Dos ejes. Frecuencia: saca o envía plata de su cuenta cada semana, o menos. Amplitud: cuántas de 6 funciones digitales usa (consultar saldo, pagar facturas, comprar en línea, pagar en tienda con celular o tarjeta, pedir crédito por celular, remesas digitales). Amplia = 3 o más.",
 "aporta": "Es la única de las tres fuentes que mide frecuencia de uso, a nivel de persona. Por eso es el punto de partida para definir heavy y light.",
 "limites": ["Muestra pequeña: 75 entrevistas en heavy y 37 en frecuente de rutina; las cifras de esos grupos son aproximadas.",
             "No pregunta la frecuencia de uso de billeteras como Nequi o Daviplata en Colombia, así que quien solo tiene billetera queda fuera del universo.",
             "Es lo que la persona dice, no un registro de la app.",
             "La zona rural se toma como la define el Findex, que no coincide con la del DANE."],
 "base_label": "% de quienes tienen cuenta en entidad financiera",
 "fuera": {"nombre": "Sin cuenta en entidad financiera (no medidos)", "pct_total": round(100 - float(ft["% de adultos"].sum()), 1)},
 "total_label": "% de todos los adultos",
 "segmentos": [{"nombre": s, "pct": float(ft.loc[s, "% del universo"]), "pct_total": float(ft.loc[s, "% de adultos"]),
                "n": int(ft.loc[s, "n entrevistas"]), "abs": None, "texto": F_TXT[s],
                "medianas": [], "rasgos": traits(fp, s, "Universo (cuenta en entidad financiera)", F_ITEMS)} for s in fseg],
 "ref_label": "promedio de quienes tienen cuenta",
}

# ---------- GEIH ----------
gp, gt, gm = rc("geih_perfil_segmentos.csv"), rc("geih_tamano_segmentos.csv"), rc("geih_medianas.csv")
G_ITEMS = [("Quién es el jefe(a) del hogar", ["Jefa mujer", "Jefe(a) 18-34 años", "Jefe(a) 55+", "Primaria o menos", "Universitaria o posgrado", "Zona rural (resto)"]),
           ("Cómo trabaja", ["Jefe(a) asalariado(a)", "Jefe(a) cuenta propia", "Jefe(a) no ocupado(a)", "Jefe(a) cotiza a pensión"]),
           ("Qué productos tiene el hogar", ["Cuenta de ahorros", "Billetera (Nequi, Daviplata, etc.)", "Tarjeta de crédito", "Crédito de libre inversión", "Crédito de vivienda"])]
G_TXT = {
 "Sin productos": "Ningún miembro del hogar usa productos financieros. El jefe(a) es mayor (mediana de 59 años), el 64 % tiene primaria o menos, la mitad vive en zona rural y el 42 % no trabaja. Su ingreso laboral mediano es de unos $800.000 al mes.",
 "Solo billetera": "El hogar entró al sistema por la billetera: tiene Nequi, Daviplata o similar, pero no cuenta de banco ni crédito. Es el grupo con más jefas mujeres (54 %) y uno de los más jóvenes. El 42 % trabaja por cuenta propia y casi ninguno cotiza a pensión (9 %).",
 "Solo banco tradicional": "Tiene cuenta de ahorros, pero ni billetera ni crédito. El jefe(a) es mayor que en los grupos con billetera (44 % tiene 55 años o más) y el 36 % es asalariado.",
 "Banco + billetera": "Tiene cuenta de banco y billetera, pero no crédito. Es el grupo intermedio típico: jefe(a) de 45 años en mediana, el 43 % asalariado, ingreso laboral mediano de $2 millones.",
 "Crédito sin billetera": "Tiene crédito o tarjeta de crédito, pero no billetera. El jefe(a) es más educado (46 % universitario) y de mayor ingreso (mediana de $3,2 millones). Usa el banco a fondo, pero no el canal de billetera.",
 "Crédito + billetera": "Tiene cuenta, billetera y crédito o tarjeta. Es el más cercano al heavy: el 51 % de los jefes tiene educación universitaria, el 55 % es asalariado, el 63 % cotiza a pensión y casi ninguno vive en zona rural (3,5 %).",
}
gseg = ["Sin productos", "Solo billetera", "Solo banco tradicional", "Banco + billetera", "Crédito sin billetera", "Crédito + billetera"]
fmt = lambda x: f"${x/1e6:,.1f} millones".replace(".", ",") if x >= 1e6 else f"${x:,.0f}".replace(",", ".")
geih = {
 "id": "geih", "nombre": "GEIH, octubre de 2026", "entidad": "DANE",
 "link": "https://microdatos.dane.gov.co/index.php/catalog/900",
 "que_es": "La Gran Encuesta Integrada de Hogares, la encuesta de empleo del DANE. Trae una pregunta sobre qué productos financieros usa alguien del hogar. Es un mes con unos 24.500 hogares, representativo del país.",
 "unidad": "Hogares (19 millones), descritos con las características de su jefe(a).",
 "ejes": "Un eje: qué productos usa el hogar. Se agrupan en cuenta de banco (ahorros o corriente), billetera (Nequi, Daviplata, Bancolombia a la mano, Movii) y crédito (tarjeta de crédito, créditos de vivienda, vehículo o libre inversión, o CDT).",
 "aporta": "Dimensiona a todo el país, incluyendo a quienes no tienen productos y a quienes solo tienen billetera, que el Findex no mide. Además conecta con el empleo y el ingreso.",
 "limites": ["Mide tenencia, no uso ni frecuencia: no dice si la persona entra a la app.",
             "La pregunta es del hogar, no de la persona: basta con que un miembro tenga el producto.",
             "Un solo mes (octubre de 2026); las cifras por grupo pequeño varían de un mes a otro."],
 "base_label": "% de hogares", "fuera": None, "total_label": None,
 "segmentos": [{"nombre": s, "pct": float(gt.loc[s, "% de hogares"]), "pct_total": None, "n": int(gt.loc[s, "n encuestas"]),
                "abs": f"{gt.loc[s, 'hogares (miles)']/1000:,.1f} millones de hogares".replace(".", ","), "texto": G_TXT[s],
                "medianas": [["Edad mediana del jefe(a)", f"{gm.loc['Edad mediana del jefe(a)', s]:.0f} años"],
                             ["Ingreso laboral mediano del jefe(a)", fmt(gm.loc["Ingreso laboral mediano del jefe(a), $ al mes", s]) + " al mes"]],
                "rasgos": traits(gp, s, "Todos los hogares", G_ITEMS)} for s in gseg],
 "ref_label": "promedio de todos los hogares",
}

# ---------- EMICRON ----------
ep, et, em = rc("emicron_perfil_segmentos.csv"), rc("emicron_tamano_segmentos.csv"), rc("emicron_medianas.csv")
E_ITEMS = [("Quién es el dueño(a)", ["Propietaria mujer", "Propietario(a) 18-34 años", "55+ años", "Trabaja solo(a)"]),
           ("Qué negocio tiene", ["Comercio", "Servicios", "Industria", "Tiene RUT", "Registrado en Cámara de Comercio"]),
           ("Conexión", ["Usa celular en el negocio", "Usa internet en el negocio", "Usa aplicaciones en el negocio", "Tiene redes sociales del negocio"]),
           ("Qué hace con la plata", ["Acepta transferencias o pagos por internet", "Banca por internet", "Acepta tarjeta", "Ahorró en entidad financiera", "Ahorró en su vivienda", "Crédito de entidad financiera", "Crédito de prestamista (gota a gota)", "Vende por internet"])]
E_TXT = {
 "Solo efectivo": "No usa ningún canal financiero digital: solo recibe efectivo. El dueño(a) es mayor (mediana de 53 años; el 46 % tiene 55 o más), el 93 % trabaja solo y la mitad no usa celular en el negocio. Vende unos $1,3 millones al mes. El 7 % pidió plata al gota a gota.",
 "Digital básico": "Recibe transferencias (96 %) y usa la banca por internet (88 %), pero casi no ahorra ni se endeuda con el banco. Es el grupo más grande: 6 de cada 10 micronegocios. Vende unos $2,2 millones al mes y el 70 % usa aplicaciones en el negocio.",
 "Digital intermedio": "Además de recibir transferencias, ahorra en el banco (52 %) o tiene crédito formal (25 %). Se formaliza más: el 66 % tiene RUT. Vende unos $3,6 millones al mes.",
 "Digital amplio": "Usa casi todo: transferencias, banca por internet, tarjeta (57 %), ahorro en banco (79 %), crédito formal (45 %) y venta por internet (39 %). Hay más comercio, el 87 % tiene RUT y casi la mitad tiene empleados o ayudantes. Vende unos $6 millones al mes. Es el heavy del micronegocio, y es pequeño: 3 %.",
}
eseg = ["Solo efectivo", "Digital básico", "Digital intermedio", "Digital amplio"]
emicron = {
 "id": "emicron", "nombre": "EMICRON 2025", "entidad": "DANE",
 "link": "https://microdatos.dane.gov.co/index.php/catalog/914",
 "que_es": "La Encuesta de Micronegocios del DANE: entrevista a los dueños de negocios de hasta 9 personas que salen de la GEIH. La base pública de 2025 tiene 53.624 micronegocios.",
 "unidad": "Micronegocios de las 24 ciudades principales y sus áreas metropolitanas (2,4 millones), descritos con su dueño(a).",
 "ejes": "Un eje: cuántos de 6 usos financieros digitales tiene el negocio (acepta transferencias o pagos por internet, acepta tarjeta, usa banca por internet, ahorró en entidad financiera, tiene crédito de entidad financiera regulada, vende por internet).",
 "aporta": "Muestra el uso financiero del lado del negocio y lo conecta con ventas, formalidad y tecnología. Sirve para los dueños de micronegocio que la GEIH identifica.",
 "limites": ["No mide frecuencia de uso ni si la persona usa la app.",
             "Es del negocio, no de la persona: aceptar transferencias no dice nada de cómo maneja su plata personal.",
             "La base pública solo cubre las cabeceras de 24 ciudades: no hay rural ni pueblos.",
             "El ahorro y el crédito se refieren al año anterior."],
 "base_label": "% de micronegocios", "fuera": None, "total_label": None,
 "segmentos": [{"nombre": s, "pct": float(et.loc[s, "% de micronegocios"]), "pct_total": None, "n": int(et.loc[s, "n encuestas"]),
                "abs": f"{et.loc[s, 'micronegocios (miles)']:,.0f} mil micronegocios".replace(",", "."), "texto": E_TXT[s],
                "medianas": [["Edad mediana del dueño(a)", f"{em.loc['Edad mediana', s]:.0f} años"],
                             ["Ventas mensuales (mediana)", fmt(em.loc["Ventas mensuales medianas, $", s])],
                             ["Lo que le deja el negocio al mes (mediana)", fmt(em.loc["Lo que le deja el negocio al mes (mediana), $", s])]],
                "rasgos": traits(ep, s, "Todos los micronegocios", E_ITEMS)} for s in eseg],
 "ref_label": "promedio de todos los micronegocios",
}

DATA = [findex, geih, emicron]
html = (B / "scripts" / "plantilla_visual.html").read_text(encoding="utf-8").replace("/*DATA*/", json.dumps(DATA, ensure_ascii=False))
(B / "index.html").write_text(html, encoding="utf-8")
print("ok", len(html))
