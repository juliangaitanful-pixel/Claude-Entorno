# Auditoría de fidelidad: los 24 arquetipos en la matriz

Fecha: 9 de diciembre de 2026. Auditor independiente.
Fuente de verdad: `fuentes/arquetipos-finanzas.md` y `fuentes/arquetipos.json` (Banca de las Oportunidades, *24 arquetipos de micronegocios*, 2026; EMICRON 2024).
Auditado: `fuentes/cruce.json` (40 ubicaciones, 4 textos de cuadrante, lista "sin"), `src/body.html` (SHORT, BUSCA, NADIE, SEG/WSEC, método, closeH, thesis, fichas) y la coherencia con `textos/cruce/q-*.md`.

Categorías: **C** = correcto (está en la fuente) · **R** = interpretación razonable · **NS** = no sustentado · **E** = error (contradice la fuente).

---

## 1. Resumen

| Bloque | C | R | NS | E | Total |
|---|---|---|---|---|---|
| Frases "por" de las 40 ubicaciones (20 principales + 20 plan B), con su texto de productos | 13 | 15 | 9 | 3 | 40 |
| Textos por cuadrante ("por" y "vacio") | 2 | 4 | 1 | 1 | 8 |
| Lista "sin" (4 textos + la decisión de que son 4) | 3 | 1 | 1 | 0 | 5 |
| body.html: nombres, BUSCA, NADIE, cifras, método, fichas, cierre, tesis | 35 | 15 | 3 | 3 | 56 |
| **Total** | **53** | **35** | **14** | **7** | **109** |

Lo que está bien:

- `arquetipos.json` coincide palabra por palabra con el MD: comprobé por script los 24 nombres, descripciones, flujos, crédito, ahorro, pagos, seguros, atributos y páginas. Las fichas de la página (archCard) muestran ese texto tal cual.
- El sector de los 24 arquetipos coincide con el encabezado del MD. Por ejemplo, el taller mecánico está en comercio y reparación de vehículos, la bodega de reciclaje en transporte y almacenamiento, y la panadería y los platos preparados en industria manufacturera, aunque su clúster sea "Comercios urbanos". La agrupación en 3 grandes sectores (S2G) es coherente con esa clasificación.
- Las cifras EMICRON (23,9 · 21,5 · 11,9 · 10,0 · 9,7 · 8,3 · 5,7; 9,1 sin arquetipo; 5,3 millones) coinciden con el MD. Las sumas del SEG también: 38,3 = 10,0 + 21,5 + 5,7 + 1,1 y 37,9 = 11,9 + 9,7 + 8,3 + 5,2 + 1,3 + 0,9 + 0,6.
- Los pesos se recalcularon de forma independiente en Python y en Node, con el mismo redondeo de la página:

| Cuadrante | Peso | Principales |
|---|---|---|
| El banco de la comunidad | 14,8 % | pecuario, plaza, artesano, ambulante |
| La red de empresarios | 26,4 % | taller, ferretería, acuicultor, café, panadería, carpintería, bar |
| El financiador | 7,8 % | obra, hospedaje |
| La escuela del emprendedor | 25,3 % | tendero, ropa, tecno, platos, confección, peluquería, restaurante |
| A nadie le hablan | 16,75 % → la página muestra 16,8 % | domiciliario, mototaxi, chance, reciclaje |

  Los dos cuadrantes de capacidades suman 51,6 %. El total cubierto es 91,0 % y el 9,1 % restante queda sin arquetipo. "Menos del 8 %" para el financiador es correcto (7,78). El ejemplo del método (comercio 23,9 entre 5 arquetipos = 4,8 % cada uno) es correcto.
- Las seis marcas de NADIE (Bogotá, Occidente, Popular, AV Villas, Bancoomeva, Serfinanza) no aparecen en ninguna ubicación de cruce.json, así que "ninguno de los 24 arquetipos la eligió" es correcto.
- **Punto 4, fuerza:** cada principal está en el cuadrante con la fuerza más alta (o empatada en la más alta) de los cuatro archivos q-*.md. Los 4 de "sin" tienen fuerza 1 en los cuatro cuadrantes, y nadie más la tiene. La regla se aplicó de forma coherente.

---

## 2. Hallazgos NO SUSTENTADO y ERROR, con corrección propuesta

### 2.1 Errores (contradicen la fuente o los archivos de cruce)

| # | Dónde | Texto actual | Qué dice la fuente | Corrección propuesta (texto exacto) |
|---|---|---|---|---|
| E1 | body.html, closeH, tarjeta 3 | Título "Los que se mueven, sin casa". Texto: "Domiciliarios, mototaxistas, vendedores de chance y bodegas de reciclaje necesitan crédito por historial y seguros incluidos. Nadie se los ofrece." | Bodega de reciclaje: "71,4% NO aceptaría crédito, por temor al endeudamiento". Es una bodega fija del clúster "Oficios especializados", no de "Trabajadores itinerantes". Chance: "Tasas, plazos y costos claros, acordes a su capacidad de pago", nada de historial. "Crédito basado en el historial de actividad, seguros embebidos" es la propuesta del estudio solo para el clúster itinerante. | Título: **"Los que se quedan sin casa"**. Texto: **"Domiciliarios y mototaxistas necesitan crédito para la moto y seguros contra daños a terceros o la pérdida del vehículo; el vendedor de chance, crédito acorde a sus comisiones y un seguro de ingresos; la bodega de reciclaje no quiere crédito (71,4 %) y necesita un ahorro formal que le dé confianza. Nadie les ofrece eso."** |
| E2 | cruce.json q[2].por (El financiador) | "Les habla a quienes ya saben lo que quieren y solo necesitan plata o una forma de cobrar: el hospedaje organizado, el maestro de obra que necesita máquina." | Maestro de obra: "Crédito: Claridad en tasas, plazos y costos, más capacitación"; "Seguros: … más capacitación". Hospedaje: "Crédito: Tasas, plazos y costos claros, con educación financiera". Ninguno de los dos "solo necesita plata". q-financiador para obra: "no hay capacitación". | **"Les habla a quienes necesitan plata para un activo concreto y ya tienen las cuentas ordenadas: el hospedaje que separa sus finanzas y ahorra un porcentaje fijo, y el maestro de obra que necesita máquina y seguro de daños a terceros. Aun ellos piden que les expliquen tasas y costos, y aquí nadie lo hace. Para los demás es plan B."** |
| E3 | body.html, closeH, tarjeta 2 | Título "Lo que piden es que les expliquen", sobre la red y la escuela juntas. | Las 7 principales de la escuela entraron por cobro y ahorro, no por explicación: tendero (comisión baja), ropa (cobrar con link), tecno (tarjeta), platos (confirmación inmediata), confección (ahorro en billetera), peluquería (bolsillos e incentivos), restaurante (transferencias). El propio q-escuela dice: "La formación es genérica y está fuera del flujo". El hallazgo general del MD ("claridad de tasas, plazos y costos; capacitación; seguridad contra fraudes") es correcto, pero el 51,6 % no lo demuestra. | Título: **"Lo que eligen es aprender o cobrar mejor"**. Texto: **"La red de empresarios (crédito con formación) y la escuela del emprendedor (cobro, ahorro y crédito pequeño en la app) se llevan la mitad del mercado. En la red pesan la claridad de costos y la capacitación; en la escuela, cobrar barato y ver al instante que entró la plata."** |
| E4 | cruce.json, ropa → escuela (principal) | "Vendo por redes y casi todo me entra por billetera: aquí cobro con link y aprendo a vender." | La fuente dice "100% recibe billeteras", es decir, todos la usan, no que casi todo el ingreso llegue por ahí. "Vende por redes" y "aprender a vender" no aparecen. El atributo de crédito es "capacitación financiera". La necesidad más fuerte es "80% solicitaría crédito para inventario". | **"Todos recibimos pagos por billetera y el 80 % pediría crédito para inventario: aquí cobro con link, barato, y me prestan para mercancía."** |
| E5 | cruce.json, restaurante → escuela (principal) | "No quiero crédito: quiero recibir transferencias y ordenar la operación." | La fuente dice "Lo más relevante: proteger la operación y continuidad" (en seguros). La frase lo cambia por "ordenar". q-escuela: "No te resuelvo: … ni el seguro de continuidad". q-red lo llama "tu necesidad principal, que es un seguro de operación y continuidad". | **"Casi no quiero crédito (solo uno de cada cuatro lo tomaría): quiero recibir transferencias, como el 50 % que hoy no las recibe. Proteger la operación, que es lo que más me preocupa, aquí solo lo encuentro a medias."** |
| E6 | cruce.json, acuicultor → red (principal) | "Vivo del crédito y necesito que alguien entienda mi ciclo productivo." | "Vivo del crédito" es correcto ("100% … es vital"). Pero q-red dice: "No te resuelvo: asistencia técnica piscícola específica (no la encontré documentada)". El crédito con plazos al ciclo está en q-comunidad (Banco Agrario, "plazos a ciclo"), que la página puso como plan B. | **"Vivo del crédito (todos lo tenemos) y quiero más para insumos, con tasas y plazos claros; aquí me lo dan con asesoría y alertas climáticas."** Otra opción: cambiar el principal a El banco de la comunidad (también fuerza 2) y dejar la red como plan B. |
| E7 | body.html, closeH, tarjeta 1 | "solo le habla de verdad al hospedaje y al maestro de obra. Para el resto es plan B" | En cruce.json el financiador es plan B de 8 arquetipos (taller, tendero, ropa, ferretería, plaza, panadería, platos, carpintería), no de los otros 22. Es un error de coherencia interna. | **"… solo le habla de verdad al hospedaje y al maestro de obra. Para otros ocho es plan B: presta o cobra, pero no explica tasas ni seguros."** |

### 2.2 No sustentado (no está en la fuente)

| # | Dónde | Texto actual | Por qué | Corrección propuesta (texto exacto) |
|---|---|---|---|---|
| N1 | cruce.json, café → red (principal) | "No tengo crédito y quiero aprender a usarlo: aquí vienen a la finca." | "0% tiene crédito" es correcto, pero "Solo 33% aceptaría crédito". La frase da a entender una demanda de crédito que dos de cada tres no tienen. El atributo ("Capacitación sobre uso responsable del crédito") dice qué valoran de un crédito, no que lo quieran. q-red tampoco resuelve el uso declarado: "crédito para nómina de cosecha". | **"Ninguno tenemos crédito y pocos lo queremos; si lo tomo, quiero que me enseñen a usarlo bien y que me protejan la cosecha del clima: aquí vienen a la finca."** |
| N2 | cruce.json, artesano → comunidad (principal) | "Ahorro en natillera: el crédito en grupo y el analista que me visita me resultan familiares." | La fuente dice "100% en efectivo y 20% en natilleras". Se generaliza a todo el arquetipo un rasgo del 20 %, y la "familiaridad" con el analista es una inferencia sin base. | **"Todos manejamos efectivo, uno de cada cinco ahorra en natillera y el 80 % pediría crédito para materia prima: aquí hay crédito en grupo y un analista que me visita."** |
| N3 | cruce.json, pecuario → comunidad (principal) | "Lo que más me importa es el seguro agropecuario…" | "Lo más relevante: seguro agropecuario" está dentro del apartado de seguros. La fuente no lo pone por encima del crédito (73,9 % pediría crédito para infraestructura). | **"En seguros, lo que más me importa es el agropecuario, y aquí me lo incentivan junto al crédito para mejorar la infraestructura."** |
| N4 | cruce.json, confección → escuela (principal) | "…tomar mi primer crédito por canales digitales." | "Ninguno tiene crédito. 67% aceptaría crédito para remodelar y para gastos personales." Que lo prefiera por canal digital no aparece. | **"Quiero ahorrar en la billetera y tomar mi primer crédito para remodelar el taller, con capacitación para usarlo bien."** |
| N5 | cruce.json, confección → red (plan B) | "Me forman en costos para pasar de maquila a negocio." | La aspiración de "pasar de maquila a negocio" no está en la fuente. El atributo es "Capacitación sobre uso responsable del crédito". | **"Me capacitan para usar bien el crédito y me prestan para remodelar."** |
| N6 | cruce.json, artesano → red (plan B) | "Quiero claridad y capacitación para vender mejor." | El atributo es "Tasas, plazos, costos y capacitación", es decir, capacitación financiera. "Vender mejor" no aparece. | **"Quiero claridad en tasas, plazos y costos, con capacitación."** |
| N7 | cruce.json, carpintería → financiador (plan B) | "CDT, y crédito o leasing para las máquinas." | La fuente dice "50% aceptaría crédito para materia prima e insumos". Las máquinas no aparecen. | **"CDT, y crédito para la madera y los insumos."** |
| N8 | cruce.json, tendero → financiador (plan B) | "Me dejan comprobar que el pago es real y me prestan para remodelar." | La ficha del tendero no habla de fraude. Su atributo de pagos es "Bajos costos; comisiones reducidas o nulas". | **"Cobro por billetera, como me lo piden mis clientes, y me prestan para remodelar."** |
| N9 | cruce.json, peluquería → comunidad (plan B) | "Me acompañan junto a otras peluquerías." | La necesidad de acompañarse entre pares no aparece. Lo que sí aparece: "83,3% aceptaría crédito para remodelar o adecuar el local". | **"Me prestan para adecuar el local y me acompañan junto a otras peluquerías."** |
| N10 | cruce.json, sin → mototaxi | "…sin RUT ni historial…" | "Generalmente no tiene crédito financiero" sustenta "sin historial". "Sin RUT" no está en la fuente (viene de q-financiador). | **"Necesita crédito o alquiler de la moto aunque no tenga historial crediticio y un seguro que proteja la continuidad de su trabajo si se la dañan o se la roban."** |
| N11 | cruce.json, q[3].vacio (escuela) | "…no hay nada para el campo…" | q-escuela da fuerza 1 (no 0) a los cuatro arquetipos agro, con productos: crédito Agropecuario de Mibanco, Agrimanager y crédito rural de delamujer. | **"…casi nada para el campo…"** |
| N12 | body.html, SHORT.cafe | "Caficultor" | El arquetipo es "Agricultor especializado (café, flores, cacao)", así que el nombre corto lo reduce a café. | **"Café, flores, cacao"** (o "Agricultor especializado") |
| N13 | body.html, BUSCA.bancolombia | "cobrar desde redes, la web o con el celular como datáfono, y aprender a vender mejor" | Ningún arquetipo que la elige (ropa, tecno, hospedaje, restaurante) pide en la fuente "aprender a vender" ni vende por redes. Sí pide transferencias, tarjeta y modernizarse. | **"cobrar en línea, por transferencia o con el celular como datáfono, y modernizar el negocio"** |
| N14 | body.html, archCard (etiqueta) | "≈4,8% de los micronegocios" (y equivalentes) | La fuente no tiene un peso por arquetipo, y los 24 no agotan su sector: el comercio incluye mucho más que 5 tipos de negocio. El método lo aclara al final, pero la ficha lo muestra como dato. | **"≈4,8 % (reparto del sector; aproximación)"** |

### 2.3 Observaciones que no cambian la categoría, pero conviene revisar

- **Platos preparados → escuela:** "…y sin cobros ocultos". q-escuela advierte: "ni la garantía de que no haya cobros sorpresa en todo el portafolio". El Depósito de Bajo Monto sin cuota de manejo cubre esto solo en parte. Sugiero "y con menos cobros ocultos".
- **Peluquería:** la fuente dice "bolsillos o alcancías", que puede ser físico. Leerlo como bolsillos de una billetera digital es una interpretación.
- **Tecno → escuela:** "Quiero empezar a recibir tarjeta" vale para el 42,9 % de quienes no la reciben, unos 27 % del arquetipo. Es razonable como voz, pero es minoría.
- **Reciclaje (sin):** el texto dice bien que el 71 % no quiere crédito, y luego da como "lo más cercano" un crédito verde (BioClima). Conviene poner primero el ahorro (Con Propósito de Mibanco, Cuenta Mi Propósito de Contactar).
- **Domiciliario (sin):** "ahorro automático en la plataforma" y "crédito según su historial de pedidos" vienen de la propuesta del estudio para el clúster itinerante, no de la ficha. Es razonable, pero se podría decir "el estudio propone…".
- **q[3].por** dice "comercios urbanos" y mete ahí la peluquería, que en el estudio es del clúster "Oficios especializados". Es una lectura coloquial, no un error.
- **Barra superior (SEG):** suma actividades sin arquetipo (minería en "Manufactura y producción"; profesionales, salud, educación e información en "Servicios"), mientras que los pesos por cuadrante solo reparten el 91 %. Es correcto, pero quien compare 38,3 % con los arquetipos de producción (37,2 %) puede confundirse. El método lo explica.
- **"Sin" = fuerza 1 en todos los cuadrantes:** en los archivos q no hay "0", así que "a nadie le hablan" quiere decir "nadie les responde la necesidad principal". Así lo dice closeH. Está bien.
- **Punto 4 (principal frente a lo que el cuadrante "no resuelve"):** hay contradicción clara en dos casos, acuicultor (E6) y restaurante (E5), y tensión en dos, café (N1, el crédito para nómina no se resuelve) y platos (cobros ocultos). En los otros 16 principales, lo que el q-*.md dice que no resuelve es secundario: casi siempre seguros de activos o personas clave, que la frase "por" no promete.

---

## 3. Límites de esta auditoría

1. **La fuente es un MD derivado del PDF, no el PDF.** El MD dice que es un "extracto" de dos secciones por arquetipo. No pude comprobar si el extracto omite matices (n por arquetipo, preguntas exactas, contexto cualitativo) ni si alguna cifra se transcribió mal. Una necesidad que aquí marqué como NO SUSTENTADO podría estar en otra sección del PDF.
2. **Muestras muy pequeñas.** 223 encuestas para 24 arquetipos, unas 9 por arquetipo. Cifras como "100%" o "0%" valen para 3 a 15 personas. La página lo advierte en cada ficha ("Muestra pequeña, no representativa"), y eso está bien.
3. **Los pesos son una construcción, no un dato.** Repartir cada sector EMICRON en partes iguales supone que los arquetipos agotan su sector y pesan igual. Ejemplos: el maestro de obra se queda con todo construcción (5,7 %), mientras cada panadería pesa 2,0 %; la bodega de reciclaje se lleva un tercio de transporte y almacenamiento. El 16,8 % "a nadie le hablan" hereda ese supuesto.
4. **Qué es la "necesidad principal".** La fuente no ordena las necesidades de cada arquetipo. Para el punto 4 tomé la necesidad que la frase "por" dice resolver y lo que cada q-*.md declara como prioridad ("lo que más te importa"). Otro criterio podría dar otro resultado en los casos de tensión.
5. **Fuera del alcance:** no verifiqué productos, marcas, tasas ni cifras de las entidades (por ejemplo, "+6.380 tenderos" o "256 caficultores"). Tampoco verifiqué los textos de marca (EM, qd, qi, D.js). Solo comprobé que la necesidad atribuida al arquetipo exista en la fuente.
6. El conteo de afirmaciones depende de cómo se parta cada texto. Las cifras del resumen sirven para ver el orden de magnitud, no son una medida exacta.
