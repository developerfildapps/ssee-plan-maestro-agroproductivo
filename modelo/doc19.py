"""Documento consolidado de la versión 19 (refinamiento económico del 12/12/2026) generado desde public/data/proyecto.json.
El documento consolidado de la versión 18 se conserva completo como anexo de historial.
Uso: python3 doc19.py <proyecto.json> <limitaciones.md> <documento v18.md> <salida.md>
"""
import json
import sys

D = json.load(open(sys.argv[1], encoding='utf-8'))
LIM = open(sys.argv[2], encoding='utf-8').read().split('\n', 2)[2].strip()
PREV = open(sys.argv[3], encoding='utf-8').read()
SAL = sys.argv[4]
R = D['reopt']; F = D['refin']; REC = R['recomendada']; IM = ['A', 'B', 'C']; M = R['metricas']


def miles(v, d=0):
    s = f'{v:,.{d}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def usd(v):
    if v is None: return 'no disponible'
    return ('−' if round(v) < 0 else '') + 'USD ' + miles(abs(round(v)))


def usds(v):
    if v is None: return ''
    return ('+' if v >= 0 else '−') + 'USD ' + miles(abs(round(v)))


def pct(v):
    return 'no definida' if v is None else miles(v * 100, 1) + ' %'


def anio(v):
    return str(v) if v else 'ningún año del horizonte'


def tabla(cab, filas):
    t = ['| ' + ' | '.join(cab) + ' |', '| ' + ' | '.join(['---'] * len(cab)) + ' |']
    t += ['| ' + ' | '.join(str(c) for c in f) + ' |' for f in filas]
    return '\n'.join(t)


def vf(t, y):
    if y is None: return 'no llega' if t == 'anio' else 'no aplica'
    return usd(y) if t == 'usd' else pct(y) if t == 'pct' else str(y) if t in ('anio', 'txt') else miles(y, 1) if t == 'n1' else miles(y)


def df_(t, y):
    if y is None: return ''
    return usds(y) if t == 'usd' else (('+' if y >= 0 else '−') + miles(abs(y) * 100, 1) + ' pp') if t == 'pct' else (('+' if y >= 0 else '−') + miles(abs(y), 1 if t == 'n1' else 0))


S = F['seleccion']; A = F['auditoria_van']; I = F['institucional']; m = M[REC]
t = []
t.append('# Plan Maestro Agroproductivo · versión 19, documento consolidado')
t.append(f"Seminario de Pedro Pablo Gómez · Orden de San Elías · Manabí, Ecuador. Fecha: {D['meta']['fecha'][8:10]}/{D['meta']['fecha'][5:7]}/{D['meta']['fecha'][:4]}. Las cifras son proyecciones del modelo del proyecto y no resultados obtenidos.")

t.append('## Resumen ejecutivo')
t.append('La versión 19 parte de las tres propuestas de la versión 18 y las refina. Se auditó el cálculo del VAN monetario y del VAN económico, se armó la frontera entre cobertura del gasto y valor económico, '
         'se revisó el uso del trabajo de la Orden, el maíz, el rodeo fundador, el material vegetal, la construcción del galpón y la venta de caña, y se probó cada propuesta con escenarios adversos con el plan fijo y con una política adaptativa de inversiones.')
t.append(tabla(['Criterio'] + IM, [
    ['Efectivo externo máximo'] + [usd(c['ext']) for c in S['criterios']],
    ['Reserva bajo el tope'] + [usd(c['reserva']) for c in S['criterios']],
    ['VAN monetario de la explotación'] + [usd(c['van_expl']) for c in S['criterios']],
    ['VAN económico, jornal de la Orden a USD 25'] + [usd(c['van_econ_25']) for c in S['criterios']],
    ['VAN económico, jornal de la Orden a USD 20'] + [usd(c['van_econ_20']) for c in S['criterios']],
    ['VAN económico a USD 25 con valor residual'] + [usd(c['van_econ_25_res']) for c in S['criterios']],
    ['Jornal de la Orden que deja el VAN económico en cero'] + ['USD ' + miles(c['jeq'], 1) for c in S['criterios']],
    ['Aporte de régimen'] + [usd(c['aporte']) for c in S['criterios']],
    ['Cobertura promedio del gasto'] + [pct(c['cobertura']) for c in S['criterios']],
    ['60 % sostenido con fondo de reposición desde'] + [anio(c['sost60_f']) for c in S['criterios']],
    ['Empleo pagado (puestos)'] + [miles(c['emp'], 1) for c in S['criterios']],
    ['Jornales de la Orden por año'] + [miles(c['jor_orden']) for c in S['criterios']],
]))
t.append(f'La propuesta recomendada es la {REC}.')
for p in S['puntos']: t.append('- ' + p)

t.append('## Comparación con la versión 18')
for x in IM:
    t.append(f'### Propuesta {x}')
    t.append(tabla(['Indicador', 'Versión 18', 'Versión 19', 'Diferencia', 'Causa'], [[f['n'], vf(f['t'], f['v18']), vf(f['t'], f['v19']), df_(f['t'], f['dif']), f['causa']] for f in F['comparacion'][x]]))

t.append('## Auditoría del VAN monetario y del VAN económico')
for c in F['chequeos']: t.append('- ' + c)
t.append(tabla(['Medida'] + [f'{x} v18' for x in IM] + [f'{x} v19' for x in IM], [
    ['VAN monetario de la explotación'] + [usd(A[x]['v18']['van_explotacion']) for x in IM] + [usd(A[x]['v19']['van_explotacion']) for x in IM],
    ['Valor actual del ahorro alimentario'] + [usd(A[x]['v18']['va_evitado']) for x in IM] + [usd(A[x]['v19']['va_evitado']) for x in IM],
    ['Jornales de la Orden descontados'] + [miles(A[x]['v18']['va_jor_orden']) for x in IM] + [miles(A[x]['v19']['va_jor_orden']) for x in IM],
    ['VAN económico a USD 25'] + [usd(A[x]['v18']['van_econ_25']) for x in IM] + [usd(A[x]['v19']['van_econ_25']) for x in IM],
    ['VAN económico a USD 20'] + [usd(A[x]['v18']['van_econ_20']) for x in IM] + [usd(A[x]['v19']['van_econ_20']) for x in IM],
    ['VAN económico a USD 25 con valor residual'] + [usd(A[x]['v18']['van_econ_25_res']) for x in IM] + [usd(A[x]['v19']['van_econ_25_res']) for x in IM],
    ['VAN económico a USD 20 con valor residual'] + [usd(A[x]['v18']['van_econ_20_res']) for x in IM] + [usd(A[x]['v19']['van_econ_20_res']) for x in IM],
    ['Jornal de equilibrio'] + ['USD ' + miles(A[x]['v18']['jornal_equilibrio'], 1) for x in IM] + ['USD ' + miles(A[x]['v19']['jornal_equilibrio'], 1) for x in IM],
    ['Valor económico de 2027 a 2034'] + [usd(A[x]['v18']['va_econ_inversion']) for x in IM] + [usd(A[x]['v19']['va_econ_inversion']) for x in IM],
    ['Valor económico de 2035 a 2051'] + [usd(A[x]['v18']['va_econ_regimen']) for x in IM] + [usd(A[x]['v19']['va_econ_regimen']) for x in IM],
    ['Operación positiva de ahí en más desde'] + [anio(A[x]['v18']['primer_oper_pos']) for x in IM] + [anio(A[x]['v19']['primer_oper_pos']) for x in IM],
]))
C = F['condiciones']
t.append('El VAN económico negativo no es una pérdida anual: la operación de cada año es positiva desde el año indicado. El valor se pierde en la inversión de los primeros años, cuando la Orden trabaja mucho y la producción todavía no llega.')
for x in IM:
    pr = f"precios de venta {miles((C[x]['precio'] - 1) * 100, 1)} % más altos" if C[x]['precio'] else 'una suba de precios fuera del rango probado (hasta 10 %)'
    t.append(f"- {x}: el VAN económico a USD 25 llega a cero con un jornal de la Orden de USD {miles(C[x]['jornal'], 1)} o con {pr}. Con valor residual queda en {usd(C[x]['residual'])}.")

t.append('## Frontera entre cobertura y valor económico')
t.append(F['frontera']['nota'])
fr = F['frontera']
filas = []
for p in fr['propuestas'] + fr['optimizador'] + [q for q in fr['estructura'] if q['ef25'] or q['ef20']]:
    filas.append([p.get('n') or ('Sin ' + ', '.join(p['quitados']) if p['quitados'] else 'Estructura completa'), p['cap'], pct(p['cob']), usd(p['van_econ_25']), usd(p['van_econ_20']), usd(p['van_expl']), usd(p['ext']), miles(p['jor_orden']), 'sí' if p['ef25'] else 'no', 'sí' if p['ef20'] else 'no'])
t.append(tabla(['Punto', 'Tope', 'Cobertura', 'VAN econ. USD 25', 'VAN econ. USD 20', 'VAN monetario', 'Efectivo externo', 'Jornales Orden', 'Eficiente a 25', 'Eficiente a 20'], filas))

t.append('## Trabajo')
t.append(F['trabajo_nota'])
for x in IM:
    T = F['trabajo'][x]
    t.append(f"### Propuesta {x}")
    t.append(f"Régimen: {miles(T['jornales'])} jornales por año, {miles(T['jor_orden'])} de la Orden sobre una capacidad de {miles(T['cap_orden_anual'])}. Empleo pagado: {miles(T['emp'], 1)} puestos, {miles(T['emp_com'], 1)} comerciales y {miles(T['emp_campo'], 1)} de campo. "
             f"Con el 60 % del gasto como piso quedan {usd(T['holgura_60'])} por año para pagar trabajo que hoy hace la Orden: unos {miles(T['puestos_extra_60'], 1)} puestos. "
             f"El costo formal de un puesto permanente con el salario básico de 2027 ronda USD {miles(T['costo_formal']['2027'], 1)} por jornada; pagarlo en los puestos de campo resta {usd(T['efecto_formal'])} por año.")
    t.append(tabla(['Actividad', 'Jornales de régimen', 'Aporte de régimen', 'Aporte por jornal', 'Margen económico a USD 25', 'Margen económico a USD 20'],
                   [[a['n'], miles(a['jor']), usd(a['aporte']), 'no aplica' if a['por_jornal'] is None else 'USD ' + miles(a['por_jornal'], 1), usd(a['econ25']), usd(a['econ20'])] for a in T['actividades']]))
    t.append(tabla(['Disponibilidad de la Orden', 'Jornales de la Orden', 'Empleo pagado', 'Aporte', 'Cobertura', 'Efectivo externo'],
                   [[e['n'], miles(e['jor_orden']), miles(e['emp'], 1), usd(e['aporte']), pct(e['cobertura']), usd(e['ext'])] for e in T['escenarios']]))

t.append('## Aporte al seminario')
t.append(tabla(['Indicador'] + [f'{x} v18' for x in IM] + [f'{x} v19' for x in IM], [
    ['Ganancia monetaria'] + [usd(I[x]['v18']['caja']) for x in IM] + [usd(I[x]['v19']['caja']) for x in IM],
    ['Ahorro alimentario'] + [usd(I[x]['v18']['evitado']) for x in IM] + [usd(I[x]['v19']['evitado']) for x in IM],
    ['Aporte económico total'] + [usd(I[x]['v18']['aporte']) for x in IM] + [usd(I[x]['v19']['aporte']) for x in IM],
    ['Efectivo transferible'] + [usd(I[x]['v18']['transferible']) for x in IM] + [usd(I[x]['v19']['transferible']) for x in IM],
    ['Cobertura total promedio'] + [pct(I[x]['v18']['cobertura']) for x in IM] + [pct(I[x]['v19']['cobertura']) for x in IM],
    ['Cobertura monetaria'] + [pct(I[x]['v18']['cobertura_monetaria']) for x in IM] + [pct(I[x]['v19']['cobertura_monetaria']) for x in IM],
    ['Primer año con 60 %'] + [anio(I[x]['v18']['primer60']) for x in IM] + [anio(I[x]['v19']['primer60']) for x in IM],
    ['60 % sostenido sin fondo desde'] + [anio(I[x]['v18']['sost60']) for x in IM] + [anio(I[x]['v19']['sost60']) for x in IM],
    ['60 % sostenido con fondo desde'] + [anio(I[x]['v18']['sost60_f']) for x in IM] + [anio(I[x]['v19']['sost60_f']) for x in IM],
    ['Peor año del régimen sin fondo'] + [f"{pct(I[x]['v18']['cob_min_reg'])} en {I[x]['v18']['peor_anio']}" for x in IM] + [f"{pct(I[x]['v19']['cob_min_reg'])} en {I[x]['v19']['peor_anio']}" for x in IM],
    ['Peor año del régimen con fondo'] + [pct(I[x]['v18']['cobf_min_reg']) for x in IM] + [pct(I[x]['v19']['cobf_min_reg']) for x in IM],
    ['Provisión anual del fondo de reposición'] + [usd(I[x]['v18']['fondo_prov']) for x in IM] + [usd(I[x]['v19']['fondo_prov']) for x in IM],
]))
t.append('La cobertura anual baja el año de cada reposición grande de equipos. El fondo de reposición reserva cada año un monto constante desde la primera reposición y paga cada reposición desde ahí. El fondo nunca queda negativo.')

t.append('## Escenarios adversos con plan fijo y con política adaptativa')
t.append('La política adaptativa congela un año todo lo previsto desde un año dado cuando el efectivo externo proyectado con los valores observados supera el tope. Prueba los tres años anteriores al mínimo de la caja y elige el que menos valor pierde por dólar ahorrado.')
for x in IM:
    t.append(f'### Propuesta {x}')
    AD = F['adaptacion'][x]
    t.append(tabla(['Escenario', 'Plan fijo: efectivo', 'Plan fijo: cobertura', 'Adaptativa: efectivo', 'Adaptativa: cobertura', 'Años congelados', 'Efecto en VAN monetario'],
                   [[e['n'], usd(e['fijo']['ext']) + ('' if e['fijo']['cumple'] else ' (supera)'), pct(e['fijo']['cobertura']), usd(e['adapt']['ext']) + ('' if e['adapt']['cumple'] else ' (supera)') if e.get('adapt') else 'sin cambio',
                     pct(e['adapt']['cobertura']) if e.get('adapt') else pct(e['fijo']['cobertura']), ', '.join(str(y) for y in e['adapt']['congelados']) if e.get('adapt') and e['adapt']['congelados'] else 'ninguno',
                     usds(e['efecto']['van_expl']) if e.get('efecto') else ''] for e in AD['escenarios']]))
    if AD['no_cumple']: t.append('Escenarios en que ni la política adaptativa mantiene el tope: ' + '; '.join(AD['no_cumple']) + '. Antes de esas ampliaciones hay que revisar la viabilidad.')
t.append(tabla(['Inversión', 'Condición para avanzar'], [[g['inversion'], g['condicion']] for g in F['disparadores']]))

t.append('## Construcción del galpón')
G = F['guadua']
t.append(G['equipo']['nota'])
t.append(tabla(['Opción', 'Obra por m²', 'Jornales por m²', 'Efectivo por m²', 'Valor económico por m²', 'Efectivo por galpón', 'Valor económico por galpón', 'Disponible'],
               [[o['opcion'], 'USD ' + miles(o['obra_m2'], 2), miles(o['jor_m2'], 3), 'USD ' + miles(o['efectivo_obra_m2'], 2), 'USD ' + miles(o['economico_obra_m2'], 2), usd(o['efectivo_galpon']), usd(o['economico_galpon']), o['disponible']] for o in G['opciones']]))
t.append(tabla(['Plan', 'Propuesta', 'Efectivo externo', 'Valor actual del aporte'], [[c['n'], x, usd(c['ext']), usd(c['van'])] for x in IM for c in F['construccion'][x]]))
t.append('Estrategia: el galpón empieza en 2028 o 2029. Cada sección es de caña guadua si hay cálculo estructural según la norma NEC-SE-GUADÚA, cotización de la caña y prueba de preservado aprobada. Hasta 2030 la caña se compra; desde 2031 sale de la plantación propia. Si falta una condición, la sección se hace convencional: el escenario adverso sin guadua muestra el efecto en cada propuesta.')
t.append('Pendientes: ' + '; '.join(G['pendientes']) + '.')

t.append('## Maíz, rodeo, material vegetal y caña')
MZ = F['maiz']
t.append(MZ['nota'])
t.append(tabla(['Hasta', 'Hectáreas', 'Maíz propio (kg)', 'Parte del maíz usado', 'Jornales', 'Ahorro en efectivo', 'Valor económico'], [[f['hasta'], miles(f['ha'], 1), miles(f['kg']), pct(f['parte']), miles(f['jornales']), usd(f['ahorro_efectivo']), usd(f['valor_economico'])] for f in MZ['frontera']]))
RD = F['rodeo'].get(REC) or next(iter(F['rodeo'].values()), None)
if RD:
    t.append('Rodeo fundador: mismo plan con menos vacas compradas en 2027. La retención y la quesería bajan en la misma proporción; sin compra quedan las dos vaquillonas de la Orden y no hay quesería.')
    t.append(tabla(['Caso', 'Vacas compradas', 'Efectivo externo', 'VAN monetario', 'VAN económico USD 25', 'VAN económico USD 20'], [[c['caso'], 'no aplica' if c['vacas'] is None else miles(c['vacas']), usd(c['ext']), usd(c['van_expl']), usd(c['van_econ_25']), usd(c['van_econ_20'])] for c in RD['casos']]))
V = F['vegetal']
t.append(tabla(['Material', 'Origen'], [[a, b] for a, b in V['origen']]))
K = F['cana']
t.append(F['cana_nota'])
t.append(tabla(['Propuesta', 'Venta de caña por año', 'Parte del aporte', 'Planta de preservado', 'Sin comprador: aporte', 'Sin comprador: cobertura'],
               [[x, usd(K[x]['venta_caña']), pct(K[x]['parte_aporte']), K[x]['planta'] or 'no se construye', usd(K[x]['sin_comprador']['aporte']) if K[x]['sin_comprador'] else 'no aplica', pct(K[x]['sin_comprador']['cobertura']) if K[x]['sin_comprador'] else 'no aplica'] for x in IM]))

t.append('## Inconsistencias heredadas')
t.append(tabla(['Inconsistencia', 'Dónde', 'Hallazgo', 'Resolución', 'Estado'], [[x['n'], x['donde'], x['hallazgo'], x['resolucion'], x['estado']] for x in F['inconsistencias']]))

t.append('## Calidad de la búsqueda')
B = F['busqueda']
t.append(tabla(['Restricción', 'Versión 18', 'Versión 19', 'Efecto'], [[r['n'], r['antes'], r['ahora'], r['efecto']] for r in B['restricciones']]))
t.append(tabla(['Corrida del optimizador', 'Brecha', 'Cobertura', 'VAN económico USD 25', 'Efectivo externo'], [[o['n'], pct(o['brecha']), pct(o['cob']), usd(o['van_econ_25']), usd(o['ext'])] for o in B['optimizador']]))
for l in B['limites']: t.append('- ' + l)

t.append('## Matriz de decisiones')
MD = R['decisiones']
for k, n in (('obligatorias', 'Restricciones obligatorias'), ('aprobadas', 'Decisiones aprobadas'), ('pendientes', 'Supuestos pendientes')):
    t.append(f'### {n}')
    t.append(tabla(['Decisión', 'Contenido', 'Origen o certidumbre'], [[a, b, c] for a, b, c in MD[k]]))

t.append('## Limitaciones')
t.append(LIM)
t.append('# Anexo: documento consolidado de la versión 18')
prev = PREV.split('\n')
prev = ['#' + l if l.startswith('#') else l for l in prev]
t.append('\n'.join(prev))
open(SAL, 'w', encoding='utf-8').write('\n\n'.join(t) + '\n')
print('escrito', SAL)
