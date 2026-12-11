"""Genera CHANGELOG.md y los documentos de docs/ a partir de public/data/proyecto.json.

Uso: python3 scripts/genera_docs.py   (desde la raíz del repositorio)
"""
import json
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(RAIZ, 'public', 'data', 'proyecto.json'), encoding='utf-8'))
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

# Resumen de las cuatro implementaciones
t = ['# Las cuatro implementaciones', '', f"Gasto anual de referencia del seminario: {usd(D['meta']['gasto'])}. Régimen: {D['meta']['regimen']}. {D['meta']['nota']}", '',
     fila(['Implementación', 'Construcción', 'Efectivo externo máximo', 'Mes del pico', 'Aporte en régimen', 'Flujo monetario', 'Cobertura', 'Año del 60 %', 'Plena producción']), fila(['---'] * 9)]
for i in D['orden']:
    im = D['impl'][i]
    r = im['resumen']
    t.append(fila([f"{i} · {im['nombre']}", D['metodos'][im['metodo']]['n'] if im['metodo'] in D['metodos'] else im['metodo'], usd(r['ext']), r['mes_ext_txt'], usd(r['aporte']), usd(r['caja']),
                   f"{r['cobertura'] * 100:.1f} %".replace('.', ','), r['anio60'], r['madura']]))
escribe('docs/implementaciones.md', '\n'.join(t))
print('docs generados')
