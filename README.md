# Plan Maestro Agroproductivo · Seminario de Pedro Pablo Gómez

Plataforma web del plan maestro agroproductivo de la Orden de San Elías para el predio de unas 107 ha del Seminario de Pedro Pablo Gómez, en Jipijapa, Manabí, Ecuador. Presenta tres propuestas para presupuestos de USD 100.000, USD 200.000 y USD 300.000, con siete trabajadores de la Orden y transformación contratada, evaluadas de 2027 a 2051.

Sitio publicado: https://developerfildapps.github.io/ssee-plan-maestro-agroproductivo/

Las cifras del sitio son proyecciones del modelo del proyecto. No son resultados obtenidos. El ahorro alimentario es comida que la casa deja de comprar y nunca se cuenta como dinero disponible.

## Contenido del repositorio

- `index.html` y `src/`: código de la plataforma, con Vite, JavaScript sin framework, Leaflet, ECharts y three.js.
- `public/data/proyecto.json`: base única de datos que usan todas las secciones. La generan los scripts de `modelo/`.
- `public/data/geo/`: capas GeoJSON del lindero, el uso del suelo, las curvas de nivel, las zonas de olor y el diseño avícola.
- `public/data/terreno.json`: grilla de relieve de 5 m para la vista 3D.
- `public/fotos/`: fotografías de las recorridas de diciembre de 2026, sin metadatos EXIF.
- `public/descargas/`: entregables vigentes (planilla del modelo financiero, plan maestro, consulta a Agrocalidad, código del modelo y capas geográficas). `scripts/descargas.sh` arma los ZIP y `scripts/indice_descargas.py` escribe su índice.
- `modelo/archivo/`: archivo de investigación fuera de la plataforma publicada: historial de versiones (`proyecto_historico.json`), descargas y láminas anteriores y capas geográficas retiradas. `modelo/historial/` guarda las láminas de la versión 19.
- `modelo/`: código Python del modelo de optimización y simulación y de la exportación de datos.
- `modelo/laboratorio/`: motor del laboratorio de las iteraciones 21 a 30, sus pruebas de regresión (`pruebas/regresion.py`) y el archivo completo de corridas y planes.
- `modelo/corridas/`: resultados de las corridas que alimentan la base de datos. `v30/scripts/` mide y exporta el proyecto definitivo, `v30/base/` guarda las corridas publicadas y `v30/presentacion/` las láminas. `v19/` y `v18/` quedan en el archivo de investigación.
- `scripts/genera_docs.py`: arma `CHANGELOG.md` y los documentos de `docs/` desde la base de datos.
- `tests/`: controles de consistencia de los datos y de los simuladores del navegador.
- `docs/`: propuestas, inconsistencias corregidas, validaciones pendientes, limitaciones, fuentes, privacidad y forma de actualizar.
- `.github/workflows/pages.yml`: compilación y publicación automática en GitHub Pages.

## Desarrollo local

```
npm ci
npm test
npm run dev
npm run build
```

`npm run dev` levanta el sitio en `http://localhost:5173`. `npm run build` deja el sitio compilado en `dist/`.

`npm test` también controla la publicación vigente (`tests/vigente.test.mjs`): tabla fija de las tres propuestas, horizonte 2027 a 2051, diccionario de indicadores, sumas de transferencia y autoconsumo, presupuestos, ausencia de historial en datos y menú, y descargas.

`npm run test:planillas` compara la planilla Excel descargable con los datos publicados: tabla de las tres propuestas, VAN económico, transferencias, robustez, aporte, efectivo externo, gasto de régimen, sobrantes, productos sin destino y conciliación por producto. Necesita Python con openpyxl y la planilla recalculada.

`python3 modelo/laboratorio/pruebas/regresion.py` corre las pruebas de regresión del motor del laboratorio, incluida la reproducción de la tabla aprobada.

## Publicación

Cada envío a la rama `main` corre los controles de `tests/`, compila el sitio y lo publica en GitHub Pages. Si un control falla, la publicación se detiene y el sitio publicado queda como estaba.

## Actualización de los datos

El procedimiento está en [docs/actualizar.md](docs/actualizar.md).

## Privacidad

Lo que se revisó antes de publicar y lo que la Orden debe confirmar está en [docs/privacidad.md](docs/privacidad.md).

## Licencias de terceros

Las fuentes EB Garamond y Public Sans se distribuyen con licencia SIL Open Font License. Leaflet, ECharts, three.js y Vite tienen sus propias licencias de código abierto. Los mapas base se cargan desde OpenStreetMap y Esri con su atribución y no se copian al repositorio.
