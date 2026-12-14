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
| `resultados/pequena_empresa_personas.csv` | Filtro 2 por número de personas (11 a 50) |

Para volver a correrlo, desde la raíz del repo: `python3 investigacion/geih-pequena-empresa/scripts/filtrar.py` (necesita pandas).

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

## Advertencias

- Es **un solo mes**: las cifras expandidas son del mes. Para tener más casos (sobre todo de pequeña empresa) conviene unir varios meses de 2026; están en el mismo catálogo, de enero a octubre.
- Con 21 casos en la muestra, cualquier desagregación (por departamento o sector) es muy imprecisa.
- Las ganancias con código 98/99 (no sabe, no informa) se dejan sin dato.

Variables clave de la salida: `posicion`, `sector_decreto_957`, `ventas_anuales`, `ventas_anuales_uvt`, `costos_anuales`, `margen_observado`, `tamano_ventas`, `ganancia_anual`, `ganancia_anual_uvt`, `ingreso_anual_estimado`, `tamano_uvt` y `tamano_personas`. Además, para caracterizar el negocio: `P3271` (sexo), `P6040` (edad), `P3042` (nivel educativo), `P3067`/`P3562` (registro en Cámara de Comercio/RUT del negocio propio), `P6775` (lleva contabilidad), `P6880` (lugar de trabajo) y `DPTO`.
