# Heavy user y light user de apps bancarias en Colombia

Proyecto para caracterizar a los usuarios intensivos (heavy) y ocasionales (light) de servicios financieros digitales en Colombia.

## Carpetas

- `scripts/segmentacion_findex.py`: segmentación con los microdatos del Global Findex 2025 (Banco Mundial). La base `.dta` no se guarda aquí; se descarga del [Microdata Library del Banco Mundial](https://microdata.worldbank.org/catalog/7885) y se pasa la ruta como argumento.
- `scripts/descargar_microdatos.py`: lo ejecuta la tarea automática de GitHub (`.github/workflows/descargar-microdatos.yml`). Busca en las páginas oficiales de Banca de las Oportunidades los microdatos de la Encuesta de Demanda de Inclusión Financiera y deja un registro en `datos/registro_descarga.md`.
- `resultados/`: tablas generadas (tamaño de segmentos, perfil, curva de amplitud y frecuencia).

## Método

Segmentación a priori con dos ejes:

- **Frecuencia** (pregunta fin6 del Findex): con qué frecuencia saca o envía plata de su cuenta. Alta = semanal. En Colombia solo se preguntó a quienes tienen cuenta en una entidad financiera (366 entrevistas, cerca del 39% de los adultos).
- **Amplitud**: cuántas de seis funciones digitales usa: consulta de saldo por celular o internet, pago de facturas por celular o computador, compra en línea, pago en tienda con celular o tarjeta, préstamo pedido por celular, remesa digital enviada o recibida. Amplia = 3 o más.

Segmentos: Heavy (frecuencia alta + amplitud amplia), Frecuente de rutina (alta + estrecha), Ocasional resolutivo (baja + amplia), Light (baja + estrecha).

Límites: muestra pequeña (75 entrevistas en el segmento heavy); uso declarado por la persona; las billeteras móviles no tienen pregunta de frecuencia propia en Colombia.
