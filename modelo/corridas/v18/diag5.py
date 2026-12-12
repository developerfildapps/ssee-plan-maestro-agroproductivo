"""Compara año por año la caja del optimizador con la simulada y las ventas por canal (optimizador vs simulación).
Uso: python3 diag5.py <json de iteración o corrida> [años]"""
import sys, json, os
f = sys.argv[1]; NY_ = int(sys.argv[2]) if len(sys.argv) > 2 else 8; sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import numpy as np
R0 = json.load(open(f)); R0 = R0.get('ultimo', R0); spec = R0.get('spec') or json.load(open(f)).get('spec', {})
import v13
from v13 import *
import comercial17 as C17, com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
escenario13('cen', 'loc', avi=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5), comercial=True); com18.P18.update(spec.get('p18', {}))
pl = R0['plan']; d = simular(pl, detalle=True); R = d['R']
print('com', {k: v for k, v in pl['com'].items() if k not in ('ventas', 'sin_destino')})
m = pl['milp']; ap = np.array(m['ap']); ev = np.array(R['evitado'][:len(ap)]); cj = np.array(R0['cj'][:len(ap)])
for y in range(NY_):
    mv = {}; sv = {}
    for k, v in pl['com']['ventas'].items():
        p, c, l = k.split('|'); mv[c] = mv.get(c, 0.0) + v[y]
    for (p, c, l), q in d['com'][y]['x'].items(): sv[c] = sv.get(c, 0.0) + q
    print(2027 + y, 'caja milp', round(ap[y] - ev[y]), 'sim', round(cj[y]), '| ventas q milp', {c: round(v) for c, v in mv.items() if v > 1}, 'sim', {c: round(v) for c, v in sv.items() if v > 1})
    print('      sim R', {k: round(R[k][y]) for k in ('ventas', 'costos', 'mo_contratada', 'inversion', 'com_costo', 'com_personal', 'com_inv') if k in R})
mm = np.cumsum(R0['mensual']); print('ext', round(-mm.min()), 'mes', int(np.argmin(mm)) + 1, 'acum anual', [round(x) for x in mm[11::12][:12]])
print('milp acum', [round(x) for x in np.cumsum(ap - ev)[:12]])
