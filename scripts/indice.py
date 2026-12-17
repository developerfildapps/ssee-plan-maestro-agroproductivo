"""Escribe public/descargas/indice.json con la lista de entregables."""
import json, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DES = os.path.join(RAIZ, 'public', 'descargas')
L = [('Plan Maestro Agroproductivo.pdf', 'Plan maestro', 'Documento completo: institución, recursos, sistema productivo, estrategias, economía, riesgos, validaciones, calendario, método y diccionario.', 'PDF'),
     ('Plan Maestro Agroproductivo.docx', 'Plan maestro, editable', 'El mismo documento para editar.', 'Word'),
     ('Plan Maestro Agroproductivo.md', 'Plan maestro, texto', 'El mismo documento en texto plano.', 'Markdown'),
     ('Plan Maestro Agroproductivo presentacion ejecutiva.pdf', 'Presentación ejecutiva', 'Catorce diapositivas, una idea por diapositiva.', 'PDF'),
     ('Plan Maestro Agroproductivo modelo financiero.xlsx', 'Planilla del plan', 'Flujos anuales con fórmulas, caja mensual, obras y diagrama de Gantt, fichas de actividades, balance de productos, escenarios, guadua, alternativas, validaciones, riesgos y diccionario.', 'Excel'),
     ('Plan Maestro Agroproductivo mapa del predio.pdf', 'Mapa del predio', 'Uso de la tierra, instalaciones existentes y proyectadas y sitio de granjas pendiente de decisión.', 'PDF'),
     ('Plan Maestro Agroproductivo mapa del predio.png', 'Mapa del predio, imagen', 'El mismo mapa como imagen.', 'PNG'),
     ('Consulta a Agrocalidad.docx', 'Consulta a Agrocalidad', 'Texto para firmar, con las escalas del plan. Se envía cuando la Orden defina el sitio de granjas.', 'Word'),
     ('Plan Maestro Agroproductivo capas geograficas.zip', 'Capas geográficas', 'Lindero, unidades de terreno, curvas de nivel, sitio de granjas, galpones, zonas y puntos en GeoJSON.', 'ZIP'),
     ('Plan Maestro Agroproductivo motor de calculo.zip', 'Motor de cálculo', 'Código Python que reproduce los indicadores y los escenarios adversos.', 'ZIP'),
     ('Plan Maestro Agroproductivo variantes ampliadas.pdf', 'Variantes ampliadas, documento complementario', 'Las ampliadas de A, B y C: criterio de selección, comparación de las seis configuraciones, territorio, trabajo, sensibilidades, supuestos y validaciones. No reemplaza al plan aprobado.', 'PDF'),
     ('Plan Maestro Agroproductivo variantes ampliadas.md', 'Variantes ampliadas, texto', 'El mismo documento complementario en texto plano.', 'Markdown')]
def tam(n):
    b = os.path.getsize(os.path.join(DES, n)); return (f'{b / 1048576:.1f} MB' if b > 1048576 else f'{round(b / 1024)} KB').replace('.', ',')
out = [dict(archivo=a, t=t, d=d, formato=fo, tamano=tam(a)) for a, t, d, fo in L if os.path.exists(os.path.join(DES, a))]
faltan = [a for a, *_ in L if not os.path.exists(os.path.join(DES, a))]
json.dump(out, open(os.path.join(DES, 'indice.json'), 'w'), ensure_ascii=False, indent=1)
print('indice', len(out), 'faltan', faltan)
