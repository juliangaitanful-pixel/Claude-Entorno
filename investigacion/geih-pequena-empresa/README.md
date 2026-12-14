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

## Año completo: noviembre de 2025 a octubre de 2026

Para tener más casos se juntaron 12 meses de la GEIH (158.842 autoempleados y dueños en la muestra). Las cifras de personas son el **promedio mensual del año** (factor de expansión ÷ 12), y cada mes se compara con la UVT de su año (2025: $49.799; 2026: $52.374). La microdata cruda no se sube (unos 700 MB): `scripts/descargar_geih.py` la baja a `datos/geih-crudo/` y `scripts/analisis_anual.py` hace el análisis. Resultados: `resultados/anual_pequena_y_candidatos.csv` (un registro por persona), `resultados/anual_resumen_grupos.csv` y `resultados/comparacion_octubre_2025_2026.csv`.

| Grupo (excluyentes) | Casos | Personas (promedio mes) |
|---|---|---|
| **A. Pequeña empresa por ventas reales** | 175 | **≈ 11.900** (167 patrones; 8 cuenta propia, de ellos 3 trabajan solos) |
| **B. Cuenta propia sin ventas cuya ganancia ya está en el rango de ventas de pequeña** | 0 | 0 |
| **C. Cuenta propia sin ventas con ganancia sobre el piso de ganancia de una pequeña (candidatos)** | 225 | **≈ 20.400** (82 casos y ≈ 6.300 personas trabajan solos) |
| D. Patrones sin ventas con ganancia sobre ese piso (referencia) | 22 | ≈ 1.800 |

**Quiénes son los del grupo A.** Todos tienen negocio propio, el 80 % en local fijo. Sus actividades principales son comercio al por menor (19 %), construcción (20 %), comercio al por mayor y manufactura. Su ganancia mediana es de $120 millones al año.

**Quiénes son los del grupo C.** El 81 % trabaja **por honorarios o prestación de servicios**, el 42 % en salud (CIIU 86), el 7 % en administración pública (contratistas del Estado), y el resto en finanzas, software, servicios jurídicos y contables. El 81 % tiene título universitario o posgrado. Su ganancia mediana es de $300 millones al año ($25 millones al mes), y ninguno pasa de 22.900 UVT, por debajo del piso de ventas de servicios (32.988 UVT). Como su ganancia es casi lo mismo que facturan, **por la definición de la ley (ventas) no son pequeña empresa**. Tienen el ingreso de una pequeña empresa, pero son profesionales independientes. Para una lectura de "segmento con ingresos de pequeña empresa", A + C suman unas 32.300 personas al mes.

**Octubre 2025 contra octubre 2026.** Grupo A: 10 casos (≈ 4.300 personas) en 2025 contra 21 (≈ 15.100) en 2026. Pero de un mes a otro el grupo A va de 8 a 22 casos, así que la diferencia es sobre todo ruido de muestra y **no permite concluir que hayan aparecido o desaparecido pequeñas empresas**. Para eso sirve más el promedio de 12 meses.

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
