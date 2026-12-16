#!/bin/bash
# Regenera todos los entregables desde public/data/proyecto.json
set -e
cd "$(dirname "$0")/.."
D=public/descargas; mkdir -p "$D"
python3 scripts/documento.py "$D/Plan Maestro Agroproductivo.md"
pandoc "$D/Plan Maestro Agroproductivo.md" -o "$D/Plan Maestro Agroproductivo.docx" --reference-doc=scripts/plantilla_documento.docx
(cd "$D" && soffice --headless --convert-to pdf "Plan Maestro Agroproductivo.docx" >/dev/null 2>&1)
python3 scripts/excel.py "$D/Plan Maestro Agroproductivo modelo financiero.xlsx"
python3 scripts/mapa.py "$D/Plan Maestro Agroproductivo mapa del predio.pdf"
python3 scripts/consulta.py /tmp/consulta.md && pandoc /tmp/consulta.md -o "$D/Consulta a Agrocalidad.docx" --reference-doc=scripts/plantilla_documento.docx
python3 scripts/presentacion_pdf.py "${BASE:-http://localhost:4173/}" "$D/Plan Maestro Agroproductivo presentacion ejecutiva.pdf"
rm -f "$D/Plan Maestro Agroproductivo capas geograficas.zip" "$D/Plan Maestro Agroproductivo motor de calculo.zip"
(cd public/data/geo && zip -qX "../../../$D/Plan Maestro Agroproductivo capas geograficas.zip" *.geojson)
zip -qrX "$D/Plan Maestro Agroproductivo motor de calculo.zip" modelo -x "*__pycache__*" "*/salidas/*"
python3 scripts/indice.py
