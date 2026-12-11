# Pruebas en el navegador

Scripts de Playwright que recorren el sitio compilado. No corren en GitHub Actions: se usan antes de publicar.

- `recorrer.py` abre las 22 rutas en una pantalla de 1440 px y seis rutas en una de 390 px y registra los errores de la consola.
- `auditoria_ui.py` recorre cada sección con las cuatro implementaciones y tres años y busca errores de consola, secciones caídas y textos prohibidos: NaN, undefined, códigos internos, «sin escala», «Chicharrón» y presupuestos presentados como vigentes. Con el argumento `fotos` saca capturas de escritorio, tableta y teléfono.
- `interaccion.py` hace clic en el selector de implementación y en el de año en 15 secciones, comprueba que el contenido cambie, recorre la presentación con el teclado y verifica que el avance del plan 2027 quede guardado en el navegador.

Los tres esperan el sitio en `http://localhost:8765/ssee-plan-maestro-agroproductivo/index.html`, por ejemplo con `npm run build` y un servidor estático sobre `dist/`.
