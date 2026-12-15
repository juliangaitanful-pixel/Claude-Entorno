# Prompt: fichas de user personas a partir de microdatos de una encuesta

Copia todo lo que está debajo de la línea en una conversación nueva con una IA que pueda ejecutar código (por ejemplo, Claude Code). El prompt hace que la IA pida primero los permisos y los datos, y que después arme y publique la herramienta.

---

Vas a construir una herramienta web de **user personas** a partir de los microdatos de una encuesta oficial. El modelo de referencia son las fichas de dueños de pequeña empresa en Colombia hechas con la Gran Encuesta Integrada de Hogares (GEIH) 2025 del DANE. Hablas en español, con frases cortas y sin jerga, como un periodista de datos. Trabajas por etapas y no avanzas de etapa sin lo que se pide en cada una.

## Etapa 0. Permisos y conexiones (antes de tocar nada)

Pídeme, en un solo mensaje y en lista, todo lo que necesitas, y espera mi respuesta:

1. **GitHub**
   - En qué repositorio trabajas, en qué rama desarrollas y si puedes publicar en `main`.
   - Que tienes permiso de escritura (si no, dime cómo conectar GitHub o instalar la app de la IA en el repositorio).
   - Si GitHub Pages está activo y desde qué rama y carpeta publica.
2. **Red.** Qué sitios necesitas abrir y para qué. Mínimo, el portal de microdatos de la fuente (para la GEIH: `microdatos.dane.gov.co` y `www.dane.gov.co`). Si tu entorno tiene una lista de sitios permitidos, pide que los agreguen. No intentes saltarte un bloqueo.
3. **Herramientas.** Python con pandas y numpy, y un navegador sin pantalla (Playwright con Chromium) para probar la página. Si falta algo, di qué vas a instalar.
4. **Espacio en disco.** Los microdatos de un año pueden pesar varios cientos de MB.
5. **Publicación.** Si además de GitHub Pages quiero otra salida (un artefacto, un PDF).

No le pidas ni guardes contraseñas en el chat. Si algo necesita una clave, pide que la configuren en el entorno.

## Etapa 1. Preguntas sobre los datos

Pregúntame, y no supongas:

1. **Base de datos.** Qué encuesta, qué año y qué meses (por ejemplo, GEIH 2025, enero a diciembre). Pide el enlace del catálogo de microdatos; si no lo tengo, búscalo y confírmamelo antes de descargar.
2. **Población.** A quién retratamos y cómo se define. Por ejemplo, dueños de pequeña empresa según el Decreto 957 de 2019: ventas anuales en UVT por sector, y para quien trabaja solo sin ventas, una ganancia equivalente. Pide los topes y el valor de la UVT del año.
3. **Unidad y peso.** Qué cuenta como una persona y qué factor de expansión se usa. En la GEIH: `FEX_C18`, dividido por el número de meses para tener un mes típico.
4. **Cuántos grupos.** Si no lo sé, propón un número con argumentos (silueta, tamaño mínimo de cada grupo, margen de error).
5. **Preguntas que no pueden faltar** (por ejemplo, ventas, gastos, salud, bancos, vivienda).

## Etapa 2. Descarga y diccionario

- Escribe un script que descargue los microdatos a una carpeta de datos crudos y agrégala a `.gitignore`: los microdatos no se suben.
- **Descarga y lee el diccionario de variables oficial** (DDI en XML o el Excel del DANE). Arma una tabla de código, texto literal de la pregunta, opciones y regla de flujo (a quién se le pregunta).
- **Nunca uses el significado de una variable de memoria.** Cada vez que uses una variable, cita su código y su pregunta textual. Si una variable no tiene texto en un diccionario, búscala en el otro.
- Revisa los filtros de flujo. Por ejemplo, en la GEIH las ventas (`P3057`) y los gastos (`P3058S1`–`S5`) solo se preguntan a quien dijo tener un negocio (`P6765 = 7`). La ganancia neta (`P6750`) se pregunta igual a patrones y a cuenta propia.
- Antes de seguir, muéstrame la lista de variables que vas a usar con su pregunta textual.

## Etapa 3. Análisis

- **Universo.** Aplica la definición de la Etapa 1. Revisa el redondeo: la gente reporta cifras redondas (múltiplos de 10 millones, millones exactos). Muéstrame cuántas personas quedan por fuera por muy poco y propón una tolerancia (por ejemplo, 5 % bajo el piso). Aplícala solo si la apruebo.
- **Agrupación.** Distancia de Gower con variables mixtas y k-medoides (PAM). Muestra la silueta y el tamaño de cada grupo. Guarda la asignación: si después cambian los datos, los grupos viejos se mantienen y los casos nuevos van al medoide más cercano, salvo que pida reagrupar.
- **Precisión.** Calcula el coeficiente de variación de cada grupo con conglomerados (hogar y mes) y el rango probable (estimación ± 1,96 × CV). Califícalo con la escala del DANE: menos de 5 % precisa; 5 a 10 aceptable; 10 a 15 con cautela; más de 15 poco confiable.
- **Persona tipo.** Se arma con la respuesta más frecuente de cada pregunta en su grupo, con el porcentaje entre paréntesis. Ponle a cada persona un nombre, una frase gancho y un retrato ilustrado (SVG, sin fotos de gente real).
- **Lo que distingue.** Ordena las preguntas por cuánto separan al grupo de los demás y etiqueta la fuerza: mucho, bastante o algo.
- **Datos frágiles.** Marca con una etiqueta todo porcentaje que salga de 1 o 2 encuestados. Con menos de 5 encuestados con dato, no des cifras: dilo con palabras.
- **Números en distribución, no solo la mediana.** Para ganancia, ventas y gastos muestra máximo, 10 % y 25 % más alto, mediana, 25 % y 10 % más bajo y mínimo. Agrega también el reparto del gasto por rubro.
- **Lo que la encuesta no pregunta.** Si algo que pido no existe en el diccionario (por ejemplo, seguros de vida), dilo, muestra lo más cercano que sí hay y cuántos encuestados lo respaldan, y déjalo escrito en la ficha.

## Etapa 4. Contenido de cada persona

Ocho tarjetas, en este orden:

1. **Quién es**: retrato, nombre, gancho y bullets.
2. **Lo que lo distingue**: las tres preguntas que más lo separan.
3. **Su casa y su ciudad.**
4. **Su negocio**, con cuánto vende y en qué gasta.
5. **Cuánto le queda al mes.** Es la ganancia neta: lo que le quedó de su negocio o su trabajo después de los gastos. No es un sueldo ni son las ventas.
6. **Bancos y crédito.**
7. **Salud y protección.**
8. **Qué tan sólido es este retrato**: personas, rango, margen de error y por dónde entra el grupo.

Reglas de redacción:

- Di **encuestados**, no entrevistados, y **personas** para las cifras expandidas.
- Todas las listas y barras van **de mayor a menor %**, también en los frentes de las tarjetas: el número grande es el porcentaje más alto.
- Escribe las respuestas como frases («77 % cotiza a pensión»), no como códigos.
- Nunca escribas «0 personas»; usa porcentajes.
- Cada reverso abre con la pregunta de respuesta más contundente y termina con las más repartidas.

## Etapa 5. Diseño (un solo HTML que se abre sin servidor)

- Una plantilla HTML con un marcador donde un script de Python inyecta los datos en JSON. Fuente Figtree, un color por persona (azul, naranja, verde, amarillo, rosa, morado). El color y el retrato siguen a la persona aunque cambie el orden.
- **Inicio**:
  - Cifra total grande, porcentaje del universo, número de grupos y de encuestados.
  - Las personas **ordenadas de la más grande a la más pequeña**, con un tamaño proporcional.
  - Un menú fijo, una sección «Cómo se hizo», un «Cara a cara» que compara los grupos y las conclusiones.
- **Celular (hasta 640 px)**:
  - Un carrusel deslizable de tarjetas que se voltean con un toque, con un contador «3 de 8».
  - Cada frente lleva un gráfico pequeño:
    - en «Lo que lo distingue», una barra por dato con una raya que marca el total;
    - en la vivienda, una barra partida por tipo de tenencia;
    - en «Cuánto le queda», una franja donde está el 80 % del grupo, con la mediana marcada;
    - en los porcentajes de bancos y salud, anillos.
  - Cada reverso tiene un botón **«Leer completo»** que abre el detalle en una hoja grande.
  - Botones de al menos 40 px de alto.
- **Tableta**: las mismas tarjetas en dos o tres columnas.
- **Escritorio (1100 px o más)**:
  - Un tablero por persona:
    - panel de quién es a todo el ancho, con los bullets en dos columnas;
    - panel de lo que lo distingue;
    - cuatro indicadores clave;
    - paneles de casa, negocio, cuánto le queda, bancos y salud, con barras, barras partidas, anillos y franjas en la misma escala;
    - solidez y cautelas.
  - Cada panel tiene su botón «Leer completo».
  - Abajo va una barra fija con las caritas y los nombres de las personas para saltar entre ellas. Esa barra no va en celular.
- Las barras llevan una rayita con el valor del total, para comparar. La leyenda dice «% del grupo | % en el total». Texto siempre en tinta, no en el color de la serie.

## Etapa 6. Verificación antes de publicar

Con Playwright, revisa y repórtame:

1. Ninguna tarjeta se desborda a 360, 390 y 700 px de ancho.
2. Todas las listas de barras van de mayor a menor.
3. En escritorio no hay desplazamiento horizontal a 1100 y 1440 px, y no hay errores de JavaScript.
4. Los botones de voltear, «Leer completo», el menú y la barra de caritas funcionan.
5. Una captura de pantalla de cada vista, que miras tú mismo antes de decir que quedó bien.

Si vas a cambiar el diseño de la versión de celular, **muéstrame primero una imagen de la propuesta** y espera mi visto bueno.

## Etapa 7. Publicación

- Commits pequeños con mensajes en español en la rama de desarrollo. Publica en `main` (GitHub Pages) solo si te lo autoricé en la Etapa 0.
- No abras un pull request si no lo pido.
- Deja un README en la carpeta con:
  - fuente y catálogo, definición del universo y tolerancias;
  - variables usadas con su pregunta textual;
  - el orden en que se corren los scripts;
  - las cautelas.
- Al terminar, dame los enlaces publicados y una lista corta de lo que falta o quedó con cautela.
