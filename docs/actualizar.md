# Actualización de los datos

La plataforma lee un solo archivo de datos: `public/data/proyecto.json`. Ninguna sección tiene cifras escritas a mano. Para cambiar una cifra se corre de nuevo la cadena del modelo y se vuelve a generar ese archivo.

## Cadena de cálculo

### Cadena vigente

1. `modelo/laboratorio/` guarda el motor del laboratorio (`motor.py`, `a7/lab7.py`, `a9/lib9.py`) con el que se armaron las configuraciones A30, B30 y C30 y sus pruebas de regresión en `pruebas/regresion.py`. Los planes definitivos están en `modelo/corridas/v30/base/r/`.
2. `modelo/corridas/v30/scripts/medir30.py` mide cada plan con el estado del laboratorio y escribe la corrida en el formato de la plataforma. `corridas30.sh` y `com30.sh` arman las variantes de construcción, los precios y las estrategias comerciales; `swap30.py` aísla el efecto de cada grupo de actividades.
3. `exporta30.py` separa la caja mensual con el calendario real de obra y la regla de trabajo de siete personas de la Orden más el personal especializado, y comprueba que reproduce la caja del modelo con una diferencia menor de USD 0,5 por mes. `analisis30.py` calcula los flujos físicos y la economía por actividad.
4. `definitivo30.py` reúne la tabla aprobada, las transferencias, la robustez, las alternativas, los planes por etapa, las decisiones condicionadas, las oportunidades y las limitaciones. Falla si la tabla aprobada no se reproduce.
5. `modelo/comercial_datos30.py` y `modelo/construye_datos30.py` escriben `public/data/proyecto.json`. Se corren desde `/home/claude/v6` con `PYTHONPATH=/home/claude/v6`.
6. `python3 scripts/genera_docs.py` actualiza `CHANGELOG.md` y `docs/` con el historial que guarda `modelo/archivo/proyecto_historico.json`. `construye_datos30.py` separa ese historial antes de escribir los datos publicados.
7. `python3 modelo/excel30.py public/data/proyecto.json "public/descargas/SSEE modelo financiero.xlsx"` arma la planilla, que se recalcula con LibreOffice. `python3 modelo/doc30.py public/data/proyecto.json "public/descargas/SSEE plan maestro.md"` arma el documento, que se convierte a Word con `pandoc --reference-doc=modelo/plantilla_documento.docx`. `bash scripts/descargas.sh` arma los ZIP y `python3 scripts/indice_descargas.py` escribe el índice de la biblioteca.
8. `npm test`, `npm run test:planillas`, `python3 modelo/laboratorio/pruebas/regresion.py` y `python3 tests/navegador/auditoria_ui.py` controlan datos, planilla, motor e interfaz.

### Versión 19 (refinamiento económico)

1. `modelo/corridas/v19/ls19.py` parte de la propuesta de la versión 18 corregida (reglas biológicas, pisos aprobados y galpón de guadua condicionado) y busca el calendario con el VAN económico como objetivo. `run19.py` resuelve el optimizador con el jornal de la Orden como precio sombra.
2. `metricas19.py` mide cada propuesta: VAN monetario y económico a USD 25 y USD 20, valor residual, jornal de equilibrio, cobertura sostenida con fondo de reposición, trabajo por actividad y por mes, animales comprados y propios.
3. `estres19.py` corre los escenarios adversos con el plan fijo y con la política adaptativa (`adapta19.py`). `frontera19.py`, `rodeo19.py`, `maiz19.py` y `guadua19.py` arman la frontera, el rodeo, el maíz y la construcción.
4. `refin19.py`, `modelo/reopt_datos19.py`, `modelo/comercial_datos19.py` y `modelo/construye_datos19.py` escriben `public/data/proyecto.json`. `pipeline19.sh` encadena los pasos.

### Versión 18 (reoptimización)

1. `modelo/com18.py` agrega al optimizador de `modelo/sistema6.py` la red comercial: venta por producto, canal, localidad y año, localidades atendidas, locales, flete, personal, galpón por secciones, núcleo de cerdas y continuidad de clientes.
2. `modelo/run18.py` resuelve una propuesta con su tope. Si la caja mensual simulada pasa el 95 % del tope, baja el tope interno y vuelve a resolver. Las especificaciones están en `modelo/corridas/v18/lista6.jsonl` y su ejecución en `lanza.sh`.
3. `modelo/fijo18.py` valúa un plan fijo con otro escenario, otra red comercial o decisiones de otro plan. `genaux.py` arma la lista de estrés, estrategias, locales, camión, método constructivo y análisis causal.
4. `metricas18.py` calcula la caja mensual, la política de transferencias, el VAN y la TIR de la explotación, el valor actual de las transferencias y del aporte y el valor económico con el trabajo de la Orden. `estres.sh` corre las pruebas de robustez de cada propuesta.
5. `modelo/reopt_datos.py` y `modelo/comercial_datos.py` arman los bloques de la reoptimización y del sistema comercial. `modelo/construye_datos.py` escribe `public/data/proyecto.json`. `modelo/excel18.py` y `modelo/doc18.py` generan la planilla y el documento.

### Cadena heredada de la versión 13.2

1. `modelo/sistema6.py` contiene el modelo de optimización lineal entera y la simulación mensual de caja.
2. `modelo/v13.py` arma el escenario del modelo y mide cada plan.
3. `modelo/corre13.py` optimiza cada plan con las especificaciones de `modelo/corridas/etapa1.jsonl` a `etapa3.jsonl`. Los planes de la auditoría de cierre están en `modelo/corridas/planes/`.
4. `modelo/fijo132.py` valora un plan con una variante de construcción avícola: `conv` usa el presupuesto de referencia de USD 70 por m² de obra y USD 30 por m² de equipo, y `guad` usa el presupuesto desagregado de la caña guadua. Informa en `excede_tope` cualquier actividad por encima de su tope de diseño.
5. `modelo/corre132.py` corre una lista de casos en formato JSONL. La lista vigente es `modelo/corridas/lista_vigente.jsonl`, con las implementaciones A, B y C, las estrategias comerciales y las sensibilidades. La lista anterior al sistema comercial profesional quedó en `modelo/corridas/lista_antes_comercial.jsonl`. La opción sin límite de efectivo externo quedó retirada el 11/12/2026: sus corridas anteriores se conservan en `modelo/corridas/historico_antes_comercial/` y ya no se calculan ni se publican. Esa carpeta guarda todas las corridas previas al sistema comercial profesional.
6. `modelo/comercial17.py` resuelve cada año la mezcla de canales, localidades, locales propios, camiones y personal comercial con la producción fija. `modelo/comercial_datos.py` arma los datos comerciales de la plataforma: matriz de precios, red, locales, logística, estrategias y la comparación con el modelo anterior.
7. `modelo/exporta_impl.py` separa la caja mensual de cada corrida en inversión fija, capital de trabajo, reposición, costos, mano de obra y ventas. Comprueba que la suma reproduce la caja del modelo. Con `modelo/flujos132.py` calcula los flujos físicos por producto, la economía por actividad y las fuentes y usos del dinero.
8. `modelo/audit_modelo.py` controla de forma independiente el balance de cada producto, el rezago biológico, la tierra y el agua de las implementaciones.
9. `modelo/construye_datos.py` reúne las corridas, el diseño avícola, el agua, el territorio y los textos y escribe `public/data/proyecto.json`.
10. `python3 scripts/genera_docs.py` actualiza `CHANGELOG.md` y `docs/`, incluida la matriz de hallazgos de `docs/auditoria.md`. `modelo/excel132.py` y `modelo/doc132.py` generan la planilla y el documento consolidado de las descargas.
11. `npm test` controla que la caja mensual reproduzca el efectivo externo máximo, que la cascada del régimen cierre, que fuentes y usos cumplan su identidad cada año y cada mes, que la economía por actividad concilie con el modelo, que los flujos físicos cierren, que ninguna actividad descartada tenga escala y que no haya correos, teléfonos ni claves en los datos. `tests/comercial.test.mjs` controla los cinco canales, la matriz de precios, la logística, los locales propios, el crédito a clientes y que la venta por pedidos no vuelva a aparecer. `npm run test:planillas` compara la planilla descargable con la plataforma.
12. `python3 tests/navegador/auditoria_ui.py fotos` recorre cada sección con las tres implementaciones y varios años y saca capturas de escritorio, tableta y teléfono. Necesita el sitio compilado servido en `localhost:8765`.
13. Un envío a `main` publica el sitio.

## Rutas del entorno de trabajo

Los scripts de `modelo/` usan rutas absolutas del entorno donde se armó el proyecto, por ejemplo `/home/claude/v6`, `/home/claude/v13` y `/home/claude/v132`. También leen resultados de versiones anteriores, como `v5/res_modelos.json` y `v12/params12.json`, que no están en este repositorio. Para correrlos en otra computadora hay que recrear esa estructura de carpetas o cambiar las rutas al comienzo de cada script.

## Requisitos

Python 3.11 con numpy, scipy 1.11 o posterior (usa el resolvedor HiGHS), openpyxl y pandas. Node 20 para la plataforma.
