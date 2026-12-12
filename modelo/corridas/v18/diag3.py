import sys, json, os
f = sys.argv[1]; Y = int(sys.argv[2]); sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import numpy as np
RES_ = json.load(open(f)); RES_ = RES_.get('ultimo', RES_); spec = json.load(open(f))['spec']
import v13
from v13 import *
import comercial17 as C17, com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
escenario13('cen', 'loc', avi=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5), comercial=True); com18.P18.update(spec.get('p18', {}))
pl = RES_['plan']; d = simular(pl, detalle=True); R = d['R']; L = d['L']
parts = pl['milp']['ap_partes'][Y]
print('MILP partes', {k: round(v) for k, v in sorted(parts.items(), key=lambda kv: kv[1])})
act = {}
for a in L:
    if a in A:
        c = L[a][Y] * A[a]['cost'] * (1 + G['imprev']); iv = pl['b'][a][Y] * A[a]['inv'] if Y < ND else 0
        if abs(c) + abs(iv) > 100: act[a] = (round(-c), round(-iv))
print('sim por actividad (costo, inversión del plan)', act)
print('sim R', {k: round(R[k][Y]) for k in ('ventas', 'costos', 'mo_contratada', 'coord', 'estructura', 'inversion', 'reposicion', 'ctc', 'evitado', 'com_costo', 'com_personal', 'com_inv', 'maiz_prod', 'maiz_uso') if k in R})
print('sim fix', {k: v for k, v in pl['fix'].items() if v == Y}, 'wat', {k: v for k, v in pl['wat'].items() if v == Y})
