# Revisión de privacidad antes de publicar

El repositorio es público. Todo lo que contiene, incluido su historial, se puede leer y descargar desde internet.

## Lo que se revisó

- Fotografías: se quitaron los metadatos EXIF de los 36 archivos de imagen publicados, entre ellos la ubicación y el modelo del teléfono. La fecha y la hora de cada foto figuran en `public/data/fotos.json` porque ordenan la recorrida. En ninguna foto aparecen personas.
- Ubicación de las fotos: 17 fotos conservan la coordenada del GPS del teléfono en `public/data/fotos.json` para ubicarlas en el mapa. Todas caen dentro del lindero del predio, junto al camino nuevo, la obra y el maíz de Lepanto. Las otras 19 fotos no tienen coordenada y el sitio no les asigna una.
- Material de terceros: no se publicó la hoja topográfica del IGM recibida como imagen. Los mapas base se cargan desde OpenStreetMap y Esri y no se copian al repositorio.
- Personas: los datos no tienen nombres, correos, teléfonos ni documentos de identidad. Los responsables figuran por cargo, por ejemplo «Padre administrador» o «encargado de granja».
- Credenciales: no hay claves, tokens ni contraseñas. `tests/datos.test.mjs` controla correos, teléfonos y claves en cada compilación.
- Comunicaciones: no se publicaron mensajes internos ni documentos privados de la Orden. Los textos del sitio salen de los documentos del plan maestro.

## Lo que la Orden debe confirmar

El sitio muestra tres datos que la Orden aportó para el plan:

- La población del seminario y su gasto: 20 personas y USD 99.000 por año hoy, 76 residentes y USD 376.200 por año en régimen, USD 495.000 con la casa llena. De ahí salen todos los porcentajes de cobertura.
- El lindero del predio y el uso del suelo relevado.
- La ubicación del seminario y del punto de referencia de Lepanto, usadas para la distancia de olor de los galpones.

Si la Orden no autoriza publicar alguno, se reemplaza en `modelo/construye_datos.py` o en `public/data/geo/` y se publica de nuevo. El historial de git conserva la versión anterior. Para retirarla del todo hay que reescribir el historial o crear un repositorio nuevo.

## Privacidad en la interfaz

El avance del plan de ejecución 2027 que se marca en el sitio queda guardado en el navegador de cada dispositivo. No viaja a ningún servidor y otra persona no lo ve. El sitio no usa cookies ni servicios de analítica.
