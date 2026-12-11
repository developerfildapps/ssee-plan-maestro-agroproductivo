# -*- coding: utf-8 -*-
"""Pruebas de regresión de la versión 13. Conserva las anteriores y agrega la de producción propia."""
import sys, json, glob, subprocess, os
ok_all = True
def ok(n, c, d=''):
    global ok_all; ok_all &= bool(c); print(('OK    ' if c else 'FALLA ') + n + (' · ' + str(d) if d != '' else ''))
p = subprocess.run([sys.executable, 'rep11.py'], capture_output=True, text=True, env=dict(os.environ, SSEE_ND='10'), cwd='/home/claude/v6')
ok('reproducción de los seis controles de la versión 11', 'REPRODUCE True' in p.stdout, (p.stdout.strip().splitlines() or [''])[-1][:60])
sys.argv = ['x']
import numpy as np
import v13
from v13 import *
ok('la compra de producto terminado no está entre las decisiones', not any(a in S.AK or a in A for a in REVENTA), list(REVENTA))
escenario13()
ok('ninguna actividad produce carne, leche, caña o maní sin proceso propio', all(not (A[a]['land'][0] is None and any(v > 0 for k, v in A[a]['out'].items() if k in ('pollo', 'cerdo', 'leche', 'cana', 'manic', 'tilapia')) and a not in ('GAP',)) for a in S.AK), [a for a in S.AK if A[a]['land'][0] is None and any(v > 0 for k, v in A[a]['out'].items() if k in ('pollo', 'cerdo', 'leche', 'cana', 'manic', 'tilapia'))])
ok('el maní procesado consume maní propio', A['MAN']['out'].get('manic', 0) < 0)
f1 = {(a, k): str(A[a][k]) for a in A for k in ('cost', 'inv', 'jor', 'agua', 'land')}; escenario13(tec='con', precio='ref', f_precio=0.85, f_costo=1.1, cerdo_com=False, til=0.25); escenario13()
f2 = {(a, k): str(A[a][k]) for a in A for k in ('cost', 'inv', 'jor', 'agua', 'land')}
ok('sin contaminación entre escenarios', f1 == f2, [k for k in f1 if f1[k] != f2.get(k)][:4])
n = 0; mal = []; noprop = []; agua = []; caja = 0.0
for f in sorted(glob.glob('/home/claude/v13/r/*.json')):
    r = json.load(open(f))
    if r.get('noviable'): continue
    n += 1; opt = not r['spec'].get('plan')
    if opt and r['pruebas']: mal.append((r['nombre'], r['pruebas'][:2]))
    if opt and not r.get('propia'): noprop.append(r['nombre'])
    if opt and r['agua13']['faltante_anual'] > 50 and 'f_agua' not in str(r['spec']): agua.append((r['nombre'], r['agua13']['faltante_anual']))
    if opt: caja = max(caja, float(np.abs(np.array(r['mensual']).reshape(-1, 12).sum(axis=1) - np.array(r['cj'][:20])).max()))
ok('planes optimizados sin ventas anteriores a la existencia ni exceso de tierra o agua (%d resultados)' % n, not mal, mal[:3])
ok('100 % de lo vendido, consumido o procesado sale de la producción propia', not noprop, noprop[:5])
x = json.load(open('/home/claude/v13/r/H_v12_X_inf.json')) if os.path.exists('/home/claude/v13/r/H_v12_X_inf.json') else None
if x: ok('la prueba detecta un plan con reventa de la versión 12', x.get('propia') is False, x['pruebas'][:1])
ok('balance hídrico mensual con almacenamiento cerrado en los planes optimizados', not agua, agua[:3])
ok('caja mensual y caja anual coinciden dentro de USD 1.000 por año', caja < 1000, 'diferencia máxima USD %.0f' % caja)
print('RESULTADO', 'TODO OK' if ok_all else 'HAY FALLAS')
