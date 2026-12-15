# GEIH 2026: autoempleados y dueños de pequeña empresa

Filtro sobre la **Gran Encuesta Integrada de Hogares (GEIH)** del DANE, en su mes más reciente publicado: **octubre de 2026**, con el marco 2018 y el factor de expansión `FEX_C18`. Los datos se descargaron el 14 de diciembre de 2026.

- Fuente: [microdatos.dane.gov.co, catálogo 900](https://microdatos.dane.gov.co/index.php/catalog/900/get-microdata) (GEIH 2026, archivo "Octubre 2026.zip").
- Diccionario oficial: `datos/diccionario_datos_GEIH_2026.xlsx`. Una versión resumida (tabla, variable, descripción, categorías) está en `datos/diccionario_variables_resumen.csv`.

## Carpetas

| Ruta | Contenido |
|---|---|
| `datos/geih-2026-10/` | Los 8 módulos de octubre 2026 en CSV (separador `;`, UTF-8; el original del DANE viene en Latin-1) |
| `scripts/filtrar.py` | Filtro y clasificación |
| `resultados/autoempleados_y_duenos.csv` | Filtro 1: cuenta propia + patrón o empleador, con tamaño calculado |
| `resultados/pequena_empresa_ventas.csv` | Filtro 2: pequeña empresa por UVT según las ventas reales (recomendado) |
| `resultados/candidatos_pequena_por_ganancia.csv` | Sin dato de ventas y con ganancia sobre el piso de pequeña (ver abajo) |
| `resultados/umbral_ganancia_pequena.csv` | Piso de ganancia de pequeña por sector y actividad, según la EAM, la EAS y la EAC 2024 |
| `datos/encuestas-empresas-2024/` | Microdata anonimizada de la EAM, la EAS y la EAC 2024, con sus diccionarios |
| `resultados/pequena_empresa_personas.csv` | Filtro 2 por número de personas (11 a 50) |

Para volver a correrlo, desde la raíz del repo (necesita pandas): `python3 investigacion/geih-pequena-empresa/scripts/umbral_ganancia.py` y luego `python3 investigacion/geih-pequena-empresa/scripts/filtrar.py`.

## Filtro 1: quién es autoempleado o dueño

Se usa la variable `P6430` ("En este trabajo … es"), del módulo de ocupados:

- `4` = Trabajador por cuenta propia (autoempleado)
- `5` = Patrón o empleador (dueño de un negocio que contrata a otras personas)

Resultado: **12.979 casos en la muestra**, que equivalen a unos **10,3 millones de personas** expandidas (12.268 por cuenta propia y 711 patrones).

## Filtro 2: pequeña empresa según UVT (Decreto 957 de 2019)

UVT 2026 = **$52.374** (Resolución DIAN 000238 de 2025). Los rangos se aplican a los ingresos anuales por actividades ordinarias:

| Sector | Micro hasta | Pequeña hasta | Mediana hasta |
|---|---|---|---|
| Manufactura | 23.563 UVT ($1.234 M) | 204.995 UVT ($10.736 M) | 1.736.565 UVT |
| Servicios | 32.988 UVT ($1.728 M) | 131.951 UVT ($6.911 M) | 483.034 UVT |
| Comercio | 44.769 UVT ($2.345 M) | 431.196 UVT ($22.584 M) | 2.160.692 UVT |

El sector sale de la rama CIIU Rev. 4 (`RAMA2D_R4`): comercio es la sección G (45–47); servicios, las secciones H a U (49–99); y las secciones A a F, que incluyen agro, minas, energía y construcción, usan los rangos de manufactura. Esa es la regla de la Resolución conjunta 2225 de 2019 para las actividades que no son exclusivamente de servicios o comercio. El anexo oficial asigna sector clase por clase (4 dígitos) y no se pudo descargar, así que aquí la asignación es por sección.

### Cómo se mide: con las ventas que reporta la propia GEIH

El Decreto 957 clasifica por **ventas (ingresos por actividades ordinarias)**. La GEIH 2026 sí pregunta por ellas, pero solo a quien responde que **tiene un negocio de industria, comercio, servicios o una finca** (`P6765 = 7`). Son 1.843 de los 12.979 casos, y a los demás (honorarios, oficios, destajo) solo se les pregunta la ganancia.

- `P3057`: ventas o ingresos totales del negocio el mes pasado (se anualiza × 12)
- `P3059`: ventas de los últimos 12 meses, para negocios agropecuarios o mineros (`P3056 = 2`)
- `P3058S1–S5` (mes) y `P3062S1–S9` (12 meses): costos (salarios, insumos, arriendo, servicios, transporte…)
- `P1800`, `P1801S1–S3`: si tiene empleados y cuántos (pagados, socios, familiares)
- `P6750` / `P550`: ganancia neta del mes y de 12 meses

Con las ventas reales (columna `tamano_ventas`), en octubre de 2026 quedan **21 casos en pequeña empresa ≈ 15.000 personas**: 20 patrones y 1 por cuenta propia. Están en `resultados/pequena_empresa_ventas.csv`. Hay un caso más que ya pasa a mediana y se excluye. Las ventas de los 21 van de $1.291 a $8.400 millones al año, y casi todos tienen entre 3 y 70 trabajadores pagados y llevan contabilidad. Dos de los registros son dos socios de la misma empresa: son personas, no empresas.

Margen observado (ventas − costos) ÷ ventas entre quienes reportan ventas, en mediana: comercio 35 %, servicios 46 %, manufactura 55 %. Ya no se usa un margen supuesto. El script conserva la opción `--margen` y las columnas `ingreso_anual_estimado` y `tamano_uvt`, solo como referencia para quienes no reportan ventas.

| Criterio | Pequeña: casos | Pequeña: personas expandidas |
|---|---|---|
| **Ventas reales (`P3057`/`P3059`), recomendado** | **21** | **≈ 15.000** |
| Ganancia comparada directamente con las UVT | 0 | 0 |
| 11 a 50 personas en la empresa (`P3069`, criterio Ley 905 de 2004) | 475 | ≈ 308.000 |

Ojo con el criterio por personas en los de cuenta propia: `P3069` pregunta cuántas personas hay "donde trabaja", así que un vendedor de una plaza de mercado o un conductor de plataforma puede quedar marcado como empresa grande. Para cuenta propia, ese criterio no es confiable.

## Segmentación MECE de la pequeña empresa (2025)

Universo: **16.403 personas al mes** (202 casos de la muestra de 2025) = pequeña empresa por ventas (11.697) + cuentapropistas autónomos con ingresos de pequeña (4.705).

**Tolerancia por redondeo (5 %).** La gente declara cifras cerradas: el 79 % de las ventas del universo son múltiplos de 10 millones y el 84 % de las ganancias son millones exactos. Por eso entra también quien queda hasta 5 % por debajo del piso de entrada (ventas de pequeña o ganancia de pequeña); por ejemplo, quien dice 18 millones de ganancia al mes cuando el piso de servicios es 18,5, o 95 millones de ventas cuando el piso de manufactura es 97,8. Suma 10 encuestados (unas 1.160 personas al mes; antes eran 192 casos y 15.242 personas). Solo cambia el piso, no el techo. Está en `TOLERANCIA` de `scripts/analisis_anual.py`. Script: `scripts/segmentar_pequena.py`. Resultados: `resultados/segmentos_pequena_2025.csv` (tamaño y margen de error), `resultados/perfil_segmentos_pequena_2025.csv` (perfil) y `resultados/segmentos_pequena_2025_personas.csv` (una fila por persona). Margen de error total por celda en `resultados/margen_error_pequena_2025.csv` (calculado antes de la tolerancia por redondeo; el total actualizado está en `segmentos_pequena_2025.csv`).

**Variables que definen los segmentos (GEIH):**

| Paso | Variable | Regla |
|---|---|---|
| Entra al universo | `P6430` | 4 (cuenta propia) o 5 (patrón o empleador) |
| | `P3057` × 12 o `P3059` + `RAMA2D_R4` | ventas anuales dentro del rango de pequeña del Decreto 957 para su sector, **o** |
| | `P550` o `P6750`/`P6760` + `P3047` + `P3049` | cuenta propia sin ventas, con ganancia anual sobre el piso de una pequeña, que decide su horario (`P3047` = 1 o 2) y su precio (`P3049` = 1 o 2) |
| Nivel 1 | `P6430`, `P1801S1` | **Empresa con empleados** si `P6430` = 5 o `P1801S1` > 0; si no, **unipersonal** |
| Nivel 2, empresas | `RAMA2D_R4` | comercio 45-47, construcción 41-43, industria 10-33, agro o minería 01-09, servicios el resto |
| Nivel 2, unipersonales | `P6765` | 1 = por honorarios; el resto (6 = su oficio, 7 = negocio) = oficio o comercio |

**Tamaño (promedio mensual 2025, con intervalo de confianza del 95 %):**

| Segmento | Casos | Personas | IC 95 % | CV |
|---|---|---|---|---|
| **Empresas con empleados** | 146 | **11.215** | 8.229 – 14.675 | 15 % |
| 1. Empresa comercial | 47 | 1.779 | 1.082 – 2.593 | 23 % |
| 2. Empresa de construcción | 24 | 1.592 | 520 – 3.006 | 41 % |
| 3. Empresa industrial | 33 | 4.263 | 2.066 – 6.910 | 30 % |
| 4. Empresa agropecuaria o minera | 6 | 495 | 35 – 1.329 | 77 % |
| 5. Empresa de servicios | 36 | 3.085 | 1.679 – 4.933 | 27 % |
| **Unipersonales** | 56 | **5.188** | 3.107 – 7.535 | 22 % |
| 6. Profesional independiente por honorarios | 25 | 3.122 | 1.415 – 5.042 | 31 % |
| 7. Independiente de oficio o comercio | 31 | 2.066 | 1.045 – 3.387 | 29 % |
| **Total** | 202 | **16.403** | 12.682 – 20.875 | 13 % |

El DANE considera precisa una estimación con CV de hasta 15 %; con un CV de 15 % a 30 % se usa con cautela, y por encima de 30 % es solo referencial. El segmento 4 tiene 6 casos: no es confiable.

**Perfil de cada segmento:** lo describen variables que no se usaron para definirlo (ventas, ganancia, trabajadores, lugar de trabajo, registro mercantil, contabilidad, pensión, educación, sexo, edad, motivo para ser independiente, antigüedad y horas). Ver `resultados/perfil_segmentos_pequena_2025.csv`.

## Línea base 2025 y comparación con 2026

La GEIH encuesta **hogares distintos cada mes**: no sigue a las mismas personas. Por eso no se puede sumar lo que ganó una persona en el año, ni saber qué empresa concreta cerró. Lo que se hace es: (1) usar la ganancia de los últimos 12 meses (`P550`) cuando la encuesta la pregunta y, si no, la del mes × 12; (2) promediar periodos completos; y (3) comparar enero-octubre de 2026 contra enero-octubre de 2025. Las cifras de personas son el **promedio mensual** del periodo. Cada mes se compara con la UVT de su año (2025: $49.799; 2026: $52.374).

La microdata cruda (22 meses, unos 420 MB) no se sube: `scripts/descargar_geih.py` la baja a `datos/geih-crudo/`, `scripts/analisis_anual.py` arma los grupos y `scripts/caracterizar_cuentapropistas.py` caracteriza a los cuentapropistas. Resultados: `resultados/comparacion_periodos.csv`, `resultados/base2025_pequena_y_candidatos.csv` (un registro por persona), `resultados/base2025_resumen_grupos.csv` y `resultados/caracterizacion_cuentapropistas_C.csv`.

| Grupo (excluyentes) | 2025 (ene-dic) | 2025 (ene-oct) | 2026 (ene-oct) |
|---|---|---|---|
| **A. Pequeña empresa por ventas reales** | 11.500 (152 casos) | 10.800 | 11.300 |
| **B. Cuenta propia sin ventas, con ganancia ya en rango de ventas de pequeña** | 0 | 0 | 0 |
| **C. Cuenta propia sin ventas, con ganancia sobre el piso de ganancia de una pequeña** | 10.900 (122 casos) | 8.800 | 20.300 |
| &nbsp;&nbsp;C1. Autónomos: deciden ellos su horario y su precio | **3.700** (40 casos) | 2.800 | **6.900** |
| &nbsp;&nbsp;C2. Dependientes: quien los contrató decide el horario o el precio | 7.100 (82 casos) | 6.000 | 13.300 |
| D. Patrones sin ventas, con ganancia sobre ese piso (referencia) | 1.200 | 1.500 | 2.100 |

- **Grupo A:** estable entre 2025 y 2026; no se ve una pérdida neta de pequeñas empresas. Todas tienen negocio propio, el 80 % en local fijo, y la mayoría son patrones.
- **Grupo C:** se duplica en 2026. El aumento es gradual desde finales de 2025. El 1 % de ganancias más altas de los cuentapropistas sube de unos $72-84 millones a unos $96 millones al año, más que la UVT. Con 10 a 26 casos por mes, la serie mensual es ruidosa.
- **C2, contratistas dependientes** (`P3047`/`P3049` = quien lo contrató o su cliente principal): el 54 % está en salud (CIIU 86) y el 8 % en administración pública. El 73 % trabaja dentro de entidades de 201 personas o más. Son médicos especialistas de clínicas, contratistas del Estado y similares: en la práctica funcionan como empleados.
- **C1, autónomos: el segmento de "pequeña empresa unipersonal".** El 69 % trabaja solo, el 41 % desde su casa, el 25 % en consultorio u oficina propia y el 11 % puerta a puerta. El 58 % trabaja por honorarios y el 34 % "en su oficio". Por oficio: médicos especialistas con consultorio (14 %), contadores (11 %), desarrolladores de software (6 %), agentes de crédito y finanzas (6 %), abogados, diseñadores, comerciantes y conductores. Su ganancia mediana es de unos $300 millones al año, y el 57 % cotiza a pensión.
- Por la definición legal (ventas), ni C1 ni C2 son pequeña empresa: su ganancia es casi igual a lo que facturan y no alcanza el piso de ventas. C1 es el grupo con **ingresos de pequeña empresa que opera como unipersonal**.

### Para quienes no reportan ventas: piso de ganancia con la EAM, la EAS y la EAC

A 11.136 de los 12.979 casos (la gran mayoría cuentapropistas por honorarios, por oficio o a destajo) la GEIH solo les pregunta la ganancia. Para saber cuánta ganancia corresponde al piso de pequeña empresa se usaron las encuestas anuales de empresas del DANE de 2024. Están en `datos/encuestas-empresas-2024/`, con sus diccionarios, y el cálculo en `scripts/umbral_ganancia.py`:

- **EAM** (manufactura, 6.583 establecimientos), **EAS** (servicios, 6.885 empresas) y **EAC** (comercio, 10.238 empresas).
- Para cada empresa: ganancia = valor agregado − remuneración del personal, que es lo que le queda al negocio después de pagar insumos, servicios y trabajadores. Ventas: `VALORVEN` / `intio` / `VENTA`. Todo pasa a UVT de 2024 ($47.065).
- Se toman las que están en el rango de pequeña por ventas (2.729 en la EAM, 1.479 en la EAS y 5.416 en la EAC), y se calcula su margen y el piso de ganancia = piso de ventas × margen.

| Sector | Margen mediano de las pequeñas | Personal mediano | Piso de ganancia de pequeña (UVT/año) | En pesos de 2026 |
|---|---|---|---|---|
| Comercio | 7,6 % | 18 | 3.384 | ≈ $177 M al año (≈ $15 M al mes) |
| Manufactura | 17,9 % | 26 | 4.220 | ≈ $221 M al año (≈ $18 M al mes) |
| Servicios | 13,5 % | 31 | 4.460 | ≈ $234 M al año (≈ $19 M al mes) |

El detalle por actividad (CIIU) está en `resultados/umbral_ganancia_pequena.csv`. Esa tabla también trae el piso con el percentil 25 del margen, que es más permisivo.

**Prueba con quienes sí reportan ventas.** Con los 1.805 casos de la GEIH que tienen ventas y ganancia: de los 33 que superan el piso de ganancia, solo 9 son pequeña por ventas (27 %). Los otros son micro con márgenes altos, porque los negocios de la GEIH reportan márgenes de 35 % a 55 %, muy por encima del de las pequeñas formales. Si además se exige un lugar de trabajo de 6 o más personas (`P3069 >= 4`), el acierto sube a 55 %, pero se detectan menos casos. Las pequeñas reales casi siempre llevan contabilidad, tienen registro mercantil y 3 o más trabajadores pagados. A los cuentapropistas sin ventas no se les preguntan esas cosas.

**Resultado para quienes no reportan ventas.** 16 casos (≈ 10.000 personas) superan el piso de ganancia y están en `resultados/candidatos_pequena_por_ganancia.csv`. Casi todos son **profesionales por honorarios**: médicos (CIIU 86, varios dentro de hospitales de más de 200 personas), abogados y contadores (69) y consultores (70). En ellos la ganancia es casi igual a lo que facturan, porque tienen pocos costos, así que el margen de las empresas no les aplica. Comparada directamente con el piso de ventas de servicios (32.988 UVT), ninguno llega: el más alto tiene unas 17.900 UVT. **Conclusión: entre los cuentapropistas sin dato de ventas no aparecen pequeñas empresas.** Son profesionales independientes de ingresos altos, no empresas.

## Advertencias

- Es **un solo mes**: las cifras expandidas son del mes. Para tener más casos (sobre todo de pequeña empresa) conviene unir varios meses de 2026; están en el mismo catálogo, de enero a octubre.
- Con 21 casos en la muestra, cualquier desagregación (por departamento o sector) es muy imprecisa.
- Las encuestas de empresas son de 2024 y la GEIH de 2026. Se comparan en UVT de cada año para neutralizar la inflación. Su microdata pública está anonimizada (los valores vienen perturbados), y la EAC agrega la actividad a 16 grupos.
- Las ganancias con código 98/99 (no sabe, no informa) se dejan sin dato.

Variables clave de la salida: `posicion`, `sector_decreto_957`, `ventas_anuales`, `ventas_anuales_uvt`, `costos_anuales`, `margen_observado`, `tamano_ventas`, `ganancia_anual`, `ganancia_anual_uvt`, `ingreso_anual_estimado`, `tamano_uvt` y `tamano_personas`. Además, para caracterizar el negocio: `P3271` (sexo), `P6040` (edad), `P3042` (nivel educativo), `P3067`/`P3562` (registro en Cámara de Comercio/RUT del negocio propio), `P6775` (lleva contabilidad), `P6880` (lugar de trabajo) y `DPTO`.

Seguros: la GEIH no pregunta por seguros de vida ni por seguros privados (revisado en el diccionario 2025 y 2026, y en el texto libre de `P5222S8A1`). La tarjeta «Salud y protección» reúne régimen de salud (`P6100`), cómo cubriría una enfermedad (`P6915`, cuya opción 6 «otro tipo de seguro o cubrimiento» es la única pista de seguros privados: 10 encuestados), pensión, ARL (`P6990`) y caja de compensación (`P9450`). «Bancos y crédito» queda solo con productos financieros (`P5222`).

Ventas y gastos del negocio en las fichas (`scripts/extras_grupos.py`, clave `gastos`): `P3057` (ventas o ingresos totales del mes pasado) y `P3058S1`–`P3058S5` (lo que pagó el mes anterior para el funcionamiento del negocio: salarios u honorarios; insumos o mercancía; arriendo del local; servicios básicos; transporte, mantenimiento y alquiler de equipos). Según el diccionario del DANE solo se preguntan si `P3056 = 1` (tiene negocio de producción, comercio o servicios, a lo que se llega con `P6765 = 7`); a quien trabaja por honorarios, por obra o en su oficio no se le preguntan, sea patrón o cuenta propia. Se muestran, para ventas, gastos y gasto por cada 100 pesos de ventas, el máximo, los límites del 10 % y el 25 % de arriba y de abajo, la mediana y el mínimo (ponderados, cada columna por separado), dos franjas en la misma escala y el reparto del gasto (suma ponderada de cada rubro sobre el gasto total del grupo). Con menos de 5 encuestados con dato no se dan cifras.

## Agrupación natural de las personas (primera propuesta, 2025)

`scripts/agrupar_pequena.py` agrupa las 202 personas (16.403 al mes) del universo aceptado
(pequeña por ventas + cuentapropistas autónomos) por cómo son y cómo viven, no solo por su negocio.
Une, por persona y mes, los módulos de características (P6050, P6070, P6100), datos del hogar
(P4005, P4030S1A1, P5090, P6008, P5222S3/S4/S7), otros ingresos e impuestos (P7495, P7500S1/S2,
P7505, P7510S5, P3367, P3370, P3371) y migración (P3373). Usa distancia de Gower y k-medoides
(30 arranques). Las siluetas de 3 a 8 grupos salen casi iguales (0,10–0,12): la estructura es débil,
así que los grupos son una propuesta para discutir, no tipos "naturales" fuertes. Se dejan 6 grupos,
todos con al menos 18 casos. Los grupos se armaron con los 192 casos que había antes de la tolerancia por redondeo y quedaron fijos (`resultados/grupos_naturales_base192.csv`): los 10 casos nuevos van al grupo de la persona tipo más parecida (2 al grupo 4, 4 al 3, 3 al 5 y 1 al 2). Agrupar otra vez desde cero (`REAGRUPAR=1`) reordena los grupos aunque solo entren 10 casos, otra señal de que son frágiles. Las casillas P5222Sx vacías cuentan como "no tiene"; P7500Sx y P7510Sx
cuentan como "no" cuando la pregunta filtro (P7495, P7505) es "no".
Salidas: `resultados/grupos_naturales_tamano.csv`, `grupos_naturales_perfil.csv`, `grupos_naturales_personas.csv`.

## Fichas tipo persona de los 6 grupos

`fichas/index.html` (personas con tarjetas que se voltean y menú fijo), `fichas/detalle.html` (todas las tablas con gráficas) y `fichas/README.md` (texto) muestran, por grupo: persona tipo,
ingresos (ganancia, ventas y margen), cada pregunta de la agrupación con su peso y qué pregunta la encuesta,
actividad (CIIU), oficio (CIUO), ciudad, tamaño del sitio de trabajo, segundo trabajo y trabajo sin pago,
y advertencias. Regla: si una respuesta reúne el 65 % o más del grupo se dice sola; si no, van las 5 principales.
Se regeneran con `scripts/fichas_html.py` (textos en `scripts/fichas_textos.py`).

## Versión 2: tres segmentos por reglas

Con 192 encuestados (universo antes de la tolerancia por redondeo; la versión 2 no se ha regenerado con ella), el tamaño de los seis grupos naturales tiene un margen de error (coeficiente de
variación) de 24 % a 42 %. Ni con k-medoides de 2 o 3 grupos baja de 18-28 %, y esas fronteras no se
explican con una regla. La versión 2 separa a todos con dos preguntas, sin cruces (MECE):

| Segmento | Regla | Encuestados | Personas al mes | Margen de error |
|---|---|---|---|---|
| 1. Fernando | Con empleados, en industria, construcción o agro | 63 | 6.350 | 23,1 % |
| 2. Mauricio | Con empleados, en comercio o servicios | 81 | 4.684 | 19,5 % |
| 3. Ricardo | Trabaja solo, sin empleados | 48 | 4.207 | 24,7 % |
| Total | | 192 | 15.242 | 13,2 % |

La actividad se muestra a dos dígitos de la CIIU (menos detalle, más encuestados por cifra). Para
regenerar: `python3 scripts/segmentar_v2.py` y luego, con `PREFIJO=segmentos_v2`, los scripts
`fichas_grupos.py`, `margen_grupos.py`, `distribucion_grupos.py` y `vida_y_actividad_grupos.py`; al final
`PREFIJO=segmentos_v2 TEXTOS=fichas_textos_v2 FICHAS_DIR=fichas-v2 ACTIVIDAD=division python3 scripts/fichas_html.py`.
Sale en `fichas-v2/`. La versión 1 (`fichas/`) no cambia.

## Microempresa: las mismas fichas, del lado de abajo (2025)

`fichas-micro/` repite las fichas con el universo de la **microempresa**, con la misma definición de UVT
(Decreto 957 de 2019, UVT 2025 = 49.799) y la misma lógica que la pequeña (`scripts/segmentar_micro.py`):

- **A. Por ventas:** patrones o cuenta propia (P6430 = 4 o 5) con ventas mayores que cero y por debajo del tope
  de microempresa de su sector (industria 23.563 UVT, servicios 32.988, comercio 44.769), con la tolerancia del 5 %.
- **C. Por ganancia:** cuenta propia sin ventas reportadas, que deciden su horario y su precio (P3047 y P3049 = 1 o 2),
  con ganancia mayor que cero y por debajo del piso de ganancia de la pequeña (EAM, EAS y EAC 2024, con la misma tolerancia).
  Nadie cae a la vez en la micro y en la pequeña.

| | Encuestados | Personas al mes |
|---|---|---|
| A. Por ventas | 21.327 | 1.781.588 |
| C. Por ganancia | 93.247 | 5.452.478 |
| Total | 114.574 | 7.234.066 (69 % de los patrones e independientes) |

Con 114.574 encuestados, la agrupación usa CLARA (k-medoides sobre 5 muestras ponderadas de 2.500 encuestados,
`MAX_PAM` en `agrupar_pequena.py`) y los pesos de cada pregunta se calculan con hasta 400 encuestados por grupo.
Se dejaron 6 grupos para comparar con la pequeña; la silueta es baja en todos los k (0,08 a 0,12): los grupos
se parecen entre sí. El margen de error del tamaño de cada grupo es de 1 % a 1,5 %.

Para regenerar (con `UNIVERSO=micro_2025_personas.csv PREFIJO=micro` en el entorno): `segmentar_micro.py`,
`agrupar_pequena.py`, `fichas_grupos.py`, `margen_grupos.py`, `distribucion_grupos.py`, `vida_y_actividad_grupos.py`,
`extras_grupos.py` y al final `TEXTOS=fichas_textos_micro FICHAS_DIR=fichas-micro ACTIVIDAD=division python3 scripts/fichas_html.py`.
`micro_2025_personas.csv` y `micro_personas.csv` (unos 30 MB cada uno) no se suben: salen de los datos crudos.
Los nombres de actividad y oficio vienen de la CIIU Rev. 4 A.C. 2022 y la CIUO-08 A.C. del DANE.

**Ventas y gastos.** Desde esta versión, las tres columnas de la tabla «Cuánto vende y en qué gasta» (vende, gasta,
gasta de cada 100 que vende) salen de las mismas personas: las que reportan ventas y gastos. En la micro, comparar a
todos los que venden (incluidas las fincas, que reportan ventas del año en P3059) con solo los que gastan hacía ver
gastos mayores que las ventas. En la pequeña la tabla pierde 5 encuestados (de 154 a 149).

### Microempresa, versión 2: siete segmentos por dónde trabaja

En la versión 1 de la micro, ocho de las 30 preguntas casi no varían (renta, pensión, empleados, crédito…) y la
agrupación terminó juntando a la gente por su hogar y su vivienda: en un mismo grupo cabían el albañil y la
peluquera. La versión 2 (`fichas-micro-v2/`, `scripts/segmentar_micro_v2.py`) separa a todos con una regla,
sin cruces (MECE), según P6880 («¿Dónde realiza principalmente su trabajo?»). Quien trabaja en otras viviendas
o en una obra se parte en construcción (CIIU 41 a 43, o en obra) y servicios en casas de otros.

| Segmento | Persona | Encuestados | Personas al mes | % | Margen de error | Le queda al mes (mediana) |
|---|---|---|---|---|---|---|
| 1. Trabaja en su casa | Gloria | 30.589 | 1.826.811 | 25,3 % | 1,0 % | 600 mil |
| 2. En el campo (y minas) | Ramiro | 13.041 | 1.352.780 | 18,7 % | 1,3 % | 600 mil |
| 3. En un local o kiosco | Fabián | 17.753 | 1.124.654 | 15,5 % | 1,4 % | 1,5 millones |
| 4. En la calle o de puerta en puerta | Édgar | 16.921 | 954.228 | 13,2 % | 1,5 % | 700 mil |
| 5. En un vehículo | Jhon | 15.902 | 850.976 | 11,8 % | 1,4 % | 1 millón |
| 6. Servicios en casas de otros | Luz Marina | 12.063 | 638.128 | 8,8 % | 1,6 % | 600 mil |
| 7. Construcción, donde el cliente | Orlando | 8.305 | 486.489 | 6,7 % | 2,0 % | 1,1 millones |

Para regenerar: `python3 scripts/segmentar_micro_v2.py` y luego, con `UNIVERSO=micro_2025_personas.csv PREFIJO=micro_v2`,
`fichas_grupos.py`, `margen_grupos.py`, `distribucion_grupos.py`, `vida_y_actividad_grupos.py`, `extras_grupos.py` y
`TEXTOS=fichas_textos_micro_v2 FICHAS_DIR=fichas-micro-v2 ACTIVIDAD=division python3 scripts/fichas_html.py`.
La versión 1 de la micro (`fichas-micro/`) no cambia.
