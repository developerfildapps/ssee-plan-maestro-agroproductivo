#!/usr/bin/env bash
# Regenera las descargas vigentes desde public/data/proyecto.json: planilla, documento, consulta, ZIP e índice.
# Uso: bash scripts/entregables.sh  (desde la raíz del repositorio; necesita LibreOffice y pandoc)
set -euo pipefail
D=public/descargas
python3 modelo/excel30.py public/data/proyecto.json "$D/SSEE modelo financiero.xlsx"
python3 "$(ls -d /root/.claude/skills/synced/*/xlsx/scripts/recalc.py 2>/dev/null | head -1 || echo scripts/recalc.py)" "$D/SSEE modelo financiero.xlsx" 180 | grep -E '"status"|"total_errors"'
python3 modelo/doc30.py public/data/proyecto.json "$D/SSEE plan maestro.md"
pandoc "$D/SSEE plan maestro.md" -o "$D/SSEE plan maestro.docx" --reference-doc=modelo/plantilla_documento.docx
pandoc "$D/SSEE consulta Agrocalidad.md" -o "$D/SSEE consulta Agrocalidad.docx" --reference-doc=modelo/plantilla_documento.docx
bash scripts/descargas.sh
python3 scripts/indice_descargas.py
