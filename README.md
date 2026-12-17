# Plan Maestro Agroproductivo · Seminario de Pedro Pablo Gómez

Plataforma del Plan Maestro Agroproductivo de la Orden de San Elías para el Seminario de Pedro Pablo Gómez, en Jipijapa, Manabí, Ecuador.

Sitio publicado: https://developerfildapps.github.io/ssee-plan-maestro-agroproductivo/

## Qué contiene

- `index.html` y `src/`: la plataforma web (Vite, JavaScript sin framework, ECharts, Leaflet y three.js). Cada página está en `src/paginas/`.
- `public/data/proyecto.json`: todos los datos de la plataforma. `public/data/geo/`: capas geográficas. `public/fotos/`: fotos de las recorridas, sin metadatos.
- `public/descargas/`: entregables. Plan maestro en PDF, Word y Markdown, planilla con fórmulas, presentación ejecutiva, mapa del predio, consulta a Agrocalidad, capas geográficas y motor de cálculo.
- `modelo/`: motor de cálculo en Python. `reproducir.py` comprueba que el motor reproduce los indicadores publicados.
- `scripts/`: generadores de los entregables a partir de `proyecto.json`.
- `tests/`: controles de datos (`npm test`), de la planilla (`python3 tests/planilla.py`), recorrido en navegador (`python3 tests/navegador/recorrer.py`) y enlaces (`python3 tests/navegador/enlaces.py`).
- `docs/`: cómo actualizar y controles de privacidad.

## Uso local

```
npm ci
npm run dev
```

Para compilar: `npm run build`. Para regenerar los entregables: `bash scripts/entregables.sh` (ver `docs/actualizar.md`).

## Publicación

Cada cambio en `main` corre los controles de datos, compila el sitio y lo publica en GitHub Pages.

Las cifras de la plataforma son proyecciones del modelo del proyecto, no resultados obtenidos.
