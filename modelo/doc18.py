"""Documento consolidado de la versión 18 (reoptimización del 12/12/2026) generado desde public/data/proyecto.json.
El documento consolidado de la versión comercial del 11/12/2026 se conserva completo como anexo de historial.
Uso: python3 doc18.py <proyecto.json> <limitaciones.md> <documento anterior.md> <salida.md>
"""
import json
import sys

D = json.load(open(sys.argv[1], encoding='utf-8'))
LIM = open(sys.argv[2], encoding='utf-8').read().split('\n', 2)[2].strip()
PREV = open(sys.argv[3], encoding='utf-8').read()
SAL = sys.argv[4]
R = D['reopt']; REC = R['recomendada']; IM = ['A', 'B', 'C']; M = R['metricas']


def miles(v, d=0):
    s = f'{v:,.{d}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def usd(v):
    if v is None: return 'no disponible'
    return ('−' if round(v) < 0 else '') + 'USD ' + miles(abs(round(v)))


def usds(v):
    return ('+' if v >= 0 else '−') + 'USD ' + miles(abs(round(v)))


def pct(v):
    return 'no definida' if v is None else miles(v * 100, 1) + ' %'


def anio(v):
    return str(v) if v else 'ningún año del horizonte'


def tabla(cab, filas):
    t = ['| ' + ' | '.join(cab) + ' |', '| ' + ' | '.join(['---'] * len(cab)) + ' |']
    t += ['| ' + ' | '.join(str(c) for c in f) + ' |' for f in filas]
    return '\n'.join(t)


def v(f, x):
    t, y = f['t'], f['v'][x]
    if y is None: return 'no llega' if t == 'anio' else 'no aplica'
    return usd(y) if t == 'usd' else pct(y) if t == 'pct' else str(y) if t in ('anio', 'txt') else miles(y, 1) if t == 'n1' else miles(y)


m = M[REC]; K = R['conciliacion']; A = R['auditoria']['C']
t = []
t.append('# Plan Maestro Agroproductivo · versión 18, documento consolidado')
t.append(f"Seminario de Pedro Pablo Gómez · Orden de San Elías · Manabí, Ecuador. Fecha: {D['meta']['fecha'][8:10]}/{D['meta']['fecha'][5:7]}/{D['meta']['fecha'][:4]}. Las cifras son proyecciones del modelo del proyecto y no resultados obtenidos.")
t.append('## Resumen ejecutivo')
t.append(f"La versión comercial del 11/12/2026 dejaba un aporte de régimen de {usd(A['met_despues']['aporte'])} por año, pedía {usd(A['met_despues']['ext'])} de efectivo externo y tenía un VAN del aporte de {usd(A['met_despues']['van'])}. "
         "La reoptimización decidió en un mismo problema la escala de cada actividad, el calendario de obras, la red comercial y el financiamiento, con los mismos precios, costos y reglas comerciales.")
t.append(f"Las tres propuestas respetan su tope sobre la caja mensual. La propuesta recomendada es la {REC}: necesita {usd(m['ext'])} como máximo, en {m['mes_txt']}, aporta {usd(m['aporte'])} por año en régimen "
         f"({pct(m['cobertura'])} del gasto de {usd(m['gasto'])}) y transfiere al seminario desde {anio(m['primer_aporte'])}. El VAN de la explotación a 10 % es {usd(m['van_explotacion'])} y la TIR {pct(m['tir'])}.")
t.append(tabla(['Indicador'] + [f'{x} · tope {usd(R["tope"][x])}' for x in IM], [[f['n']] + [v(f, x) for x in IM] for f in R['comparacion']]))
t.append('El ahorro alimentario es comida propia valuada a precio de compra. No es efectivo y no se transfiere. El valor económico con el trabajo de la Orden a USD 25 el jornal mide la rentabilidad con ese trabajo pagado a precio de mercado.')

t.append('## Cumplimiento del tope de efectivo externo')
t.append('El efectivo externo es el máximo déficit de la caja mensual acumulada de 2027 a 2046, con inversiones, animales, capital de trabajo, costos previos a las ventas, reposiciones y personal comercial. '
         'Las inyecciones externas siguen la política de transferencias: el seminario no recibe transferencias hasta pasar el mínimo de la caja acumulada; desde entonces, cada diciembre recibe lo que excede una reserva de dos meses de egresos y lo que hará falta para los saldos negativos que todavía vengan.')
t.append(tabla(['Propuesta', 'Tope', 'Máximo déficit', 'Mes', 'Inyecciones externas', 'Holgura', 'Cumple'],
               [[x, usd(R['tope'][x]), usd(c['ext']), c['mes_txt'], usd(c['aportes_externos']), usd(c['holgura']), 'sí' if c['cumple'] else 'no'] for x, c in R['cumplimiento'].items()]))

t.append('## Qué cambió frente a la versión comercial')
t.append(K['nota'])
t.append(tabla(['Término de régimen', 'Versión comercial', f'Propuesta {REC}', 'Diferencia'], [[x['n'], usd(x['antes']), usd(x['despues']), usds(x['dif'])] for x in K['terminos']]))
t.append(tabla(['Ventas por grupo, 2042 a 2046', 'Versión comercial', f'Propuesta {REC}', 'Diferencia'], [[D['grupos_n'].get(x['g'], x['g']), usd(x['antes']), usd(x['despues']), usds(x['dif'])] for x in K['ventas_grupo']]))
P_ = K['parametros']
t.append(f"Controles de parámetros entre las dos versiones: precios por producto {'iguales' if P_['precios_iguales'] else 'distintos'} en {P_['n_precios']} productos; costos unitarios y jornales {'iguales' if P_['unidades_iguales'] else 'distintos'} en {P_['n_unidades']} actividades; "
         f"jornal, imprevistos, precio del maíz y estructura {'iguales' if P_['generales_iguales'] else 'distintos'}; matriz de precios por canal {'igual' if P_['matriz_canales_igual'] else 'distinta'}.")

t.append('## Auditoría del deterioro de la versión comercial')
t.append(f"La recomendada de la versión comercial pasó de {usd(A['met_antes']['aporte'])} a {usd(A['met_despues']['aporte'])} de aporte, de {usd(A['met_antes']['ext'])} a {usd(A['met_despues']['ext'])} de efectivo externo y de {usd(A['met_antes']['van'])} a {usd(A['met_despues']['van'])} de VAN.")
t.append(tabla(['Componente de la caída del aporte de régimen', 'Efecto'], [[n, usds(x)] for n, x in A['descomposicion']] + [['Total', usds(A['descomposicion_total'])]]))
t.append(f"El precio neto del pollo bajó de USD {miles(A['pollo']['precio_antes'], 2)} a USD {miles(A['pollo']['precio_despues'], 2)} por kg al pasar parte del volumen a comercios, instituciones y mayoristas. {A['conciliaciones']['canales_vs_facturacion']['explicacion']}")

t.append('## Crecimiento de cada propuesta')
for x in IM:
    C = R['crecimiento'][x]
    t.append(f"### Propuesta {x}")
    t.append(f"Vacas: {miles(C['vacas_fundacion'][0])} de fundación en 2027 y {miles(C['vacas_propias'][19])} criadas en el predio en 2046. Cerdas: {miles(C['compras_cerdas'], 1)} de genética inicial compradas en total y {miles(C['madres_propias'][19], 1)} retenidas del plantel en 2046. "
             f"Galpón avícola: {miles(C['galpon_m2'][0])} m² en 2027 y {miles(C['galpon_m2'][19])} m² en 2046. Locales propios en 2046: {C['locales'][19]}. Maíz comprado en régimen: {miles(M[x]['maiz_comprado'] / 1000)} t por año.")
    t.append(tabla(['Año', 'Vacas', 'Cerdas', 'Pollitos', 'Galpón m²', 'Guadua ha', 'Locales', 'Clientes'],
                   [[y, miles(C['vacas'][k]), miles(C['madres'][k], 1), miles(C['pollitos'][k]), miles(C['galpon_m2'][k]), miles(C['guadua_ha'][k], 2), C['locales'][k], C['clientes'][k]] for k, y in enumerate(C['anios']) if k in (0, 1, 2, 3, 5, 8, 10, 15, 19)]))

t.append(f'## Aporte de cada actividad en la propuesta {REC}')
t.append('Régimen de 2042 a 2051. El costo comercial de cada actividad aplica la tasa de costo de cada canal a lo que la actividad vende por ese canal.')
t.append(tabla(['Actividad', 'Inversión 20 años', 'Facturación', 'Ahorro', 'Costo directo', 'Costo comercial', 'Aporte neto', 'Plena', 'Jornales', 'Riesgo comercial'],
               [[a['g'], usd(a['inversion']), usd(a['facturacion']), usd(a['ahorro']), usd(a['costo_directo']), usd(a['costo_comercial']), usd(a['aporte']), a['pleno'] or 'no aplica', miles(a['jornales'] or 0), a['riesgo']] for a in R['actividades'][REC]]))

t.append('## Valor de cada tramo de capital')
t.append(tabla(['Tramo', 'Efectivo externo adicional', 'Aporte de régimen', 'VAN de la explotación', 'VA de transferencias', 'VA del aporte por dólar', 'Año 60 %'],
               [[f"{x['de']} → {x['a']}", usds(x['capital']), usds(x['aporte']), usds(x['van_explotacion']), usds(x['van_transf']), 'no aplica' if x['van_por_dolar'] is None else miles(x['van_por_dolar'], 2), f"{x['a60'][0] or 'no llega'} → {x['a60'][1] or 'no llega'}"] for x in R['marginal']]))

t.append(f'## Robustez de la propuesta {REC}')
E = R['equilibrio'][REC]
fx = lambda z: 'fuera del rango probado' if z is None else pct(z - 1)
t.append(f"Margen bajo el tope: {usd(E['margen_tope'])}. Cambio de precios de venta que agota el tope: {fx(E['precio_tope'])}. Que lleva el VAN de la explotación a cero: {fx(E['precio_van0'])}. Que deja la ganancia monetaria en cero: {fx(E['precio_caja0'])}. Que baja el aporte del 60 % del gasto: {fx(E['precio_60'])}.")
t.append(tabla(['Escenario', 'Efectivo externo', 'Dentro del tope', 'Aporte', 'VAN explotación', 'Año 60 %'],
               [[f['n'], usd(f['ext']), 'sí' if f['cumple_tope'] else 'no', usd(f['aporte']), usd(f['van_explotacion']), f['anio60'] or 'no llega'] for f in R['robustez'][REC]]))

t.append('## Matriz de decisiones')
MZ = R['decisiones']
for k, n in (('obligatorias', 'Restricciones obligatorias'), ('aprobadas', 'Decisiones técnicas aprobadas'), ('verificadas', 'Hipótesis verificadas'), ('pendientes', 'Hipótesis pendientes'), ('modificables', 'Decisiones modificables'), ('descartadas', 'Alternativas descartadas')):
    t.append(f'### {n}')
    t.append(tabla(['Decisión', 'Detalle', 'Origen'][:max(len(x) for x in MZ[k])], [list(x) for x in MZ[k]]))

t.append('## Validaciones pendientes')
t.append(tabla(['Código', 'Validación', 'Plazo', 'Condiciona'], [[x['id'], x['n'], x['cuando'], x['condiciona']] for x in D['validaciones']]))
t.append('## Limitaciones')
t.append(LIM.replace('## ', '### '))
t.append('## Anexo: documento consolidado de la versión comercial del 11/12/2026')
t.append('Se conserva sin cambios como historial. Sus cifras corresponden a las implementaciones de esa versión.')
t.append('\n'.join(('##' + l) if l.startswith('#') else l for l in PREV.split('\n')))
open(SAL, 'w', encoding='utf-8').write('\n\n'.join(t) + '\n')
print('guardado', SAL)
