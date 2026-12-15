"""Textos de la versión 2: tres segmentos por reglas (ver segmentar_v2.py).
Las preguntas, categorías de actividad, oficio y ciudad son las mismas de fichas_textos.py.
Cifras verificadas contra resultados/segmentos_v2_*.csv."""

PORTADA = {
    "titulo": "Tres tipos de dueño de pequeña empresa en Colombia",
    "barra": "Pequeña empresa · versión 2",
    "titulo_detalle": "Tres tipos de dueño de pequeña empresa",
    "meta": "Versión 2: tres user personas de dueños",
    "meta_detalle": "Fichas tipo persona de tres segmentos",
    "entrada": "Esta es la versión 2. Separamos a los dueños de pequeña empresa con dos preguntas sencillas: si tienen empleados y, si los tienen, de qué sector es su empresa. Así cada persona cae en un solo segmento, nadie queda por fuera y las cifras de cada uno son más firmes que en la versión de seis grupos.",
    "metodo": "<b>Los segmentos.</b> Cada persona cae en un solo segmento según dos preguntas de la encuesta: si tiene empleados, y en qué sector está su empresa (industria, construcción o agro; o comercio y servicios). Las reglas no se cruzan y cubren a todos. Preferimos tres segmentos a seis grupos porque, con 192 encuestados, los grupos pequeños quedaban con márgenes de error de hasta 42 %; aquí quedan entre 20 % y 25 %. Las demás preguntas (30 en total) no deciden el segmento: solo lo describen.",
    "unidad": "segmentos",
    "unidad1": "Segmento",
    "cara": "Los tres, cara a cara",
    "cara_sub": "Seis datos para comparar los segmentos.",
    "conclusiones": "Lo que nos dicen estos tres",
    # La plantilla habla de "grupos" (versión 1); aquí son segmentos.
    "reemplazos": [(" del grupo", " del segmento"), (" de su grupo", " de su segmento"), ("Cada grupo", "Cada segmento"),
                   ("si el grupo", "si el segmento"), ("de cada grupo", "de cada segmento"), ("de un grupo.", "de un segmento."),
                   ("a los grupos.", "a los segmentos."), ("los del grupo", "los del segmento"),
                   ("Los contamos con la encuesta de hogares de 2025 y los agrupamos por cómo trabajan y cómo viven.",
                    "Los contamos con la encuesta de hogares de 2025.")],
    "reemplazos_detalle": [("agrupadas por cómo trabajan y cómo viven.", "separadas en tres segmentos según si tienen empleados y en qué sector."),
                           ("Elija un grupo", "Elija un segmento"), ("de ese grupo", "de ese segmento"), ("el grupo ", "el segmento "),
                           ("un grupo ", "un segmento "), ("un grupo.", "un segmento.")],
}

GRUPOS = {
    1: {
        "nombre": "Con empleados, en industria, construcción o agro",
        "resumen": "Dueños de fábricas, talleres, constructoras y fincas con empleados. Tienen registro mercantil, salud contributiva y la mayoría cotiza a pensión y paga renta, pero son los que menos se llevan al mes de los tres.",
        "persona_nombre": "Fernando",
        "gancho": "Tiene su fábrica u obra con empleados y está al día con la seguridad social, aunque se lleva menos que los otros dos.",
        "persona": [
            "Hombre (69 %) de 40 a 49 años (38 %), casado (63 %) y jefe de su hogar (71 %). Aquí hay más mujeres que en los otros dos segmentos (31 %).",
            "Tiene una fábrica, un taller o una constructora: confección de ropa (25 %), otras manufacturas (14 %), obras de ingeniería civil (14 %) o productos metálicos (12 %).",
            "Tiene empleados: el 36 % tiene entre 21 y 50 y otro 27 % entre 6 y 10. Trabaja desde su local o planta (84 %) y tiene registro mercantil (93 %).",
            "Se independizó por tener más independencia (51 %) o para montar su empresa (34 %). Trabaja de 41 a 48 horas a la semana (41 %).",
            "El 46 % se lleva entre 10 y 20 millones de pesos al mes, pero otro 31 % menos de 5. Su empresa vende unos 150 millones al mes.",
            "Vive en Bogotá (40 %) o en Medellín y su área metropolitana (29 %). La vivienda está partida: 45 % en arriendo y 38 % propia y pagada.",
            "Tiene salud contributiva (100 %), cotiza a pensión (73 %), es dueño de inmuebles (68 %) y pagó impuesto de renta (67 %).",
        ],
        "advertencias": [
            "Junta dos mundos: fábricas (sobre todo de confección) y constructoras. La ley los pone en el mismo sector, pero su negocio es distinto.",
            "La confección, la actividad más grande (25 %), sale de 10 encuestados.",
            "El 10 % que menos gana reporta casi cero. Lo más probable es que el dueño diga lo que retira para su casa, no la utilidad de la empresa; por eso el margen sale bajo (de cada 100 pesos que vende, le quedan unos 5).",
            "Bogotá pesa el 40 % del segmento, pero sale de solo 6 encuestados.",
        ],
    },
    2: {
        "nombre": "Con empleados, en comercio o servicios",
        "resumen": "Dueños de almacenes, distribuidoras, restaurantes, colegios y otras empresas de servicios con empleados. Casi la mitad montó su propia empresa, muchos con socios, y es el segmento donde más gente gana más de 40 millones al mes.",
        "persona_nombre": "Mauricio",
        "gancho": "Montó su propio comercio o empresa de servicios, con socios y empleados, y la mitad trabaja más de 48 horas a la semana.",
        "persona": [
            "Hombre (72 %) de 40 a 49 años (33 %), casado (50 %). Es el segmento con más jóvenes: el 14 % tiene menos de 30 años (en el total, 6 %).",
            "Su empresa es de servicios (63 %) o de comercio (37 %): comercio al por menor (20 %), comercio al por mayor (15 %), restaurantes (11 %) o educación (8 %).",
            "Tiene empleados: el 31 % tiene entre 6 y 10, el 24 % entre 11 y 20 y el 22 % entre 21 y 50. Trabaja en su local u oficina (93 %) y tiene registro mercantil (97 %).",
            "Se independizó para montar su empresa (48 %) y muchos deciden con socios (35 %). Trabaja de 49 a 60 horas a la semana (37 %).",
            "Ganancia mediana de 18 millones de pesos al mes, pero muy repartida: el 28 % se lleva 40 millones o más. Su empresa vende unos 200 millones al mes.",
            "Vive en apartamento (64 %), muchos en estrato 6 (40 %), sobre todo en Medellín y su área metropolitana (29 %).",
            "Tiene tarjeta de crédito en el hogar (71 %), cotiza a pensión (68 %) y pagó impuesto de renta (61 %).",
        ],
        "advertencias": [
            "Es el segmento más sólido (81 encuestados, margen de error de 20 %), pero las actividades al detalle salen de pocos encuestados.",
            "La ganancia va de casi nada a 100 millones: el 10 % que menos gana se lleva menos de 4 y el 10 % que más, más de 90. La mediana esconde dos realidades.",
            "Bogotá aparece con el 19 %, pero sale de solo 3 encuestados.",
        ],
    },
    3: {
        "nombre": "Trabajan solos, sin empleados",
        "resumen": "Profesionales que cobran por honorarios y comerciantes o personas de oficio que trabajan sin empleados. Casi ninguno reporta ventas: están aquí porque ganan tanto como el dueño de una pequeña empresa. Son los que más ganan y los que menos pagan renta.",
        "persona_nombre": "Ricardo",
        "gancho": "Trabaja solo, cobra por honorarios o por su oficio y es el que más gana de los tres, aunque casi no paga renta.",
        "persona": [
            "Hombre (97 %) de 40 a 49 años (39 %) o de 50 a 59 (24 %), casado (58 %) y jefe de su hogar (78 %).",
            "Muy estudiado: universitario (35 %), con maestría (23 %) o especialización (13 %).",
            "Trabaja solo, sobre todo en servicios (71 %) o comercio (21 %). Cobra por honorarios (56 %) o trabaja en su oficio (25 %).",
            "Trabaja desde su casa (31 %) o en una oficina o local (30 %), y decide él mismo qué hace (88 %). Se independizó por tener más independencia (76 %).",
            "Lleva de 6 a 10 años (41 %) o de 11 a 20 (34 %) trabajando así.",
            "Ganancia mediana de 25 millones de pesos al mes: el 68 % se lleva entre 20 y 40. Casi ninguno dice cuánto vende (8 de 48).",
            "No pagó impuesto de renta (69 %) y en su hogar no hay ni tarjeta de crédito ni crédito de vivienda (53 %). Sí paga impuesto de vehículo (76 %).",
            "Vive en casa (65 %), muchos en estrato 4 (29 %), en Bogotá (25 %) o en otros municipios (33 %): 23 % en el casco urbano y 10 % en zona rural.",
        ],
        "advertencias": [
            "Junta a dos perfiles que en la versión 1 estaban separados: profesionales por honorarios (56 %) y comerciantes o personas de oficio (44 %). Por separado eran muy frágiles.",
            "Casi todos entran a la pequeña empresa por lo que ganan, no por lo que venden: solo 8 de 48 reportaron ventas.",
            "Cada actividad al detalle sale de 1 o 2 encuestados.",
            "Solo 3 de los 48 encuestados son mujeres.",
        ],
    },
}

CONCLUSIONES = [
    "Dos preguntas bastan para separar a los dueños de pequeña empresa en tres segmentos sin cruces: ¿tiene empleados? y, si los tiene, ¿su empresa es de industria o de comercio y servicios?",
    "Tener empleados no significa ganar más: el que trabaja solo se lleva unos 25 millones al mes, más que el dueño de comercio o servicios (18) y que el industrial (11).",
    "La formalidad va con los empleados: 2 de cada 3 dueños con empleados pagaron renta; entre los que trabajan solos, menos de 1 de cada 3.",
    "Comercio y servicios es el segmento más emprendedor: casi la mitad (48 %) se independizó para montar su empresa y el 35 % decide con socios.",
    "Estas cifras son más firmes que las de los seis grupos (margen de error de 20 % a 25 %, frente a 24 % a 42 %), pero el DANE todavía pediría leerlas como orden de magnitud.",
]

COMPARA = {
    "ganancia": "Ricardo, que trabaja solo, tiene la ganancia mediana más alta (25 millones) y Fernando la más baja (11).",
    "mujeres": "Ninguno es de mayoría femenina; el industrial es el que tiene más mujeres.",
    "renta": "Los que trabajan solos casi no pagan renta, aunque son los que más ganan.",
    "pension": "Los dueños con empleados cotizan más a pensión que los que trabajan solos.",
    "arriendo": "En los tres, entre un tercio y casi la mitad vive en arriendo.",
    "empezo": "Mauricio es el que más se independizó para montar su empresa; Ricardo casi nunca.",
}
