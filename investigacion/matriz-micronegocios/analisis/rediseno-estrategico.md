# Rediseño estratégico: matriz "Cómo le hablan al micronegocio"

*Acuerdo entre diseño estratégico y auditoría UX. Una sola propuesta.*

## 1. Idea central y jerarquía de lectura

**Idea central:** *La banca cree que al micronegocio le falta plata, y el mercado está en otro lado: la mitad de los micronegocios vive en los cuadrantes de capacidades.*

La lectura es progresiva, en tres capas: **mapa → cuadrante → detalle**.
- **5 segundos (mapa):** la matriz completa en el primer pantallazo, con los cuatro nombres de cuadrante y una cifra grande en cada uno. En Marcas es el número de marcas; en Arquetipos, el % de micronegocios.
- **30 segundos (cuadrante):** el zoom despliega la *descripción* del cuadrante: de qué trata, a quién le habla, con qué productos y por qué.
- **3 minutos (detalle):** los ejes hijos, todas las marcas y ofertas, las fichas, "A nadie le hablan" y los hallazgos.

## 2. Layout

### Cabecera (escritorio con 1.200 px útiles; teléfono de 390 px con 16 px de margen)
- **Título en una línea:** "Cómo le hablan al micronegocio" (40/28 px). El subtítulo largo se elimina.
- **Tesis en una línea** (20/17 px). Cambia según la vista.
- **Barra de controles de 44 px pegada al mapa:**
  - selector Marcas | Arquetipos;
  - botón "Cómo leer", que despliega la leyenda y los filtros de emoción.
- **El mapa empieza antes de los 180 px** en escritorio y de los 220 px en teléfono.

### Mapa, vista Marcas
- **Escritorio:** la matriz de 720×720 px a la izquierda y un panel fijo de 400 px a la derecha, con un alto máximo igual al de la matriz y scroll interno.
  - Los nombres de cuadrante van **dentro** de cada esquina (18 px, peso 700), con el número de marcas a 32 px.
  - Los ejes madre se rotulan a 14 px sobre las líneas centrales.
  - Los logos llevan su nombre, con una regla anti-choque: si dos se pisan, la etiqueta se desplaza con una línea guía.
  - El panel muestra la ficha de la marca tocada. Si no hay ninguna tocada, muestra la tesis.
- **Teléfono:** una matriz de 358 px con logos de 28 px sin nombre. La ficha se abre en una hoja inferior al 60 % del alto.

### Mapa, vista Arquetipos

**La barra de sectores es la clave de color de la matriz.** Por eso no va fija arriba de la página: va justo encima de la matriz de Arquetipos, entre la barra de controles y el mapa. En Marcas no aparece, porque esa vista no codifica por sector; vuelve en el zoom, dentro de "A quién le habla".

- **Título, siempre escrito (15 px, peso 700):** "De cada 100 micronegocios en Colombia, cuántos son de cada sector".
- **Fuente, al lado (13 px):** "EMICRON 2024, DANE · 5,3 millones de micronegocios".
- **La barra:** 100 % del ancho y 20 px de alto, sin texto dentro de los segmentos, para que nada se corte.
- **La leyenda va debajo y siempre visible.** Cada sector lleva su punto de color, su nombre completo y su cifra, en el mismo orden que la barra: "● Comercio 23,9", "● Agro 21,5", "● Transporte 11,9", "● Manufactura 10,0", "● Servicios 9,7", "● Alojamiento y comida 8,3", "● Construcción 5,7", "● Otros 9,1".
  - En escritorio va en una fila de 8 (13 px).
  - En teléfono, en una grilla de 2 columnas × 4 filas (13 px, unos 100 px de alto). El nombre del sector nunca se reemplaza por un número solo.
- **Interacción:** al tocar un sector en la barra o en la leyenda, en la matriz se resaltan sus franjas y todo lo demás baja al 30 %.

Cada cuadrante muestra solo tres cosas. **No lleva chips.**
1. **Un bloque de peso** anclado al centro de la matriz:
   - su área es proporcional al peso de mercado aproximado (§3) y el lado mayor ocupa el 80 % del cuadrante;
   - está dividido en franjas por sector, con los colores actuales.
   - Así, la red llena casi su cuadrante y el financiador queda en menos de la mitad.
2. **La cifra** en la esquina exterior, a 40 px: "26 %", con "≈1,4 M micronegocios" debajo.
3. **Una línea de reparto:** "7 lo eligen primero · 5 de plan B".

Debajo de la matriz va una segunda **barra del 100 %**, de 32 px de alto.
- **Título:** "De cada 100 micronegocios, a cuántos les habla cada cuadrante (aproximación, ver método)".
- **Etiquetas:** nombre y cifra, fuera de la barra, en una lista. En teléfono se apilan en una columna.
- **Reparto:** Red 26,4 · Escuela 25,3 · Comunidad 14,8 · Financiador 7,8 · **A nadie le hablan 16,8** (rayado) · Otros sectores sin arquetipo 9,1.

### El zoom (las dos vistas comparten estructura)
Al tocar un cuadrante, el zoom ocupa el lugar del mapa, en el mismo plano. **No es otro mapa lleno: es la descripción del cuadrante.**

**Navegación, siempre visible.** Es una barra de 56 px pegada (sticky) al borde superior del plano:
- **Volver:** botón "⊞ Los 4 cuadrantes" a la izquierda. Es de 44 px, con fondo de tinta y texto blanco.
- **Mini-matriz:** junto al botón va una mini-matriz de 2×2 (40 px) con el cuadrante activo relleno. Al tocar cualquiera de sus celdas se salta a ese cuadrante.
- **Entre cuadrantes:** en el centro, "‹ El financiador ›" con flechas al cuadrante anterior y al siguiente.
- **Teclado y gestos:** las flechas del teclado y Esc funcionan. En teléfono también se cambia de cuadrante deslizando en horizontal.

**El plano de 4 subcuadrantes.** Repite la gramática de la matriz madre:
- Los ejes hijos cruzan el plano y se rotulan en su propia línea, por ejemplo "X: ¿Qué tipo de plata? Cobrar ↔ Prestar". Se elimina "Abre «…»".
- Cada subcuadrante lleva su nombre dentro de la esquina, a 15 px y peso 700. Los nombres están en la tabla de abajo.
- **En Marcas,** cada subcuadrante muestra los logos con nombre en su posición (`CH.b`) y el número de marcas.
- **En Arquetipos,** cada subcuadrante muestra:
  - un bloque de peso (área = suma aproximada de sus principales) con su cifra;
  - los principales como puntos llenos con nombre;
  - los secundarios como anillos sin nombre, con el nombre al pasar el cursor.
- **Subcuadrante vacío:** se rellena con rayado y la palabra "Nadie". Es un hallazgo, no un hueco.
- Al tocar un subcuadrante se abre el **detalle** (bloque 5), filtrado a ese subcuadrante.

**La descripción del cuadrante convive con el plano:**
1. **De qué trata.** El nombre a 32 px, la creencia (texto `qd`) y una frase desde los ejes madre, por ejemplo: "Le falta capacidad antes que plata, y la consigue con otros".
2. **A quién le habla.**
   - El peso del cuadrante y su barra por sector (§3).
   - Los arquetipos principales, con punto de color de sector y ordenados por peso.
   - "Plan B para: …" en una línea aparte.
   - El texto `por`.
3. **Con qué le habla y por qué.** Tres tarjetas, cada una con producto y marca en negrita más la cita del arquetipo. Por ejemplo:
   > **Interactuar: crédito + curso de costos**
   > "Pido crédito para maquinaria, pero con tasas claras…"
4. **Qué le falta.** El texto `vacio`, en un recuadro rayado.
5. **Detalle, plegado:** "Ver las N ofertas". Contiene la tabla actual y las fichas.

En Marcas, el bloque 3 va antes que el bloque 2.

**Escritorio:**
- Bajo la barra de navegación, el plano de 560×560 px a la izquierda.
- A la derecha, una columna de 560 px con los bloques 1 a 4.
- Debajo, a ancho completo, el bloque 5.

**Teléfono:**
- El zoom ocupa la pantalla completa, con la barra de navegación fija arriba y un paginador de 4 puntos.
- Debajo van el bloque 1, el plano de 358 px (nombres de subcuadrante a 13 px, logos y puntos sin nombre) y los bloques 2, 3 (carrusel horizontal), 4 y 5.

### Los 16 subcuadrantes

Los ejes hijos salen de `CH`. Las marcas van según `CH.b`; los arquetipos, según `cx` y `cy` de `cruce.json`. El peso suma solo los arquetipos principales.

**El banco de la comunidad.** X: Proteger y ahorrar ↔ Prestar. Y: Comunidad de origen ↔ Comunidad en la operación.

| Lado X | Lado Y | Subcuadrante | Marcas | Arquetipos (peso) |
|---|---|---|---|---|
| Proteger | Operación | **La red que protege** | Crezcamos | plaza de mercado, ambulante (≈7,5 %) |
| Prestar | Operación | **El crédito que visita** | Agrario, Mundo Mujer | pecuario, artesano (≈7,4 %) |
| Proteger | Origen | **El ahorro de la casa** | Caja Social | solo plan B (café) |
| Prestar | Origen | **La cooperativa que presta** | Bancoomeva | solo plan B (acuicultor) |

**La red de empresarios.** X: Gestión y finanzas ↔ Oficio y técnica productiva. Y: Un asesor de la entidad ↔ Otros empresarios.

| Lado X | Lado Y | Subcuadrante | Marcas | Arquetipos (peso) |
|---|---|---|---|---|
| Gestión | Empresarios | **El club de empresarios** | Occidente, Interactuar | panadería, bar (≈4,1 %) |
| Oficio | Empresarios | **El gremio del oficio** | Nadie | solo plan B (confección) |
| Gestión | Asesor | **El asesor de cuentas** | Bancamía | taller, ferretería (≈9,6 %) |
| Oficio | Asesor | **El técnico en la finca** | Contactar | acuicultor, café, carpintería (≈12,8 %) |

**El financiador.** X: Cobrar y mover la plata ↔ Prestar. Y: La app, autoservicio ↔ Un gerente u oficina.

| Lado X | Lado Y | Subcuadrante | Marcas | Arquetipos (peso) |
|---|---|---|---|---|
| Cobrar | Gerente | **La ventanilla** | Bogotá, BBVA | solo plan B |
| Prestar | Gerente | **El gerente que presta** | Popular, AV Villas, Serfinanza | maestro de obra, hospedaje (≈7,8 %) |
| Cobrar | App | **La billetera** | DaviPlata, Davivienda | solo plan B |
| Prestar | App | **El préstamo exprés** | Banco W | solo plan B |

**La escuela del emprendedor.** X: Herramientas digitales para vender ↔ Gestión y finanzas. Y: Contenido por su cuenta ↔ Programa estructurado.

| Lado X | Lado Y | Subcuadrante | Marcas | Arquetipos (peso) |
|---|---|---|---|---|
| Digital | Programa | **La aceleradora digital** | Bancolombia | ropa (≈4,8 %) |
| Gestión | Programa | **La escuela de finanzas** | Mibanco, Fundación delamujer | confección (≈2,0 %) |
| Digital | Contenido | **El tutorial en la app** | Nequi | tienda, accesorios tecnológicos, platos, restaurante (≈13,6 %) |
| Gestión | Contenido | **Las cuentas por mi cuenta** | Nadie | peluquería (≈4,9 %) |

**Lectura que el plano hace evidente (texto de apoyo):**
- Todo el mercado del financiador está en "El gerente que presta", mientras sus billeteras solo son plan B.
- "El tutorial en la app", con una sola marca, carga el 13,6 %.
- La peluquería vive donde no hay ninguna marca.

### Cierre (ambas vistas)
- "A nadie le hablan": cuatro tarjetas, cada una con su cifra (transporte 11,9 %).
- **Tres hallazgos**, cada uno con una cifra de 48 px, en lugar de seis tarjetas.
- El método va en un desplegable.

## 3. Peso de mercado y reparto por sector

**Método (rotulado en la página):**
> Aproximación: el peso EMICRON 2024 de cada sector se reparte en partes iguales entre sus arquetipos de Banca de las Oportunidades, y cada arquetipo suma al cuadrante donde es principal. No es una medición por arquetipo, porque esa medición no existe.

Ejemplos: el comercio (23,9 %) tiene 5 arquetipos, de 4,8 % cada uno. El agro (21,5 %) tiene 4, de 5,4 % cada uno. Los secundarios no suman al peso.

| Cuadrante | Peso | Micronegocios | Sectores |
|---|---|---|---|
| Red de empresarios | 26,4 % | ≈1,40 M | agro 10,8 · comercio 9,6 · manufactura 4,0 · alojamiento 2,1 |
| Escuela del emprendedor | 25,3 % | ≈1,34 M | comercio 14,3 · servicios 4,8 · manufactura 4,0 · alojamiento 2,1 |
| Banco de la comunidad | 14,8 % | ≈0,79 M | agro 10,8 · alojamiento 2,1 · manufactura 2,0 |
| Financiador | 7,8 % | ≈0,41 M | construcción 5,7 · alojamiento 2,1 |

**Gráfico:** cada cuadrante tiene una barra horizontal apilada de 12 px.
- Su largo se mide **sobre la escala del 100 % del mercado**, para que los cuatro cuadrantes se comparen a ojo.
- Las etiquetas van fuera de la barra, en una lista con punto de color ("Agro 10,8 %"). Nunca se cortan.
- El mosaico del mapa usa los mismos datos y el mismo orden de sectores.

## 4. Eliminar, esconder, conservar

- **Se elimina:** el subtítulo largo, la cinta EMICRON fija arriba (sin título ni leyenda; se reemplaza por la barra rotulada junto a la matriz), los chips del mapa de Arquetipos, los conteos "1 · 4 · 1", las tablas abiertas, "Ejes del zoom", "Emociones", los logos sin nombre, "Abre «…»", el enlace "zoom ↗" y el botón "Volver" junto a los selectores.
- **Se esconde tras un toque:** la leyenda, los filtros, las ofertas y fichas de arquetipo, la ficha de marca y el método.
- **Se conserva:** los dos niveles de ejes, los nombres de cuadrante, las frases de tesis, la convención lleno = principal, los colores de sector, las citas, la ficha de marca y "A nadie le hablan".

## 5. Sistema visual

- **Espacio:** base de 8 px, con 64 px entre secciones y 24 px dentro de las tarjetas. Los cuadrantes van en un tinte del 4 %, sin bordes.
- **Tipografía:** la familia actual en cinco tamaños (40 / 24 / 18 / 15 / 13 px). Las cifras van en peso 700 y con números tabulares. El texto de apoyo va en #4A4A4A, que cumple contraste AA.
- **Color:** se conservan los ocho colores de sector. La tinta es casi negra, con un solo acento para la selección. Las ausencias van en rayado gris oscuro.
- **Estados:** el hover muestra un contorno de 2 px. Al seleccionar, el resto baja al 40 %. El zoom entra desde la esquina tocada en 250 ms. El panel nunca muestra una ficha que no esté en pantalla. Las áreas táctiles miden 44 px como mínimo.
