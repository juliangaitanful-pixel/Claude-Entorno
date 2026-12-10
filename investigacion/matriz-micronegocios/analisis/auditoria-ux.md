# Auditoría UX: matriz "Cómo le hablan al micronegocio"

Revisé las capturas de escritorio (1400 px) y de teléfono (390 px), en las vistas Marcas y Arquetipos, con mapa general y con zoom.

## 1. Diagnóstico

**1. No hay una pieza principal: el mapa compite con todo lo demás.** *Dónde:* en ambas vistas. El H1 ocupa dos líneas, debajo van la bajada, los botones Marcas/Arquetipos, la leyenda, los filtros de emoción y una frase de tesis en negrita. El mapa empieza a unos 400 px en escritorio y a unos 770 px en teléfono. *Por qué duele:* el lector lee cinco bloques de texto antes de ver la matriz y llega cansado a lo que vino a ver.

**2. En Arquetipos, el cuadrante no se lee como cuadrante.** *Dónde:* en el mapa general de Arquetipos. Cada cuadrante es una nube de chips que deja vacío entre el 60 y el 70 % de su área, y la posición dentro del cuadrante no significa nada. *Por qué duele:* los ejes madre dejan de explicar algo. Es justo lo que pide Julián: por qué están ahí, cómo se distribuyen y cuánto pesan.

**3. No se ve el peso de mercado.** *Dónde:* en las barras de sector de cada cuadrante ("1 · 4 · 1 · 1 · 1"). Cuentan chips, no micronegocios. La barra de EMICRON (5,3 millones) solo aparece arriba como cinta global, con etiquetas cortadas ("Transporte 11…", "Cons…", "Otros 5 9,…"). En teléfono pierde los nombres y quedan solo porcentajes. *Por qué duele:* no se puede responder "¿qué parte del mercado vive en este cuadrante?", que es la pregunta de negocio.

**4. Las tablas están apiladas sin ritmo.** *Dónde:* en la sección bajo el mapa de Arquetipos. Son cuatro bloques en dos columnas y cada uno repite la misma secuencia: chips → por qué → tabla de 8 a 13 filas → lo que falta → logos. La página mide 5.000 px en escritorio y 11.000 px en teléfono. *Por qué duele:* todo tiene el mismo peso visual, así que no hay pausas ni un dato que sobresalga. Es el "todo apachurrado" que describe Julián, y los arquetipos se explican uno por uno en vez de explicar el cuadrante.

**5. La ficha lateral está desbalanceada y a veces no corresponde a lo que se ve.** *Dónde:* en escritorio. La ficha de Tienda de barrio mide unos 1.800 px, mientras el mapa termina en unos 1.200 px. Queda un hueco blanco grande a la izquierda y la sección siguiente empieza desfasada. En el zoom de "El financiador" la ficha sigue mostrando Banco Mundo Mujer, que no está en ese cuadrante. *Por qué duele:* rompe la relación entre lo que se toca y lo que se lee.

**6. Las etiquetas se solapan en el mapa de Marcas en teléfono.** *Dónde:* "Caja Social" queda encima de "Banco Agrario", y se pisan Banco Popular, AV Villas y Serfinanza, y también "Fundación delamujer" con la línea del eje. En el zoom de Arquetipos hay logos de marca sueltos, sin nombre y en baja opacidad, mezclados con los chips. *Por qué duele:* no se puede leer ni tocar con precisión, y los logos sin nombre parecen errores.

**7. Los rótulos de los ejes se pierden.** *Dónde:* en la vista general, los nombres de cuadrante van en gris pequeño en las esquinas, fuera del área, y los extremos de los ejes en texto de 12 px. En el zoom del teléfono, "Herramientas digitales para vender" y "Gestión y finanzas" se juntan en una sola línea, y no queda claro qué es eje X y qué es eje Y. *Por qué duele:* los ejes son la tesis del trabajo y se ven como notas al pie.

**8. Falta contraste y jerarquía tipográfica en el texto de apoyo.** *Dónde:* en las bajadas, "Ejes del zoom", "Emociones: Tranquilidad 2…", "Toda su oferta" y "Lo que valora de los productos". Todo va en gris claro de 13 a 14 px. *Por qué duele:* el contenido analítico más valioso parece metadato y se lo salta el lector.

**9. Los hallazgos finales quedan diluidos.** *Dónde:* en "Lo que deja ver la matriz" (6 tarjetas) y "Lo que dejan ver los arquetipos" (5). Usan una grilla de 4 columnas con huérfanos en la segunda fila y párrafos grises sin una cifra que destaque. *Por qué duele:* las conclusiones están al final, con el mismo tratamiento que el método.

**10. La navegación del zoom no deja claro dónde está el lector.** *Dónde:* se entra al zoom por "zoom ↗" (subrayado de 11 px) o tocando una esquina, y aparece un botón negro "Volver" junto a los botones de vista. No hay una mini-matriz que marque en qué cuadrante se está, y la indicación "¿Solo, con qué apoyo? Abre «Lo logra solo»" es críptica. En teléfono la ficha queda debajo del mapa y hay que hacer mucho scroll para volver. *Por qué duele:* el lector se desorienta entre vistas y niveles.

## 2. Qué funciona y hay que conservar

- **La estructura de dos niveles**: ejes madre más zoom con ejes hijos propios para cada cuadrante. Es la idea más fuerte de la página.
- **Las frases de tesis** sobre el mapa, por ejemplo "El financiador tiene 8 marcas y solo 2 arquetipos lo eligen primero…". Son claras y opinan.
- **Los nombres de cuadrante** (El banco de la comunidad, La red de empresarios, El financiador, La escuela del emprendedor): memorables y con tono de marca.
- **La convención chip lleno = principal / chip punteado = secundario**, y el color por sector EMICRON, coherente en toda la página.
- **Las citas en primera persona** de la ficha de arquetipo ("Cobro por billetera porque me lo piden…").
- **"A nadie le hablan"**: el hallazgo más potente y accionable.
- **La ficha de marca** (en qué cree → cómo lo aterriza → lo que vive el cliente) y la evidencia con captura.
- **La transparencia del método** y de la fuente.

## 3. Principios de rediseño

1. **El mapa primero, a pantalla casi completa.** Que se vea en el primer pantallazo. Título corto, tesis en una línea, y controles compactos pegados al mapa.
2. **Explicar el cuadrante, no el arquetipo.** Cada cuadrante abre con su respuesta: por qué caen ahí (desde los ejes), qué peso EMICRON suma y cómo se reparte por sector. El detalle por arquetipo queda bajo demanda: al tocar o expandir, nunca como tabla abierta.
3. **Medir en millones de micronegocios, no en chips.** Que el tamaño y las barras salgan de EMICRON (sector × participación) para que el área visual equivalga al peso real. Es lo mismo que la cinta superior, pero bajada a cada cuadrante.
4. **Que la posición signifique algo.** Si un elemento está dentro del cuadrante, su ubicación debe responder a los ejes. Si eso no es posible en la vista general, los arquetipos deben agruparse en bloques proporcionales y no en listas de chips.
5. **Ritmo de lectura por capas, con una sola idea por pantalla:** cifra grande → frase → visual → detalle colapsable. Hay que alternar densidades y usar espacio en blanco intencional, no residual.
6. **Ficha contextual y acotada.** Que muestre siempre lo que hay en pantalla, con un alto máximo y scroll interno o un panel fijo. En teléfono, una hoja inferior (bottom sheet) en lugar de un bloque largo debajo del mapa.
7. **Que los ejes y la navegación se lean a la primera:** rótulos de eje legibles dentro del mapa, una mini-matriz que indique el nivel y el cuadrante actual, contraste AA en el texto de apoyo, y etiquetas que nunca se solapen en 390 px (líneas guía o colocación con detección de choques).
