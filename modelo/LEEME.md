# Modelo del proyecto

Código Python del modelo de optimización y simulación del Plan Maestro Agroproductivo, con los scripts de todas las versiones desde la 6. Los archivos de versiones anteriores se conservan como historial.

Archivos de la versión 13.2:

- `sistema6.py`: modelo lineal entero (scipy y HiGHS) y simulación mensual de caja.
- `v12.py` y `v13.py`: escenario y medición de cada plan.
- `avicola13.py`: dimensionamiento de la unidad avícola, densidad por mes y presupuesto desagregado.
- `fijo132.py`: valoración de un plan con una variante de construcción avícola.
- `corre132.py`: corrida de una lista de casos.
- `exporta_impl.py`: separación de la caja mensual por componente.
- `construye_datos.py`: armado de `public/data/proyecto.json`.
- `tests13.py`: pruebas de regresión del modelo.

`corridas/` tiene las listas de casos (`lista1.jsonl`, `lista2.jsonl`, `lista3.jsonl`), los grupos de actividades del análisis causal, los resultados de cada corrida (`resultados/`) y su exportación mensual (`exportadas/`).

Los scripts usan rutas absolutas del entorno de trabajo. El procedimiento completo está en `../docs/actualizar.md`.
