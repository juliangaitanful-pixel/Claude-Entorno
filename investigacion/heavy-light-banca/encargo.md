# Encargo: rediseño de la visual "Del light al heavy"

## Quién lo pide y para qué
Julián (Colombia, trabaja en estrategia y diseño para servicios financieros) quiere entender quién es el **heavy user** y quién es el **light user** de servicios financieros digitales en Colombia, y los segmentos intermedios: cuántos son, cómo son, qué hacen, qué productos tienen, cómo se conectan, dónde están. La visual se publica en su GitHub Pages: `investigacion/heavy-light-banca/index.html`.

## Lo que le gustó de la versión actual (mantener)
- La **barra de espectro clicable** de light a heavy: cada segmento es un botón y al hacer clic se abre su perfil. "Esos botones funcionan bien."
- Una pestaña por encuesta y una pestaña "Comparativo".
- Las tres encuestas **no se mezclan**: cada una se muestra por separado, con lo que dice, sus arquetipos y sus límites.

## Lo que no le gustó (corregir)
- **No dice cuántos son en número**, solo en porcentaje. Siempre mostrar personas, hogares o negocios en número (por ejemplo "3,6 millones de personas") además del porcentaje.
- La redacción de cada segmento se siente **pobre**: no alcanza a dimensionar quién es.
- **Datos regados**, "tirados": filas sueltas sin orden, categorías mezcladas (por ejemplo educación primaria y universitaria como filas sueltas mezcladas con edad).
- El diseño visual no le agrada mucho.

## Cómo quiere leer cada segmento
1. Un **retrato en una frase o dos**: "Este segmento se caracteriza por… Mayoritariamente lo vas a encontrar como…".
2. **Lo que más lo distingue**: los rasgos que más pesan para identificarlo, en orden descendente (están en `distingue` de cada segmento: diferencia en puntos frente al promedio del universo).
3. Luego el detalle, por **categorías fijas y siempre en el mismo orden** en todos los segmentos de esa encuesta. Distribuciones (edad, educación, región, sector, etc.) se muestran como una sola barra apilada, no como filas sueltas.

## Datos
Todo está en `resultados/fichas.json` (no inventar cifras; todo número mostrado debe salir de ahí). Estructura:
- `findex`, `emicron`, y `geih.cuenta_propia`, `geih.patrones` (la GEIH se muestra con dos universos separados: trabajadores por cuenta propia y patrones o empleadores, ambos con negocios en rango de micro o pequeña empresa por el Decreto 957 de 2019; ver `geih.filtro`).
- Cada uno tiene `categorias` (id, nombre, qué cuenta), `segmentos` (ordenados de light a heavy) y `universo`.
- Cada segmento: `nombre`, `pct` (% del universo), `abs` (número de personas, hogares o negocios), `n` (encuestas), `muestra_pequena` (menos de 30 encuestas), `valores` (lista con `cat`, `t`, `v` %, `ref` % del universo, `grupo` si es parte de una distribución, `def` si es una variable con la que se definió el segmento), `distingue` (top 6 por diferencia, sin variables de definición), `medianas`.
- Findex tiene además `universo.pct_adultos`, `universo.poblacion_adulta`, `fuera` (adultos sin cuenta en entidad financiera, que no se miden) y `pct_adultos` por segmento.

## Las tres fuentes
- **Global Findex 2025** (Banco Mundial, https://microdata.worldbank.org/catalog/7885). Personas de 15+ en Colombia, 1.000 entrevistas. Solo quienes tienen cuenta en entidad financiera (38,6 % de los adultos, 366 entrevistas) responden la frecuencia. Segmentos por dos ejes: frecuencia (saca o envía plata cada semana o no) y amplitud (3 o más de 6 funciones digitales: consultar saldo, pagar facturas, comprar en línea, pagar en tienda con celular o tarjeta, pedir crédito por celular, remesas digitales). Segmentos: Light (no semanal, hasta 2), Frecuente de rutina (semanal, hasta 2), Ocasional resolutivo (no semanal, 3+), Heavy (semanal, 3+). Es la única fuente que mide **uso y frecuencia**. Límites: muestra pequeña (75 en heavy, 37 en rutina); no pregunta frecuencia de billeteras; es declarado; la zona rural es la definición del Findex; el número de personas usa la población de 15+ que trae la base (2023, WDI).
- **GEIH octubre 2026** (DANE, https://microdatos.dane.gov.co/index.php/catalog/900). Trabajadores por cuenta propia (9,7 millones) y patrones (563 mil) con negocios en rango de micro o pequeña empresa. Los segmentos salen de qué productos financieros usa **alguien del hogar** (pregunta del hogar): Sin productos, Solo billetera, Solo banco tradicional, Banco + billetera, Crédito sin billetera, Crédito + billetera. Mide **tenencia**, no uso ni frecuencia. No tiene preguntas de celular ni internet. Las ventas solo se preguntan a quien dice tener un negocio; si no, se usa la ganancia para el filtro de tamaño. Se excluyen 49 mil sin dato de ingresos. Patrones: muestras pequeñas por segmento.
- **EMICRON 2025** (DANE, https://microdatos.dane.gov.co/index.php/catalog/914). Micronegocios (hasta 9 personas) de las 24 ciudades principales y áreas metropolitanas: 2,4 millones. Segmentos por cuántos de 6 usos financieros digitales tiene el negocio (acepta transferencias o pagos por internet, acepta tarjeta, banca por internet, ahorró en entidad financiera, crédito de entidad financiera, vende por internet): Solo efectivo (0), Digital básico (1-2), Digital intermedio (3), Digital amplio (4+). Mide **usos del negocio**, no frecuencia. No hay rural. No trae educación del dueño.

## Reglas de redacción
- Español de Colombia, claro, sin jerga ni anglicismos innecesarios (heavy y light sí se usan, son los términos del proyecto).
- Usar nombres y datos tal como vienen en la fuente; si algo es interpretación, que se note como lectura de las cifras.
- Cada cifra visible debe poder rastrearse en `fichas.json`.
- No mezclar fuentes ni sumar porcentajes entre encuestas.
- Citar la fuente con su link en cada pestaña.
