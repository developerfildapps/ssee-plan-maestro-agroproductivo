# Controles de privacidad antes de publicar

El repositorio es público. Antes de cada publicación:

- No incluir credenciales, tokens, claves ni archivos de configuración local.
- No incluir datos personales innecesarios, comunicaciones internas ni documentos privados de la Orden.
- Las fotos se publican sin metadatos EXIF. Comprobar con `python3 -c "from PIL import Image; ..."` que ninguna foto conserve metadatos.
- Las coordenadas publicadas son las del predio, sus unidades de terreno y los puntos de observación de las recorridas. No se publican coordenadas de instalaciones sensibles fuera del predio.
- Las capas geográficas no llevan atributos de trabajo: versiones, procedencia de polígonos o nombres de archivo.
- Los datos de lugares de terceros obtenidos de servicios de mapas no se incorporan a la plataforma.
