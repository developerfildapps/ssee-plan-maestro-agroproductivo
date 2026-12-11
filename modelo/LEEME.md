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

Archivos agregados en la auditoría de cierre:

- `flujos132.py`: flujos físicos por producto, economía por actividad conciliada y fuentes y usos del dinero.
- `audit_modelo.py`: control independiente del balance de cada producto, el rezago biológico, la tierra y el agua.
- `hallazgos_auditoria.py`: matriz de hallazgos de la auditoría.
- `corre13.py`: optimización de una lista de especificaciones.

`corridas/` tiene las especificaciones de optimización de la auditoría (`etapa1.jsonl` a `etapa3.jsonl` y `optimizar.sh`), los planes optimizados (`planes/`), la lista vigente de valuaciones (`lista_todo2_132.jsonl`), las listas anteriores (`lista1.jsonl`, `lista2.jsonl`, `lista3.jsonl`), los grupos de actividades del análisis causal, los resultados de cada valuación (`resultados/`) y su exportación mensual (`exportadas/`).

Los scripts usan rutas absolutas del entorno de trabajo. El procedimiento completo está en `../docs/actualizar.md`.
