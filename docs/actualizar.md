# Actualización de los datos

La plataforma lee un solo archivo de datos: `public/data/proyecto.json`. Ninguna sección tiene cifras escritas a mano. Para cambiar una cifra se corre de nuevo la cadena del modelo y se vuelve a generar ese archivo.

## Cadena de cálculo

1. `modelo/sistema6.py` contiene el modelo de optimización lineal entera y la simulación mensual de caja.
2. `modelo/v13.py` arma el escenario de la versión 13 y mide cada plan.
3. `modelo/fijo132.py` valora un plan con una variante de construcción avícola: `conv` usa el presupuesto vigente de USD 70 por m² de obra y USD 30 por m² de equipo, y `guad` usa el presupuesto desagregado de la caña guadua.
4. `modelo/corre132.py` corre una lista de casos en formato JSONL. Las listas de la versión 13.2 están en `modelo/corridas/`.
5. `modelo/exporta_impl.py` separa la caja mensual de cada corrida en inversión fija, capital de trabajo, reposición, costos, mano de obra y ventas. Comprueba que la suma reproduce la caja del modelo.
6. `modelo/construye_datos.py` reúne las corridas, el diseño avícola, el agua, el territorio y los textos y escribe `public/data/proyecto.json`.
7. `python3 scripts/genera_docs.py` actualiza `CHANGELOG.md` y `docs/`.
8. `npm test` controla que la caja mensual reproduzca el efectivo externo máximo, que la cascada del régimen cierre, que el simulador hídrico del navegador coincida con el modelo y que no haya correos, teléfonos ni claves en los datos.
9. Un envío a `main` publica el sitio.

## Rutas del entorno de trabajo

Los scripts de `modelo/` usan rutas absolutas del entorno donde se armó el proyecto, por ejemplo `/home/claude/v6`, `/home/claude/v13` y `/home/claude/v132`. También leen resultados de versiones anteriores, como `v5/res_modelos.json` y `v12/params12.json`, que no están en este repositorio. Para correrlos en otra computadora hay que recrear esa estructura de carpetas o cambiar las rutas al comienzo de cada script.

## Requisitos

Python 3.11 con numpy, scipy 1.11 o posterior (usa el resolvedor HiGHS), openpyxl y pandas. Node 20 para la plataforma.
