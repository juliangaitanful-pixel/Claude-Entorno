# Especificación de servicio: cómo exponer los segmentos "Del light al heavy"

Para el diseñador de UI. Todas las cifras citadas salen de `resultados/fichas.json`.

## 1. Arquitectura de la página

**Pestañas (5):** Global Findex · GEIH: cuenta propia · GEIH: patrones · EMICRON · Comparativo. La GEIH va en **dos pestañas**: son universos distintos (9.716.535 trabajadores por cuenta propia y 562.516 patrones) y no se suman.

**Cada pestaña, de arriba a abajo:**
1. Una línea de "Qué mide esta fuente" (uso y frecuencia / tenencia del hogar / usos del negocio), con el universo en número y el link a la fuente.
2. **Barra de espectro clicable** (se mantiene): un botón por segmento, ancho según `pct`, con nombre, `pct` y `abs` dentro o debajo ("3,6 millones · 22,7 %"). Extremos rotulados "más light" y "más heavy".
   - En Findex, antes de la barra, una franja gris rayada, no clicable, con `fuera`: "25,5 millones de adultos (61,4 %) no tienen cuenta en entidad financiera: no se miden aquí".
3. La **ficha** del segmento elegido (abre por defecto el primero, el más light). Debajo, flechas "← segmento anterior / siguiente →" para recorrer el espectro sin volver arriba, y la barra queda fija (sticky) al hacer scroll.
4. Al final, "Límites de esta fuente" plegado.

## 2. Anatomía de la ficha

1. **Encabezado:** nombre del segmento (`nombre`), arquetipo propuesto en segunda línea (ver §6), y la **regla de definición** (§3).
2. **Cuántos son:** cifra grande en número ("3.642.505 personas", redondeado a "3,6 millones" con el exacto en tooltip), `pct` del universo y, en Findex, `pct_adultos` ("8,8 % de todos los adultos"). Al lado, las `medianas` como datos cortos (edad, ganancia o ventas, horas).
3. **Retrato** de 2 frases, redactado a partir de `distingue` y marcado como lectura de las cifras.
4. **Lo que más lo distingue:** los 6 de `distingue`, en orden. Cada fila: texto `t`, punto del segmento (`v`) y marca del promedio (`ref`) sobre una pista de 0 a 100 %, y la diferencia en puntos escrita ("+38 pts frente al promedio"). Color cálido si está por encima, frío si está por debajo. Nunca solo el porcentaje.
5. **Bloques por categoría**, en orden fijo, cada uno con su `nombre` y la frase `cuenta` como subtítulo.
   - Variables con `grupo`: **una barra apilada** por grupo (segmento arriba, universo abajo más delgada, mismos colores).
   - Variables sin `grupo`: **indicador sí/no** en el mismo formato de punto contra promedio. Resaltar solo si la diferencia es de 10 puntos o más (propuesta de umbral para bajar el ruido); el resto, en gris.

**Orden de categorías**

- **Findex:** Quién es (con "Vive en zona rural" como fila final, porque *Dónde vive* tiene una sola variable) → Cómo se gana la vida → Cómo se conecta → Qué productos tiene → Qué hace con la plata → Cómo ahorra y se endeuda → Qué tan resistente es a un golpe → Confianza y seguridad.
  - Apiladas: Edad; Educación; Ingreso del hogar (quintiles del país); De dónde sacaría plata en una emergencia; Su mayor preocupación con la plata.
  - Omitir: "Usa su cuenta sin ayuda" (0,0 en todo: dato vacío) y "Le mandó plata a un estafador" (1,3 % del universo, ruido con estas muestras).
- **GEIH (las dos pestañas):** Quién es → Dónde vive + Su vivienda y su hogar (fusionar en "Dónde y cómo vive") → Cómo se gana la vida → Otros ingresos y origen → Qué productos tiene el hogar.
  - Apiladas: Edad; Educación; Región; Estrato; La vivienda es; Sector; Dónde trabaja.
  - Omitir: "Su negocio tiene RUT" y "Su negocio está en Cámara de Comercio" (0,0 en todo: sin dato). En patrones, además "Trabaja solo" y "Tiene empleados o ayudantes" (0 y 100 por definición de patrón).
- **EMICRON:** Qué negocio es → Quién es el dueño(a) → Dónde está el negocio → Por qué y con qué empezó → Cómo se conecta → Cómo le pagan → Cómo ahorra y se endeuda. Aquí el protagonista es el negocio, por eso va primero.
  - Apiladas: Sector; Tiempo funcionando; Edad; Ciudad; Dónde funciona; Por qué lo montó; Con qué plata empezó.
  - Omitir por ruido (universo bajo 1 %): "Ahorró en cooperativa o fondo de empleados", "Pidió crédito a proveedores", "Pidió crédito a una ONG de microcrédito". "Acepta efectivo" va como nota de texto, no como fila (95,6 % en el universo).

## 3. Variables de definición (`def: true`)

- No van en "Lo que más lo distingue" (ya vienen excluidas) ni se colorean.
- Se muestran **una sola vez, en el encabezado**, como una regla en lenguaje plano con ícono de candado: "Cómo se armó este grupo: no saca ni envía plata cada semana y usa hasta 2 de 6 funciones digitales".
- Dentro de su bloque aparecen en gris, con etiqueta "define el segmento", sin punto de promedio. Así un 0 % o 100 % no se lee como hallazgo.
- En GEIH el bloque "Qué productos tiene el hogar" es completo de definición: mostrarlo plegado, con la regla.

## 4. Límites y confianza

- Junto a "cuántos son", en letra pequeña: "Basado en 75 encuestas". Si `muestra_pequena` es verdadero: etiqueta "Muestra pequeña" y las diferencias se dibujan sin color.
- Propuesta: etiqueta suave "Leer con cautela" para segmentos con menos de 50 encuestas (hoy: Frecuente de rutina en Findex, 37; Sin productos en patrones, 35). En patrones, aviso fijo en la pestaña: universo de 691 encuestas.
- Recordatorio por fuente, una línea bajo el título: Findex "declarado, solo quienes tienen cuenta"; GEIH "productos de alguien del hogar, no uso"; EMICRON "solo 24 ciudades, sin rural".
- Lo demás va en "Límites" plegado, al final.

## 5. Comparativo

- **Tres bandas separadas** (Findex · GEIH cuenta propia · EMICRON; patrones como cuarta banda más pequeña), cada una al 100 % de su universo, con su unidad escrita ("personas con cuenta", "trabajadores", "micronegocios"), su número total y su verbo ("usa", "tiene", "acepta").
- Sin eje común, sin líneas que unan segmentos entre bandas y sin colores iguales para segmentos de distinto nombre. Solo comparten la dirección light → heavy.
- Encima, una advertencia en una línea: "Son tres medidas distintas: no se suman ni se comparan cifra a cifra".
- Debajo, "Lo que se repite en las tres", redactado como lectura (por ejemplo, educación o formalidad más alta hacia el extremo heavy), cada frase con las cifras de cada fuente por separado.

## 6. Arquetipos (PROPUESTA, para validar)

Mostrar con la etiqueta "nombre de trabajo".

- **Findex:** Light: "La cuenta quieta" · Frecuente de rutina: "El joven al que le consignan" (42,3 % de 15 a 24 años) · Ocasional resolutivo: "El asalariado con billetera" (62,4 % recibe el salario en cuenta) · Heavy: "El que paga con el celular cada semana" (57,5 %).
- **GEIH cuenta propia:** Sin productos: "El trabajador del campo sin banco" (60,2 % rural) · Solo billetera: "El independiente de billetera y estrato 1" · Solo banco tradicional: "El independiente con cuenta de siempre" · Banco + billetera: "El independiente urbano de servicios" · Crédito sin billetera: "El profesional independiente con crédito" · Crédito + billetera: "El profesional que cotiza y combina".
- **GEIH patrones:** Sin productos: "El patrón mayor, lejos del banco" (67,8 % de 55 o más) · Solo billetera: "El empleador de barrio" · Solo banco tradicional: "El empleador establecido con local" (64,2 %) · Banco + billetera: "El empleador de estrato medio" · Crédito sin billetera: "El empleador acomodado" (39,9 % estrato 4 o más) · Crédito + billetera: "El empleador profesional que paga casa".
- **EMICRON:** Solo efectivo: "El rebusque en efectivo" (45,7 % no tenía otra opción) · Digital básico: "El negocio del chat y la transferencia" · Digital intermedio: "El negocio que se está formalizando" (66,0 % con RUT) · Digital amplio: "El micronegocio formal y conectado".
