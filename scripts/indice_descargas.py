"""Escribe public/descargas/indice.json con las descargas vigentes, su tamaño y su descripción.
Uso: python3 scripts/indice_descargas.py  (desde la raíz del repositorio, después de generar las descargas)"""
import json
import os

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'public', 'descargas')
E = [
    ('SSEE plan maestro.docx', 'Plan maestro', 'Word', 'Documento del proyecto: propósito, predio y diagnóstico, agua, infraestructura, actividades, comercialización, comparación de las tres propuestas, inversión, rentabilidad, transferencias y cobertura, empleo, cronograma, plan ejecutable, validaciones, riesgos y metodología.'),
    ('SSEE plan maestro.md', 'Plan maestro, texto', 'Markdown', 'El mismo documento en texto plano.'),
    ('SSEE modelo financiero.xlsx', 'Modelo financiero', 'Excel', 'Las tres propuestas con fórmulas: indicadores, transferencias, VAN económico con el jornal editable, escenarios adversos, alternativas, plan por etapas, empleo, caja mensual, inversiones, destino de la producción y fuentes y usos del dinero.'),
    ('SSEE modelo python.zip', 'Código del modelo', 'ZIP', 'Scripts Python que simulan la explotación, miden las tres propuestas y generan los datos de la plataforma, la planilla y el documento, con sus pruebas.'),
    ('SSEE capas geo.zip', 'Capas geográficas', 'ZIP', 'Lindero, unidades de terreno, curvas de nivel, sitio de granjas, galpones, zonas de búsqueda, puntos de referencia y observaciones en GeoJSON.'),
    ('SSEE consulta Agrocalidad.docx', 'Consulta a Agrocalidad', 'Word', 'Texto para firmar de la consulta previa sobre el sitio avícola y el segundo sitio porcino. Describe la capacidad máxima del sitio.'),
    ('SSEE consulta Agrocalidad.md', 'Consulta a Agrocalidad, texto', 'Markdown', 'La misma consulta en texto plano.'),
]


def peso(n):
    return f'{n / 1024:.0f} KB' if n < 1024 * 1024 else f'{n / 1024 / 1024:.1f} MB'.replace('.', ',')


I = []
for a, t, f, d in E:
    n = os.path.getsize(os.path.join(D, a))
    I.append(dict(archivo=a, titulo=t, formato=f'{f} · {peso(n)}', tamano=n, desc=d))
json.dump(I, open(os.path.join(D, 'indice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('indice', len(I))
