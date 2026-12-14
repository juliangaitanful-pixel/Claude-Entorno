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
| `resultados/pequena_empresa_uvt_margen20.csv`, `..._margen10.csv` | Filtro 2 por UVT, con supuesto de margen (ver abajo) |
| `resultados/pequena_empresa_personas.csv` | Filtro 2 por número de personas (11 a 50) |

Para volver a correrlo, desde la raíz del repo: `python3 investigacion/geih-pequena-empresa/scripts/filtrar.py [--margen 0.10]` (necesita pandas).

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

### El problema: la GEIH mide ganancia, no ventas

El Decreto 957 clasifica por **ingresos (ventas)**, pero la GEIH solo pregunta por la **ganancia neta**:

- `P550`: ganancia neta del negocio en los últimos 12 meses (la medida principal aquí)
- `P6750` / `P6760`: ganancia del mes pasado y a cuántos meses corresponde (se usa si falta `P550`)

Si se compara la ganancia directamente con los rangos, **nadie llega a pequeña empresa**. La ganancia anual más alta de la muestra es de $1.200 millones (≈ 22.900 UVT): son dos patrones que reportan 100 millones al mes, una cifra redonda que puede ser un tope de la base anonimizada. Aun así quedan por debajo del piso más bajo de pequeña, 23.563 UVT. La mediana es de unas 250 UVT al año (≈ $13 millones). Por eso el script ofrece dos lentes adicionales:

| Criterio | Pequeña: casos | Pequeña: personas expandidas |
|---|---|---|
| Ganancia = ingresos (margen 100 %) | 0 | 0 |
| Ingresos ≈ ganancia ÷ 20 % de margen | 19 (15 patrones, 4 cuenta propia) | ≈ 14.000 |
| Ingresos ≈ ganancia ÷ 10 % de margen | 64 (39 patrones, 25 cuenta propia) | ≈ 57.000 |
| 11 a 50 personas en la empresa (`P3069`, criterio Ley 905 de 2004) | 475 (52 patrones, 423 cuenta propia) | ≈ 308.000 |

En los filtros por UVT se excluyen los casos que ya pasan a mediana empresa. El margen es un supuesto y conviene escogerlo por sector. Ojo con el criterio por personas en los de cuenta propia: `P3069` pregunta cuántas personas hay "donde trabaja", así que un vendedor de una plaza de mercado o un conductor de plataforma puede quedar marcado como empresa grande. Para cuenta propia, ese criterio es poco confiable.

## Advertencias

- Es **un solo mes**: las cifras expandidas son del mes. Para tener más casos (sobre todo de pequeña empresa) conviene unir varios meses de 2026; están en el mismo catálogo, de enero a octubre.
- Con 19 o 64 casos en la muestra, cualquier desagregación (por departamento o sector) es muy imprecisa.
- Las ganancias con código 98/99 (no sabe, no informa) se dejan sin dato.

Variables clave de la salida: `posicion`, `sector_decreto_957`, `ganancia_anual`, `ganancia_anual_uvt`, `ingreso_anual_estimado`, `tamano_uvt` y `tamano_personas`. Además, para caracterizar el negocio: `P3271` (sexo), `P6040` (edad), `P3042` (nivel educativo), `P3045S1`/`S2` (registro en Cámara de Comercio/RUT), `P6775` (lleva contabilidad), `P6880` (lugar de trabajo) y `DPTO`.
