# -*- coding: utf-8 -*-
"""Versión 30: aislamiento de grupos de decisiones. Toma el plan de la propuesta X y reemplaza solo las decisiones de un grupo por las de Y,
con el escenario del laboratorio. Escribe <dir>/Y_<par>_<grupo>.json con la forma de una corrida.
Uso: python3 swap30.py <X.json> <Y.json> <par> <grupo> <dir>"""
import sys, json, os, copy
fx, fy, par, grp, out = sys.argv[1:6]; sys.argv = ['x']
sys.path.insert(0, '/home/claude/lab/a9'); import lib9; L = lib9.L; lib9.instala()
G2 = json.load(open('/home/claude/v132/grupos2.json'))
G2['lecheria']['b'] = G2['lecheria']['b'] + ['VABr', 'VAF', 'VAFr']; G2['guadua']['b'] = G2['guadua']['b'] + ['GUF']
G2['cultivos']['fix'] = G2['cultivos']['fix'] + ['MOL', 'MOL2', 'BOD']   # obras comunes de granos y alimento
ry = json.load(open(fy))
spec, px = L.setup(fx, lib9.E9)
py = copy.deepcopy(ry['plan']); nd = len(px['b']['GUR'])
for a in py['b']: py['b'][a] = list(py['b'][a]) + [0.0] * (nd - len(py['b'][a]))
g = G2[grp]; p = copy.deepcopy(px)
asig = {a for k in G2.values() for a in k.get('b', [])}
bs = list(g.get('b', [])) + ([a for a in set(px['b']) | set(py['b']) if a not in asig] if grp == 'cultivos' else [])
for a in bs:
    if a in py['b'] or a in p['b']: p['b'][a] = list(py['b'].get(a, [0.0] * nd))
for k in g.get('fix', []): p['fix'][k] = py['fix'].get(k)
for k in g.get('wat', []): p['wat'][k] = py['wat'].get(k)
if grp == 'pollos_y_ventas': p['com'] = copy.deepcopy(py['com'])
pp, o, d, T, inj = L.ev(p, full=True); r = L.medir13(pp)
json.dump(dict(r, plan=pp, nombre='Y_%s_%s' % (par, grp), lab=o, ext=float(o['ext']), ext_sin_reserva=float(o['ext0'])), open(os.path.join(out, 'Y_%s_%s.json' % (par, grp)), 'w'), default=float)
print(par, grp, o['ext'], o['e20'], o['treg'], o['cobT'], o['fallas'])
