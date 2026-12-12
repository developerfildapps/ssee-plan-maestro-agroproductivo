# -*- coding: utf-8 -*-
"""Versión 19 (copia de fijo18.py que aplica los parámetros G de la corrida, como la construcción progresiva). Versión 18: valúa un plan fijo de la reoptimización integral (con su estructura comercial) bajo otro escenario,
otra estructura comercial o con decisiones de otro plan. Uso: python3 fijo18.py '<spec json>' <dir salida>
spec: nombre, plan (json de run18), avi, esc (opciones de escenario13), c17 (cambios en comercial17.P), p18,
locales (dict localidad -> año, reemplaza los locales del plan), camiones (lista de años de compra), sin_estructura (bool),
swap ({grupo: {b: [...], fix: [...], de: json}}), demora ({actividad: años})."""
import sys, json, copy, os
spec = json.loads(sys.argv[1]); OUT = sys.argv[2]; sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import v13
from v13 import *
import comercial17 as C17, com18
import numpy as np
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5), guad_eq30=dict(J, equipo_m2=30.0, canas_lote=KC))
src = json.load(open(spec['plan'])); base_spec = src.get('spec', {})
avi = dict(AVI[spec.get('avi', base_spec.get('avi', 'conv'))])
if spec.get('f_obra'): avi['obra_m2'] *= spec['f_obra']; avi['equipo_m2'] *= spec['f_obra']
esc = dict(base_spec.get('esc', {})); esc.update(spec.get('esc', {})); esc['comercial'] = True
escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=avi, **esc)
com18.P18.update(base_spec.get('p18', {})); com18.P18.update(spec.get('p18', {}))
C17.P.update(spec.get('c17', {})); C17.P['estructura'] = None
g_ = dict(base_spec.get('g', {})); g_.update(spec.get('g', {}))
if spec.get('avi') == 'guad': g_.pop('poc_mixto', None); g_['cana_previa_comprada'] = True
if spec.get('avi') == 'conv': g_.pop('poc_mixto', None)
for k_, v_ in g_.items(): G[k_] = v_
pl = copy.deepcopy(src['plan'])
for k, v in spec.get('swap', {}).items():                    # reemplazo controlado de decisiones (análisis causal)
    o = json.load(open(v['de']))['plan']
    for a in v.get('b', []): pl['b'][a] = list(o['b'].get(a, [0.0]*ND))
    for f in v.get('fix', []): pl['fix'][f] = o['fix'].get(f)
    for w in v.get('wat', []): pl['wat'][w] = o['wat'].get(w)
    if v.get('com'): pl['com'] = copy.deepcopy(o['com'])
for a, n in spec.get('demora', {}).items():
    if a in pl['b']:
        v = list(pl['b'][a]); w = ([0.0]*n + v)[:len(v)]; w[-1] += sum(v) - sum(w); pl['b'][a] = w
for a in S.AK: pl['b'].setdefault(a, [0.0]*ND)
for a in list(pl['b']):
    if a not in S.AK: pl['b'].pop(a)
    else: pl['b'][a] = (list(pl['b'][a]) + [0.0]*ND)[:ND]
for k in S.FK: pl['fix'].setdefault(k, None)
for k in list(pl['fix']):
    if k not in S.FK: pl['fix'].pop(k)
for k in S.WK: pl['wat'].setdefault(k, None)
if spec.get('locales') is not None: pl['com']['locales'] = dict(spec['locales'])
if spec.get('camiones') is not None: pl['com']['camiones'] = list(spec['camiones'])
if spec.get('srv_fijo') is not None: pl['com']['srv_fijo'] = dict(spec['srv_fijo'])
if spec.get('sin_estructura'): pl.pop('com', None)
if spec.get('f_orden'): G['sunk_frac'] = G.get('sunk_frac', 1.0) * spec['f_orden']
if spec.get('cerrar_agua', False): pl = cerrar_agua(pl)
r = medir13(pl); r['plan'] = pl; r['milp'] = src.get('milp'); r.update(nombre=spec['nombre'], spec=spec)
json.dump(r, open('%s/%s.json' % (OUT, spec['nombre']), 'w'), default=float)
print(spec['nombre'], 'ap', round(r['aporte']), 'cj', round(r['caja']), 'ext', round(r['ext']), 'm', r['mes_ext'], 'van', round(r['van']), 'a60', r['anio60'], 'mad', r['madura'], flush=True)
