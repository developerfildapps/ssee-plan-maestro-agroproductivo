"""Genera CHANGELOG.md y los documentos de docs/ a partir de public/data/proyecto.json.

Uso: python3 scripts/genera_docs.py   (desde la raíz del repositorio)
"""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(RAIZ, 'public', 'data', 'proyecto.json'), encoding='utf-8'))
# El historial (cambios, inconsistencias, inventario, auditoría) vive en el archivo de investigación, fuera de la plataforma publicada.
H = json.load(open(os.path.join(RAIZ, 'modelo', 'archivo', 'proyecto_historico.json'), encoding='utf-8'))
for _k in ('cambios', 'inconsistencias', 'inventario', 'auditoria'):
    D.setdefault(_k, H.get(_k))
for _i, _x in H.get('impl', {}).items():
    for _k in ('antes', 'antes_demo'):
        if _k in _x: D['impl'][_i].setdefault(_k, _x[_k])
os.makedirs(os.path.join(RAIZ, 'docs'), exist_ok=True)


def usd(v):
    return 'USD ' + f'{round(v):,}'.replace(',', '.')


def escribe(rel, texto):
    with open(os.path.join(RAIZ, rel), 'w', encoding='utf-8') as f:
        f.write(texto.strip() + '\n')


def fila(celdas):
    return '| ' + ' | '.join(str(c).replace('|', '/').replace('\n', ' ') for c in celdas) + ' |'


# Registro de cambios
t = ['# Registro de cambios', '', 'Versiones del Plan Maestro Agroproductivo. Ninguna versión anterior se borró: los archivos históricos siguen en el proyecto con su estado.', '']
for c in D['cambios']:
    t += [f"## Versión {c['v']} · {c['fecha']}", '', f"{c['t']}. {c['d']}", '']
escribe('CHANGELOG.md', '\n'.join(t))

# Inconsistencias encontradas en la auditoría
t = ['# Inconsistencias encontradas en la auditoría de la versión 13.2', '',
     fila(['Inconsistencia', 'Dónde estaba', 'Corrección', 'Estado']), fila(['---'] * 4)]
t += [fila([x['n'], x['donde'], x['corr'], x['estado']]) for x in D['inconsistencias']]
escribe('docs/inconsistencias.md', '\n'.join(t))

# Validaciones pendientes
t = ['# Validaciones pendientes', '', 'Cada validación condiciona una parte del plan. Las fechas salen del plan de ejecución 2027.', '']
for v in D['validaciones']:
    t += [f"## {v['id']} · {v['n']}", '',
          f"- Qué se mide: {v['que']}.", f"- Motivo: {v['porque']}.", f"- Método: {v['como']}.",
          f"- Responsable: {v['quien']}.", f"- Plazo: {v['cuando']}.", f"- Condiciona: {v['condiciona']}.",
          f"- Si el resultado es desfavorable: {v['desfavorable']}.", '']
escribe('docs/validaciones.md', '\n'.join(t))

# Fuentes
t = ['# Fuentes', '', fila(['Fuente', 'Tipo', 'Fecha', 'Ubicación']), fila(['---'] * 4)]
for f in D['fuentes']:
    t.append(fila([f['t'], f.get('tipo', ''), f.get('fecha', ''), f.get('url') or f.get('archivo', '')]))
escribe('docs/fuentes.md', '\n'.join(t))

# Inventario de archivos del proyecto
t = ['# Inventario de archivos del proyecto', '', fila(['Archivo', 'Versión', 'Estado', 'Vigente', 'Desactualizado', 'Depende de']), fila(['---'] * 6)]
t += [fila([x['arch'], x['ver'], x['estado'], x['vig'], x['desact'], x['dep']]) for x in D['inventario']]
escribe('docs/inventario.md', '\n'.join(t))

# Resumen de las propuestas definitivas (versión 30)
F = D['definitivo']
pc = lambda v: f"{v * 100:.1f} %".replace('.', ',')
t = ['# Las tres propuestas definitivas', '', f"Versión {D['meta']['version']} del 14/12/2026. Siete trabajadores de la Orden, jornal contratado de USD 20, trabajo de la Orden valuado en USD 20, transformación contratada, un mes de reserva y política de transferencias aprobada. Gasto anual del seminario en régimen: {usd(D['meta']['gasto'])}.", '',
     fila(['Propuesta', 'Presupuesto', 'Efectivo externo', 'VAN económico', 'Transferencia anual', 'Autoconsumo anual', 'Cobertura institucional', 'Empleo remunerado', 'Transferencias desde']), fila(['---'] * 9)]
for i in D['orden']:
    m = F['props'][i]['m']
    t.append(fila([f"{i} · {F['props'][i]['nombre']}", usd(F['props'][i]['presupuesto']), usd(m['ext']), usd(m['e20']), usd(m['treg']), usd(m['evit']), pc(m['cobT']), f"{m['emp']:.1f}".replace('.', ','), m['prims']]))
t += ['', '## Lo que muestra la comparación', ''] + ['- ' + x for x in F['comparacion']['hechos']]
t += ['', '## Alternativas medidas fuera de la selección', '', fila(['Configuración', 'Efectivo externo', 'VAN económico', 'Cobertura', 'Empleo']), fila(['---'] * 5)]
for a in F['alternativas']:
    t.append(fila([a['n'], usd(a['ext']), usd(a['e20']), pc(a['cobT']), f"{a['emp']:.1f}".replace('.', ',')]))
t += ['', '## Limitaciones', ''] + ['- ' + x for x in F['limitaciones']]
escribe('docs/implementaciones.md', '\n'.join(t))
# Auditoría de cierre: matriz de hallazgos e indicadores antes y después
AU = D['auditoria']
t = ['# Auditoría de cierre', '', f"Fecha: {AU['fecha'][8:10]}/{AU['fecha'][5:7]}/{AU['fecha'][:4]}. {len(AU['hallazgos'])} hallazgos. Los indicadores de antes son los publicados en el commit ad271ed. Ese commit se conserva en la rama version-antes-auditoria. Los de después son los del cierre de la auditoría, con el gasto fijo de USD 495.000, y se conservan en la rama version-antes-demografia. Los vigentes, con la corrección demográfica, están en docs/implementaciones.md.", '',
     '## Indicadores antes y después', '', fila(['Implementación', 'Efectivo externo antes', 'Después', 'Aporte antes', 'Después', '60 % antes', 'Después', 'Valor actual antes', 'Después']), fila(['---'] * 9)]
for i in D['orden']:
    im = D['impl'][i]; a_ = im['antes']; r = im['antes_demo']
    t.append(fila([f"{i} · {im['nombre']}", usd(a_['ext']), usd(r['ext']), usd(a_['aporte']), usd(r['aporte']), a_['a60'], r['anio60'], usd(a_['van']), usd(r['van'])]))
t += ['', '## Matriz de hallazgos', '', fila(['Hallazgo', 'Gravedad', 'Sección', 'Problema', 'Causa raíz', 'Evidencia', 'Impacto', 'Corrección', 'Prueba', 'Estado']), fila(['---'] * 10)]
for x in AU['hallazgos']:
    t.append(fila([x['id'], x['sev'], x['sec'], x['prob'], x['causa'], x['evid'], x['imp'], x['corr'], x['prueba'], x['estado']]))
escribe('docs/auditoria.md', '\n'.join(t))
print('docs generados')
