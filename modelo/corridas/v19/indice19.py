# -*- coding: utf-8 -*-
"""Agrega las descargas de la versión 19 al índice y marca las de la versión 18 como historial."""
import json, sys
base = sys.argv[1]; f = base + '/public/descargas/indice.json'
idx = json.load(open(f))
if not any(x['archivo'].endswith('v19.xlsx') for x in idx):
    for x in idx:
        if ' v18' in x['archivo'] and '(historial)' not in x['titulo']:
            x['titulo'] += ' (historial)'; x['desc'] = 'Versión 18 del 12/12/2026, anterior al refinamiento económico. ' + x['desc']
    nuevos = [
        dict(archivo='SSEE modelo financiero v19.xlsx', titulo='Modelo financiero v19', formato='Excel', tamano=0,
             desc='Tres propuestas con tope estricto de efectivo externo: VAN monetario y económico con fórmulas y el jornal de la Orden editable, comparación con la versión 18, frontera, trabajo por actividad, escenarios adversos con plan fijo y política adaptativa, más las hojas de caja, cascada, inversiones y fuentes y usos.'),
        dict(archivo='SSEE plan maestro v19 consolidado.docx', titulo='Documento consolidado v19', formato='Word', tamano=0,
             desc='Refinamiento económico del 12/12/2026: selección, comparación con la versión 18, auditoría del VAN, frontera, trabajo, aporte al seminario, escenarios adversos, construcción, maíz, rodeo, caña, inconsistencias, búsqueda, decisiones y limitaciones. El documento de la versión 18 queda como anexo.'),
        dict(archivo='SSEE plan maestro v19 consolidado.md', titulo='Documento consolidado v19, texto', formato='Markdown', tamano=0, desc='El mismo documento en Markdown.'),
        dict(archivo='SSEE modelo python v19.zip', titulo='Código del modelo v19', formato='ZIP', tamano=0,
             desc='Scripts Python del modelo: optimizador con la red comercial y precio sombra del jornal, simulación mensual, búsqueda local con reglas biológicas y pisos aprobados, métricas, estrés con política adaptativa, frontera y armado de los datos de la plataforma.')]
    idx = nuevos + idx
json.dump(idx, open(f, 'w'), ensure_ascii=False, indent=1)
print(len(idx), 'entradas')
