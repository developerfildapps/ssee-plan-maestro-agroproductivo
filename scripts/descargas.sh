#!/bin/bash
# Arma los paquetes públicos de la biblioteca: código del modelo vigente y capas geográficas.
# El archivo de investigación (modelo/archivo, modelo/laboratorio completo, corridas anteriores) no se publica.
set -e
cd "$(dirname "$0")/.."
D=public/descargas
rm -f "$D/SSEE modelo python.zip" "$D/SSEE capas geo.zip"
MODS="agro16 analisis30 com18 comercial17 comercial_datos30 construye_datos30 contenido13 doc30 excel30 flujos132 hallazgos_auditoria matriz14 regla sistema6 suero16 v6 v7 v8 v81 v82 v9 v10 v11 v12 v13"
LISTA=$(for m in $MODS; do [ -f modelo/$m.py ] && echo modelo/$m.py; done)
zip -q -X "$D/SSEE modelo python.zip" $LISTA modelo/plantilla_documento.docx \
  -r modelo/corridas/v30 -x '*/__pycache__/*' '*.pyc'
zip -q -X "$D/SSEE modelo python.zip" modelo/laboratorio/motor.py modelo/laboratorio/a7/lab7.py modelo/laboratorio/a9/lib9.py modelo/laboratorio/pruebas/regresion.py \
  modelo/laboratorio/a9/out/* modelo/laboratorio/a8/out/A_e100.json modelo/laboratorio/a8/out/C_c300.json modelo/laboratorio/a8/out/Cmax_e.json \
  modelo/laboratorio/a8/out/B29alta.json modelo/laboratorio/a8/out/Bmax_e.json
(cd public/data/geo && zip -q -X "../../descargas/SSEE capas geo.zip" limite.geojson unidades.geojson curvas.geojson galpones.geojson sitio_sse.geojson puntos.geojson zonas.geojson teca.geojson)
ls -la "$D"
