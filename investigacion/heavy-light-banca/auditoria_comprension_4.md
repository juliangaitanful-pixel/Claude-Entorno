# Auditoría de comprensión, cuarta vuelta: chequeo de coherencia

**Quién la hace:** la misma diseñadora de producto que no sabe nada de datos, banca ni encuestas.
**Cómo la hice:** abrí la página como visitante en computador (1440 px) y en celular (390 px), recorrí las 4 pestañas y abrí los 11 grupos con todos sus detalles. Esta vez, además de leer, comparé **cada frase** del retrato, de «Para reconocerlo», del «Dato destacado» y de «En qué se destaca frente a los demás» con las cifras del detalle «Por temas» del mismo grupo.
**Fecha:** 16 de diciembre de 2026.

---

## Primero, una autocrítica

Las tres auditorías anteriores leyeron la página como texto corrido. No cruzaron cada rasgo destacado con su detalle. Por eso no vimos que «Vive en estrato 1» o «Bachillerato» aparecían como rasgo del grupo cuando el detalle decía lo contrario. Ese error ya está corregido: el nuevo bloque «En qué se destaca frente a los demás» **solo** muestra cosas en las que el grupo está por encima del promedio. En los 11 grupos revisé que ninguna fila de ese bloque contradice el detalle.

Lo que sí encontré, con el chequeo sistemático, es otro tipo de problemas. Van en la tabla.

---

## 1. Tabla de contradicciones y problemas de coherencia

**Tipos de problema:**
- **C** = contradicción con el detalle.
- **P** = se presenta como rasgo del grupo algo que está igual al promedio (o por debajo).
- **R** = el redondeo hace que las cifras no cuadren entre sí.
- **D** = la misma frase o el mismo dato se repite.
- **F** = formato o diseño.

### Personas con cuenta (Findex)

| Grupo | Texto exacto | Qué dice el detalle | Tipo |
|---|---|---|---|
| Light | Retrato: «**Suelen pasar de los 35 años**, haber estudiado hasta el bachillerato…» | Edad: 35 a 54 = 4 de cada 10 (prom. 4); 55 o más = 2 de cada 10 (prom. 2). Es **igual** al promedio. | P |
| Light | Retrato: «…**haber estudiado hasta el bachillerato**» | Secundaria: 7 de cada 10, prom. 7 de cada 10. Igual al promedio. (Es el mismo caso que encontró el usuario en Independientes.) | P |
| Light | Retrato: «cuando le falta, **le pide a la familia o a los amigos**» | En una emergencia, familia o amigos: 4 de cada 10, prom. 4 de cada 10. Pidió prestado a familia o amigos: 2 de cada 10, prom. 2. Igual al promedio. | P |
| Light | «En qué se destaca»: rural, emergencia, primaria, vejez | Ahora el bloque solo muestra lo que está *por encima*. Para el light se pierde justo lo que lo define: **tiene menos billetera** (4 vs. 6 de cada 10), **ahorra mucho menos** (1 vs. 4 en billetera; 1 vs. 3 en banco) y **casi nunca paga con el celular** (3 de cada 100 vs. 2 de cada 10). Eso solo queda en el retrato. | C (por omisión) |
| Intermedio 1 | «Para reconocerlo» n.º 3, «Dato destacado» y «En qué se destaca» n.º 3: «Trabaja o busca trabajo: **9 de cada 10**; … 8 de cada 10» | El mismo dato aparece **3 veces** en la misma pantalla, y la diferencia es de un punto en la escala de 10. | D |
| Intermedio 1 | Emergencia: «En una emergencia **acudiría a familia o amigos**, trabajaría más o usaría sus ahorros» | Familia o amigos: 3 de cada 10, **prom. 4** (menos que el promedio). Ahorros: 2, prom. 2. | P |
| Intermedio 2 | «Dato destacado»: «Busca trabajo por internet… 4 de cada 10, frente a 2 de cada 10» | Es el mismo dato que la última fila de «En qué se destaca» y que el resumen de «Cómo se conecta». Se repite 3 veces. | D |
| Heavy | «Dato destacado»: «A 5 de cada 10 les consignan plata cada semana; en el promedio, a 2 de cada 10» | Es la fila 5 de «En qué se destaca». Y las 3 líneas de «Para reconocerlo» son las filas 1 a 3 del mismo bloque. | D |
| Heavy | Resumen de Emergencia: «la sacarían **trabajando o de sus ahorros**» | Ahorros: 2 de cada 10, **prom. 2** (igual al promedio). Solo «Trabajando» está por encima (3 vs. 2). | P |
| Intermedio 2 y Heavy | Encabezado de cada grupo: «**2 de cada 10** de quienes tienen cuenta» (los dos) | Son 2,6 millones y 3,6 millones: la barra muestra tramos claramente distintos, pero la cifra es la misma. En el Comparativo dice «**2 de cada 10 son heavy**»; en versiones anteriores decía «casi 1 de cada 4». | R |
| Varios | «Recibió subsidio del gobierno: **1 de cada 10 | prom. 10 de cada 100**»; «Tarjeta de crédito: **10 de cada 100**»; «Un préstamo: 8 de cada 100 / prom. **10 de cada 100**»; encabezado de Intermedio 1: «**10 de cada 100** de quienes tienen cuenta» | Escribir «1 de cada 10» y «10 de cada 100» para la misma cifra hace que dos números iguales parezcan distintos. | F |

### Micronegocios (EMICRON)

| Grupo | Texto exacto | Qué dice el detalle | Tipo |
|---|---|---|---|
| Light | «En qué se destaca»: «**No se destaca en nada**: como reúne a la gran mayoría…, se parece al promedio.» | Correcto y honesto. ✔ | — |
| Light | Retrato: «**muchas veces sin local**: trabajan desde la casa, puerta a puerta o en un vehículo» | En la vivienda: 3 de cada 10 (prom. 3); vehículo: 2 (prom. 2); local: 2 (prom. 2). Solo «puerta a puerta» está por encima (3 vs. 2). El retrato presenta como rasgo algo que es lo normal de toda la pestaña. | P |
| Light | «Dato destacado»: «Muchos trabajan sin local: 3 de cada 10 venden puerta a puerta y **2 de cada 10 desde un vehículo**» | Vehículo: 2 de cada 10, **prom. 2**. Es el «dato destacado» de un grupo que, según la misma página, «no se destaca en nada». | P / C |
| Intermedio | «Para reconocerlo» (3 líneas) + «Dato destacado» («4 de cada 10 tienen redes sociales…») | Las 4 frases son las filas 1 a 4 de «En qué se destaca», casi palabra por palabra. | D |
| Intermedio | Retrato: «funcionan **en la casa o en un local**» | Vivienda: 3 de cada 10 (prom. 3); local: 3 (prom. 2). Lo de la casa es igual al promedio. | P (leve) |
| Heavy | «Para reconocerlo» (3 líneas) | Son las filas 1 a 3 de «En qué se destaca». | D |
| Heavy | Encabezado: «**4 de cada 100** de los que usan algún servicio digital» · Comparativo: «69.000 · **3 de cada 100**» | Son bases distintas (los que usan algo digital frente al total), pero las dos cifras aparecen sin decir sobre qué total se calculan. | R |

### Micronegocios: productos y uso digital (el cruce)

| Grupo | Texto exacto | Qué dice el detalle | Tipo |
|---|---|---|---|
| Light | Retrato: «casi siempre **una sola persona** que trabaja **en la calle, en un vehículo, puerta a puerta o desde la casa**» | Trabaja solo: 9 de cada 10, **prom. 9**. Vehículo 2 (prom. 2), puerta a puerta 2 (prom. 2), vivienda 3 (prom. 3). Solo «en la calle» está por encima (2 vs. 1). | P |
| Light | «Para reconocerlo» (3 líneas) | Son las filas 1 a 3 de «En qué se destaca». | D |
| Light | Detalle: «**Usa banca por internet: 6 de cada 10**», «Ahorró en banco: 4 de cada 100», «Pidió crédito a banco: 4 de cada 100» | El grupo se define porque «en la casa del dueño **ni cuenta de banco ni crédito**». A un lector le parece imposible usar banca por internet o pedir crédito sin cuenta de banco. Falta explicar que la casa (GEIH) y el negocio (EMICRON) se preguntan en encuestas distintas y en meses distintos. | C (aparente) |
| Intermedio 1 | Apodo: «**El que guarda su plata en la cuenta de ahorros**» | Ahorró en banco: 1 de cada 10, **prom. 1 de cada 10**. Ahorró en su casa: 6 de cada 100 (prom. 9). El apodo promete un hábito de ahorro que el detalle no muestra: tener cuenta en casa no es lo mismo que ahorrar en ella. | C |
| Intermedio 1 | Encabezado: «**2 de cada 10** de los que tienen algún producto» · Light: «**3 de cada 10**» · Intermedio 2: «**3 de cada 10**» | Son 539.000, 578.000 y 591.000: casi iguales. El redondeo exagera la diferencia entre Intermedio 1 y los demás. | R |
| Intermedio 2 | «Dato destacado»: «Es el grupo que más se parece al promedio» + «En qué se destaca»: «No se destaca en nada» | Lo mismo dicho dos veces. El «dato destacado» queda sin dato. | D |
| Intermedio 2 | Retrato: «trabaja **desde la casa, puerta a puerta o en un vehículo**» | Las tres cosas son iguales al promedio. Aquí el retrato sí avisa «Casi no se diferencia del conjunto», así que es aceptable, pero sigue sonando a rasgo propio. | P (leve) |
| Heavy | «Para reconocerlo» n.º 3 («Está en Bogotá: 5 de cada 10») + «Dato destacado» («5 de cada 10 están en Bogotá») + «En qué se destaca» n.º 3 | **Bogotá aparece 3 veces**, una debajo de otra. | D |
| Heavy | «En qué se destaca»: «**mucho más** dueños que pagan salud o pensión» | La fila dice «3 de cada 10 — en toda la pestaña, 2 de cada 10». «Mucho más» con 3 contra 2 no se sostiene a la vista (en la versión anterior se decía «el doble»: 1 de cada 3 vs. 1 de cada 6). | R |
| Heavy | «En qué se destaca»: «**más aplicaciones**» — «7 de cada 10 — 6 de cada 10» | Es una diferencia mínima, presentada como rasgo. | P (leve) |
| Heavy | Apodo: «El formal y **conectado**» | Redes sociales: 3 de cada 10 (prom. 2); página web: 5 de cada 100. «Conectado» es más fuerte que lo que muestran las cifras (sí usa más computador: 4 vs. 2). | P (leve) |
| Arriba de la pestaña | «La prueba»: Light 7 de cada 100 · Int. 1 2 de cada 10 · Int. 2 2 de cada 10 · Heavy 3 de cada 10, y justo debajo, en la caja azul: «Tener 3 o más usos digitales: 7 de cada 100 en el light frente a 3 de cada 10 en el heavy…; entre los dos grupos del medio no hay diferencia» | El mismo dato, dos veces seguidas. | D |

### Comparativo

| Bloque | Texto exacto | Qué dice el resto de la página | Tipo |
|---|---|---|---|
| Barra del cruce | Etiquetas: «Light user 578.000 · **2 de cada 10**», «Intermedio 1 · 2 de cada 10», «Intermedio 2 · 2 de cada 10», «Heavy user · 2 de cada 10». Texto de abajo: «el light… es **3 de cada 10**… y el heavy, **2 de cada 10**» | En el mismo bloque, la etiqueta dice 2 y el texto dice 3 para el light. Uno se calcula sobre el total y el otro sobre los que tienen algo, pero no se dice. | C |
| Barra Findex | «Entre quienes tienen cuenta, 5 de cada 10 son light… y **2 de cada 10 son heavy**» | En la pestaña, Intermedio 2 también es «2 de cada 10». Además, el heavy es casi 1 de cada 4. | R |
| Barra del cruce | «Quedan por fuera 241.000 · **10 de cada 100**» | Debería decir «1 de cada 10». | F |

### Problemas de diseño encontrados en el celular (390 px)

| Dónde | Qué pasa |
|---|---|
| Personas con cuenta, Micronegocios y el cruce, con «Abrir todos los detalles» | **La página se desborda hacia los lados**: mide entre 419 y 497 px en una pantalla de 390. Se cortan los textos de resumen (por ejemplo: «Tiene en promedio 1,3 de los 6 usos digitales, lo má…»), el título «Ciudad» y la leyenda de la barra apilada «Usos financieros digitales del negocio (de 6)» («prom. 2 de ca…»). Obliga a deslizar de lado y se pierde texto. |
| Barra de pestañas | Sigue sin señal clara de que se puede deslizar hacia los lados. |

---

## 2. Notas y qué falta para 5

| Pestaña | Nota 3.ª vuelta | Nota ahora |
|---|---|---|
| Personas con cuenta | 4,5 | **4** |
| Micronegocios | 4,5 | **4,5** |
| Micronegocios: productos y uso digital | 3,5 | **3,5** |
| Comparativo | 4,5 | **4** |

La comprensión general mejoró: ya no hay rasgos falsos en «En qué se destaca», el cruce explica por qué el orden se cumple solo en las puntas, y el Comparativo tiene la guía por pregunta. Aun así, bajo dos notas porque el chequeo fino encontró frases del retrato que no cuadran con el detalle y cifras que, por el redondeo, chocan dentro de un mismo bloque. Son justo el tipo de cosas que el usuario encontró y que hacen dudar de todo.

### Personas con cuenta → 5
1. **Cambiar en el retrato del light** «Suelen pasar de los 35 años, haber estudiado hasta el bachillerato… cuando le falta, le pide a la familia» por lo que sí lo distingue: **«Vive más en el campo que el resto, a más personas les costaría conseguir plata en una emergencia y casi no ahorra: ni en el banco ni en Nequi.»**
2. **Para los grupos light, añadir debajo de «En qué se destaca» un segundo bloque, «Lo que le falta frente a los demás»**, con las 2 o 3 filas donde está muy por debajo. Ejemplos: «Ahorró en billetera: 1 de cada 10 — en toda la pestaña, 4 de cada 10»; «Paga cada semana en la tienda con el celular: casi nadie — en toda la pestaña, 2 de cada 10». Sin eso, el light se describe por el campo y la vejez, y no por su relación con la plata.
3. **Quitar las repeticiones**: «Para reconocerlo» no debe repetir las filas de «En qué se destaca», y el «Dato destacado» debe ser un dato que no esté en ninguna de las dos listas. Lo más simple es eliminar «Para reconocerlo» en todos los grupos, porque «En qué se destaca» ya cumple esa función.
4. **Revisar los resúmenes de Emergencia** (Intermedio 1 y Heavy) para que solo mencionen lo que está por encima del promedio, por ejemplo: «En una emergencia, más que el resto, trabajaría para conseguir la plata».
5. **Una sola escala de cifras**: nunca «10 de cada 100» (es «1 de cada 10»), y desempatar los encabezados: Intermedio 2 «**casi 2 de cada 10**» y Heavy «**más de 2 de cada 10 (casi 1 de cada 4)**».

### Micronegocios → 5
1. **Quitar el «Dato destacado» del light** («…y 2 de cada 10 desde un vehículo»), porque contradice «No se destaca en nada». Dejar solo: «Lo único algo más común que en el resto: vender puerta a puerta (3 de cada 10, frente a 2)».
2. **En el retrato del light**, cambiar «muchas veces sin local: trabajan desde la casa, puerta a puerta o en un vehículo» por **«como la mayoría de micronegocios, muchas veces trabaja sin local»**, para que no parezca un rasgo propio.
3. **Eliminar «Para reconocerlo»** en Intermedio y Heavy (repite la lista de abajo).
4. Decir sobre qué total es cada cifra en el encabezado del grupo: «4 de cada 100 **de los negocios que usan algo digital**».

### Micronegocios: productos y uso digital → 5
1. **Cambiar el apodo de Intermedio 1**, que promete un ahorro que no se ve: **«El que tiene cuenta de ahorros (sobre todo en Medellín)»**.
2. **Explicar la contradicción aparente** en el detalle de los grupos sin cuenta de banco. Debajo de «Cómo ahorra y se endeuda» y «Cómo se conecta»: **«Ojo: lo de la casa viene de la GEIH y lo del negocio de la EMICRON, preguntados en meses distintos. Por eso algunos negocios usan banca por internet aunque en la casa no se haya reportado cuenta de banco.»**
3. **Corregir el retrato del light**: quitar «casi siempre una sola persona», «en un vehículo, puerta a puerta o desde la casa» (todo igual al promedio) y dejar **«más que el resto, trabaja en la calle y está fuera de las cinco ciudades grandes o en Barranquilla»**.
4. **Heavy**: Bogotá debe aparecer una sola vez. Cambiar «mucho más dueños que pagan salud o pensión» por **«el doble de dueños que pagan salud o pensión (1 de cada 3, frente a 1 de cada 6)»**. Quitar «más aplicaciones» (7 vs. 6).
5. **Intermedio 2**: reemplazar el «Dato destacado» vacío por un dato real o eliminar el recuadro. Hoy repite «No se destaca en nada».
6. **Arriba de la pestaña**: borrar la caja azul que repite «La prueba».
7. **Celular**: arreglar el desborde lateral del detalle (resúmenes y barras apiladas).

### Comparativo → 5
1. **Corregir la barra del cruce**: las etiquetas y el texto deben usar la misma base. Por ejemplo, en las etiquetas: «578.000 · 2 de cada 10 **del total**» y en el texto: «el light es **casi 1 de cada 4 del total** (3 de cada 10 de los que tienen algún producto)». Mejor aún: en todo el Comparativo, hablar solo **sobre el total** de la barra.
2. **Findex**: «2 de cada 10 son heavy» → **«casi 1 de cada 4 es heavy»**, para que no se confunda con Intermedio 2.
3. «10 de cada 100» → **«1 de cada 10»**.
4. La guía «Según lo que quiera saber, ¿qué pestaña mirar?» y la tabla con «De cuándo y dónde» y «Confianza en los extremos» **sí dejan claro en qué fuente apoyarse para cada decisión**. Eso ya está en nivel 5.

---

## 3. Una regla para que esto no vuelva a pasar

Antes de publicar, revisar cada grupo con esta lista corta:

1. Cada rasgo nombrado en el retrato, el apodo o el dato destacado tiene que estar **por encima (o claramente por debajo) del promedio** en el detalle. Si es igual al promedio, se dice «como la mayoría» o se quita.
2. Ningún dato aparece más de una vez entre retrato, «Para reconocerlo», dato destacado y «En qué se destaca».
3. Si dos cifras redondeadas quedan iguales, no se usa «más», «menos» ni «mucho». Si dos grupos de tamaño distinto quedan con la misma cifra, se desempata con «casi» o «más de».
4. Una sola forma de escribir cada cifra: «1 de cada 10», nunca «10 de cada 100».
5. Cada cifra de un encabezado dice sobre qué total está calculada.
