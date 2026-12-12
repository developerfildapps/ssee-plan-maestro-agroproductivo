"""Corrige un plan para que el plantel de cerdas cumpla la regla biológica del optimizador: cerdas(y) <= 3 x cerdas(y-1) + compradas(y).
Posterga al año siguiente la parte del aumento que no alcanza. Uso: python3 ajusta_cerdas.py <plan json> <salida json>"""
import sys, json, copy, os
f_in, f_out = sys.argv[1], sys.argv[2]; sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import v13
from v13 import *
import com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
src = json.load(open(f_in)); spec = src.get('spec', {})
escenario13('cen', 'loc', avi=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5), comercial=True); com18.P18.update(spec.get('p18', {}))
pl = copy.deepcopy(src['plan']); b = pl['b']; cb = list(pl['com'].get('cerdas_compradas') or [0.0] * ND) + [0.0] * ND
lev = lambda a, y: sum(b.get(a, [0.0] * ND)[:y + 1])
for y in range(1, ND):
    s0 = 0.5 * sum(lev(a, y - 1) for a in ('CEC', 'CEK', 'LEC')); s1 = 0.5 * sum(lev(a, y) for a in ('CEC', 'CEK', 'LEC'))
    exceso = s1 - (3 * s0 + cb[y])
    if exceso > 1e-6 and y < ND - 1:
        for a in ('CEK', 'LEC', 'CEC'):
            if exceso <= 1e-6: break
            mv = min(b.get(a, [0.0] * ND)[y], 2 * exceso)
            b[a][y] -= mv; b[a][y + 1] += mv; exceso -= mv / 2
        print('año', 2027 + y, 'posterga', round(s1 - 3 * s0 - cb[y], 2), 'cerdas')
r = medir13(pl)
print('ext', round(r['ext']), 'van', round(r['van']), 'aporte', round(r['aporte']), 'pruebas', r['pruebas'], 'agua', r['agua13']['faltante_anual'])
out = dict(src); out.update(r); out['plan'] = pl
json.dump(out, open(f_out, 'w'), default=float)
