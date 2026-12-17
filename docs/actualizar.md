# Cómo actualizar la plataforma y los entregables

1. Los datos de la plataforma están en `public/data/proyecto.json`. Salen del motor de cálculo de `modelo/`.
2. `python3 modelo/reproducir.py` comprueba que el motor reproduce los indicadores publicados.
3. `bash scripts/entregables.sh` regenera los entregables de `public/descargas/` desde `proyecto.json`: plan maestro en Markdown, Word y PDF, planilla con fórmulas, presentación ejecutiva en PDF, mapa del predio, consulta a Agrocalidad, capas geográficas, motor de cálculo e índice de descargas. La presentación necesita la plataforma compilada y servida en `http://localhost:4173/` (`npm run build && npx vite preview --port 4173`).
4. `npm test` corre los controles de datos. `python3 tests/planilla.py` compara la planilla con los datos. `python3 tests/navegador/recorrer.py` recorre todas las páginas en cuatro tamaños de pantalla. `python3 tests/navegador/enlaces.py` sigue cada enlace interno en las tres estrategias, cada destino del buscador, las rutas de publicaciones anteriores y los enlaces de la publicación con seis configuraciones.
5. Al publicar en `main`, GitHub Actions corre `npm test`, compila y publica en GitHub Pages.

Antes de publicar, revisar la lista de `docs/privacidad.md`.
