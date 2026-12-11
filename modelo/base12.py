# -*- coding: utf-8 -*-
"""Base única de parámetros de la versión 12. Inventaría todos los valores que usa el modelo en el escenario central, los clasifica,
mide su influencia (cambio del aporte anual del plan de referencia ante +10 %) y escribe params12.json y params12.csv.
El modelo puede leer cambios desde la base con aplicar_base()."""
import sys, json, csv, copy
import numpy as np
plan_n = sys.argv[1] if len(sys.argv) > 1 else 'X_inf'; sys.argv = ['x']
import v12
from v12 import *
r = json.load(open('/home/claude/v12/r/%s.json' % plan_n)); sp = r['spec']; pl = r['plan']
def esc(): escenario12(sp.get('tec', 'cen'), sp.get('precio', 'loc'), sp.get('canal', 'local'), **sp.get('esc', {}))
esc(); base = float(np.mean(simular(pl, detalle=True)['R']['aporte'][15:25])); hoy = '2026-12-11'
old = {x['id']: x for x in json.load(open('/home/claude/v11/params11.json'))['heredados']}
REG = []
def tipo(a, k):
    if k in ('mes', 'ramp', 'mult'): return 'Supuesto de programación'
    if k == 'land': return 'Restricción territorial'
    if k in ('cost', 'inv', 'repo'): return 'Parámetro económico'
    if k in ('jor', 'invj', 'agua', 'maiz', 'out', 'vida', 'fert', 'N'): return 'Parámetro técnico'
    return 'Supuesto de programación'
def delta(setter, restore):
    setter(); v = float(np.mean(simular(pl, detalle=True)['R']['aporte'][15:25])); restore(); return v - base
def reg(id_, grupo, concepto, unidad, valor, clase, fuente, tipo_, dep='', aplic='Escenario central', dlt=None, estado='Heredado sin revisar'):
    REG.append(dict(id=id_, grupo=grupo, concepto=concepto, unidad=unidad, valor=valor, clase=clase, fuente=fuente, fecha=hoy, tipo=tipo_, aplicabilidad=aplic, dependencias=dep, estado=estado,
                    influencia_usd=None if dlt is None else round(dlt), material=None if dlt is None else bool(abs(dlt) >= 0.01*abs(base))))
REV = {'POC': 'Revisado en v12', 'POB': 'Revisado en v12', 'CEC': 'Revisado en v12', 'CEE': 'Revisado en v12', 'CEB': 'Revisado en v12', 'PD': 'Nuevo en v12', 'LEC': 'Nuevo en v12', 'POX': 'Nuevo en v12', 'CEX': 'Nuevo en v12', 'PV': 'Revisado en v11', 'TIL': 'Revisado en v11', 'FLE': 'Nuevo en v11', 'GAB': 'Nuevo en v11'}
for a in AK:
    for k, v in A[a].items():
        if k in ('n', 'u'): continue
        id_ = f'act.{a}.{k}'; o = old.get(id_, {}); cl = o.get('clase', 'G'); fte = o.get('fuente', 'Modelo v12')
        if isinstance(v, (int, float, np.floating)) and not isinstance(v, bool):
            v0 = float(v); d = delta(lambda: A[a].__setitem__(k, v0*1.1), lambda: A[a].__setitem__(k, v0)) if (v0 != 0 and a in r['L']) else 0.0
            reg(id_, 'Actividad', f"{A[a].get('n', a)}: {k}", str(A[a].get('u', '')), round(v0, 6), cl, fte, tipo(a, k), dlt=d, estado=REV.get(a, 'Heredado sin revisar'))
        elif isinstance(v, dict):
            for p, q in v.items():
                q0 = float(q); d = delta(lambda: v.__setitem__(p, q0*1.1), lambda: v.__setitem__(p, q0)) if (q0 != 0 and a in r['L']) else 0.0
                reg(f'{id_}.{p}', 'Actividad', f"{A[a].get('n', a)}: producto {p} por unidad", str(PROD[p]['u']) if p in PROD else '', round(q0, 6), cl, fte, 'Parámetro técnico', dlt=d, estado=REV.get(a, 'Heredado sin revisar'))
        else:
            reg(id_, 'Actividad', f"{A[a].get('n', a)}: {k}", '', json.dumps(np.round(np.array(v, dtype=float), 4).tolist() if isinstance(v, (np.ndarray, list)) and not isinstance(v[0] if len(v) else 0, str) else list(v)) if not isinstance(v, str) else v, cl, fte, tipo(a, k), estado=REV.get(a, 'Heredado sin revisar'))
for p in PK:
    for k, v in PROD[p].items():
        if k in ('n', 'u'): continue
        id_ = f'prod.{p}.{k}'; o = old.get(id_, {})
        if k == 's1':
            q0 = v[1]; d = delta(lambda: PROD[p].__setitem__('s1', (v[0], q0*1.1)), lambda: PROD[p].__setitem__('s1', v)) if q0 else 0.0
            reg(id_ + '.precio', 'Producto', f"{PROD[p]['n']}: precio de venta directa", f"USD por {PROD[p]['u']}", round(float(q0), 4), 'E' if p in ('pollo', 'cerdo', 'chac', 'queso', 'tilapia') else o.get('clase', 'G'), o.get('fuente', 'Modelo'), 'Parámetro comercial', dlt=d, estado='Revisado en v12' if p in ('pollo', 'cerdo', 'chac') else 'Heredado sin revisar')
        elif isinstance(v, (int, float)) and v is not None:
            v0 = float(v); d = delta(lambda: PROD[p].__setitem__(k, v0*1.1), lambda: PROD[p].__setitem__(k, v0)) if v0 else 0.0
            reg(id_, 'Producto', f"{PROD[p]['n']}: {dict(dem='consumo propio por persona', pa='valor del autoconsumo', s2='precio mayorista', q='venta por cada 1.000 consumidores').get(k, k)}", str(PROD[p]['u']), round(v0, 4), o.get('clase', 'G'), o.get('fuente', 'Modelo'), 'Parámetro comercial', dlt=d)
for k, v in G.items():
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        v0 = float(v); d = delta(lambda: G.__setitem__(k, v0*1.1), lambda: G.__setitem__(k, v0)) if (v0 and abs(v0) < 1e11) else 0.0
        t = 'Decisión aprobada' if k in ('gpp', 'ptope', 'pcrec', 'pers0', 'sunk_pers', 'obra_pers') else ('Conversión o constante' if k in ('jor_anio', 'pres') else 'Parámetro económico' if k in ('jornal', 'tasa', 'estructura', 'p_maiz_c', 'p_maiz_v', 'p_N', 'canasta', 'adm_jornal', 'coord_costo') else 'Supuesto de programación')
        reg(f'gen.{k}', 'General', k, '', round(v0, 6), old.get(f'gen.{k}', {}).get('clase', 'G'), old.get(f'gen.{k}', {}).get('fuente', 'Modelo v12'), t, dlt=d, estado='Revisado en v12' if k.startswith('adm') or k == 'coord_umbral' else 'Heredado sin revisar')
for k in FK:
    v0 = FIX[k]['c']; d = delta(lambda: FIX[k].__setitem__('c', v0*1.1), lambda: FIX[k].__setitem__('c', v0)) if pl['fix'].get(k) is not None else 0.0
    reg(f'fix.{k}.c', 'Inversión fija', FIX[k].get('n', k), 'USD', round(float(v0), 2), old.get(f'fix.{k}', {}).get('clase', 'G'), old.get(f'fix.{k}', {}).get('fuente', 'Modelo'), 'Parámetro económico', dep=', '.join(FIX[k]['req']), dlt=d)
for k in WK:
    for q in ('c', 'm3mes'):
        reg(f'agua.{k}.{q}', 'Agua', f"{k}: {'costo' if q == 'c' else 'm³ por mes'}", 'USD' if q == 'c' else 'm³', float(WAT[k][q]), 'E' if q == 'c' else 'G', 'Relevado por la Orden (pozo USD 10.000)' if q == 'c' else 'Hipótesis hasta la prueba de bombeo', 'Parámetro económico' if q == 'c' else 'Parámetro técnico')
for k, v in LAND.items(): reg(f'tierra.{k}', 'Tierra', f'Superficie disponible de la clase {k}', 'ha', float(v), 'D', 'Levantamiento de 1 m, FinnApp y zonificación v5', 'Restricción territorial')
for a, v in UB.items(): reg(f'tope.{a}', 'Tope', f"Tope de {A[a].get('n', a) if a in A else a}", str(A[a].get('u', '')) if a in A else '', float(v), 'G', 'Supuesto de programación', 'Supuesto de programación')
def plano(pref, d, grupo, clase='G', fuente='Versión 12', t='Parámetro económico'):
    for k, v in d.items():
        if isinstance(v, dict): plano(f'{pref}.{k}', v, grupo, clase, fuente, t)
        else: reg(f'{pref}.{k}', grupo, k, '', v if not isinstance(v, tuple) else json.dumps(v), clase, fuente, t, estado='Nuevo en v12')
plano('v12', P12, 'Versión 12'); [reg(f'v11.{k}', 'Versión 11', k, '', v, 'G', 'Versión 11', 'Parámetro económico', estado='Revisado en v11') for k, v in P11.items()]
for d, v in REQ.items(): reg(f'dieta.req.{d}', 'Nutrición', f'Requerimiento {d}: especie, EM, proteína, lisina digestible, calcio, fibra máx., polvillo máx., aceite máx., núcleo', '', json.dumps(v), 'D', 'Especificaciones de genética comercial (Ross y Cobb 2022) y tablas generales', 'Parámetro técnico', estado='Nuevo en v12')
for d, v in PRES.items(): reg(f'dieta.pres.{d}', 'Nutrición', f'Presupuesto de alimento {d}', 'kg', json.dumps(v, default=float), 'D', 'Presupuesto por etapas', 'Parámetro técnico', estado='Nuevo en v12')
for k, v in dict(LBK=v9.LBK, QQ100=v10.QQ100, tasa=0.10, anios=S6.NY, decisiones=S6.ND).items(): reg(f'const.{k}', 'Constante', k, '', v, 'A', 'Definición', 'Conversión o constante', estado='Revisado en v12')
json.dump(dict(version=12, fecha=hoy, plan_referencia=plan_n, aporte_referencia=base, registros=REG), open('/home/claude/v12/params12.json', 'w'), indent=1, ensure_ascii=False, default=float)
with open('/home/claude/v12/params12.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(REG[0].keys())); w.writeheader(); [w.writerow(x) for x in REG]
import collections
print(len(REG), 'registros;', collections.Counter(x['tipo'] for x in REG).most_common(), '| materiales', sum(1 for x in REG if x['material']), '| sin revisar', sum(1 for x in REG if x['estado'] == 'Heredado sin revisar'), 'de ellos materiales', sum(1 for x in REG if x['estado'] == 'Heredado sin revisar' and x['material']))
for x in sorted([x for x in REG if x['influencia_usd']], key=lambda x: -abs(x['influencia_usd']))[:28]: print(' ', x['id'].ljust(30), str(x['valor'])[:12].ljust(12), x['clase'], str(x['influencia_usd']).rjust(8), x['estado'])
