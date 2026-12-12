# -*- coding: utf-8 -*-
"""Política adaptativa (versión 19): bajo un escenario adverso, congela un año todo lo previsto desde un año dado mientras el efectivo
externo supere el tope de la propuesta. En cada paso prueba los tres años anteriores al mínimo de la caja y elige el que menos valor actual
del aporte pierde por dólar de efectivo que ahorra. Uso: python3 adapta19.py <resultado.json> <salida.json> <stress json>
Cabecera copiada de metricas19 (versión 19: agrega VAN económico a USD 20, valor residual, jornal de equilibrio, cobertura sostenida,
trabajo por actividad y por mes, animales comprados y propios). Versión 18: vuelve a simular el plan y calcula caja mensual, política de transferencias,
VAN y TIR de la explotación, valor actual de las transferencias, rentabilidad económica, capital de trabajo, compras externas.
Uso: python3 metricas18.py <resultado.json> <salida.json> [stress json]"""
import sys, json, os, copy
f_in, f_out = sys.argv[1], sys.argv[2]; stress = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
sys.argv = ['x']; os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import numpy as np
import v13
from v13 import *
import comercial17 as C17, com18

RES_ = json.load(open(f_in)); spec = RES_['spec']; pl = copy.deepcopy(RES_['plan'])
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']; KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
avi = dict(AVI[spec.get('avi', 'conv')])
if stress.get('f_obra'): avi['obra_m2'] *= stress['f_obra']; avi['equipo_m2'] *= stress['f_obra']
esc = dict(spec.get('esc', {})); esc['comercial'] = True
for k in ('f_precio', 'f_costo', 'f_dem', 'f_agua', 'f_part', 'cana'):
    if k in stress: esc[k] = stress[k]
escenario13(stress.get('tec', spec.get('tec', 'cen')), stress.get('precio', spec.get('precio', 'loc')), avi=avi, **esc)
for k, v in spec.get('ub', {}).items(): UB[k] = v
com18.P18.update(spec.get('p18', {})); C17.P.update(spec.get('c17', {})); C17.P['estructura'] = None
if 'fund' in spec:
    import v8; v8.FUND = spec['fund']
for k, v in spec.get('g', {}).items(): G[k] = v
if stress.get('sin_guadua'):                                      # versión 19: la guadua no cumple sus condiciones y todo el galpón se hace convencional
    G.pop('poc_mixto', None); G.pop('cana_previa_comprada', None)
for k, v in spec.get('p13', {}).items(): P13[k] = v
if stress.get('incobrable'): C17.P['incobrable'] = {k: v * stress['incobrable'] for k, v in C17.P['incobrable'].items()}
if stress.get('rampa_lenta'):
    C17.P['rampa'] = dict(C17.P['rampa'], MIN=[0.2, 0.4, 0.6, 0.8, 1.0], INS=[0.2, 0.4, 0.6, 0.8, 1.0], LOC=[0.4, 0.6, 0.8, 1.0], MAY=[0.4, 0.7, 1.0])
if stress.get('f_orden'): G['sunk_frac'] = G.get('sunk_frac', 1.0) * stress['f_orden']; G['obra_frac'] = G.get('obra_frac', 1.0) * stress['f_orden']
if stress.get('f_rinde'):
    for a in S.AK:
        if A[a]['out']: A[a]['out'] = {p: (v * stress['f_rinde'] if v > 0 else v) for p, v in A[a]['out'].items()}
def demorar(acts, n):
    for a in acts:
        if a in pl['b']:
            v = list(pl['b'][a]); pl['b'][a] = ([0.0]*n + v)[:len(v)]
            pl['b'][a][-1] += sum(v) - sum(pl['b'][a])
if stress.get('demora_cerdos'): demorar(('CEK',), stress['demora_cerdos']); pl['fix']['SIT2'] = None if pl['fix'].get('SIT2') is None else min(ND-1, pl['fix']['SIT2'] + stress['demora_cerdos'])
if stress.get('demora_repro'): demorar(('VABr', 'VAKr', 'VASr', 'VAFr'), stress['demora_repro'])
for a_, n_ in (stress.get('demora') or {}).items(): demorar((a_,), n_)
for k_, n_ in (stress.get('demora_fix') or {}).items():
    if pl['fix'].get(k_) is not None: pl['fix'][k_] = min(ND-1, pl['fix'][k_] + n_)
    if pl['wat'].get(k_) is not None: pl['wat'][k_] = min(ND-1, pl['wat'][k_] + n_)
if stress.get('demora_locales'):
    pl['com']['locales'] = {l: min(ND-1, y + stress['demora_locales']) for l, y in pl['com']['locales'].items()}
if stress.get('demora_vegetal'): demorar(('GUR', 'GUL', 'GUB', 'FRU', 'CAF', 'CAC'), stress['demora_vegetal'])


TOPE = float(spec['tope']); T0 = __import__('time').time()
def congela(pl, Y):
    pl = copy.deepcopy(pl)
    for a, v in pl['b'].items():
        w = list(v[:Y]) + [0.0] + list(v[Y:-1]); w[-1] += v[-1] if len(v) > Y else 0.0; pl['b'][a] = w
    for k, y in list(pl['fix'].items()):
        if y is not None and y >= Y: pl['fix'][k] = min(ND - 1, y + 1)
    for k, y in list((pl.get('wat') or {}).items()):
        if y is not None and y >= Y: pl['wat'][k] = min(ND - 1, y + 1)
    c = pl['com']
    c['locales'] = {l: (min(ND - 1, y + 1) if y >= Y else y) for l, y in (c.get('locales') or {}).items()}
    if c.get('camiones'): c['camiones'] = [min(ND - 1, y + 1) if y >= Y else y for y in c['camiones']]
    if c.get('srv_fijo'): c['srv_fijo'] = {l: (min(ND - 1, y + 1) if y >= Y else y) for l, y in c['srv_fijo'].items()}
    if c.get('cerdas_compradas'):
        v = list(c['cerdas_compradas']); c['cerdas_compradas'] = v[:Y] + [0.0] + v[Y:-1]; c['cerdas_compradas'][-1] += v[-1]
    return pl
def ev(p):
    try: return medir13(p)
    except Exception as e: return None
r = ev(pl); base_pr = len(r['pruebas']); base_ag = r['agua13'].get('faltante_anual', 0); pasos = []
print('fijo', round(r['ext']), round(r['van']), r['mes_ext'], flush=True)
ext_fijo = r['ext']
while r['ext'] > TOPE + 1.0 and len(pasos) < 12:
    ym = (r['mes_ext'] - 1) // 12; best = None
    for Y in range(max(1, ym - 2), min(ND - 1, ym) + 1):
        p2 = congela(pl, Y); r2 = ev(p2)
        if r2 is None or len(r2['pruebas']) > base_pr or r2['agua13'].get('faltante_anual', 0) > base_ag + 1e-6 or r2['ext'] >= r['ext'] - 100: continue
        sc = (r['van'] - r2['van']) / (r['ext'] - r2['ext'])
        if best is None or sc < best[0]: best = (sc, Y, r2, p2)
    if best is None: break
    _, Y, r, pl = best; pasos.append(dict(anio=2027 + Y, ext=round(r['ext']), van=round(r['van']), mes=r['mes_ext']))
    print('congela', 2027 + Y, round(r['ext']), round(r['van']), r['mes_ext'], round(__import__('time').time() - T0), flush=True)
out = dict(RES_, plan=pl, nombre=RES_.get('nombre', '') + '_adapt', adapt=dict(pasos=pasos, ext_fijo=ext_fijo, cumple=bool(r['ext'] <= TOPE + 1.0), stress=stress))
for k in ('Ly', 'R'): out.pop(k, None)
json.dump(out, open(f_out, 'w'), default=float)
print('FIN', round(r['ext']), 'cumple' if r['ext'] <= TOPE + 1.0 else 'NO CUMPLE', len(pasos), flush=True)
