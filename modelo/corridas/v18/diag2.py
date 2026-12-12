import sys, json, os
f = sys.argv[1]; sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import numpy as np
RES_ = json.load(open(f)); RES_ = RES_.get('ultimo', RES_); spec = RES_['spec'] if 'spec' in RES_ else json.load(open(f))['spec']
import v13
from v13 import *
import comercial17 as C17, com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']; KC = 3*J0['pres']['canas']/J['ub_poc']
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
escenario13("cen", "loc", avi=AVI[spec.get("avi", "conv")], comercial=True); com18.P18.update(spec.get("p18", {}))
pl = RES_['plan']; d = simular(pl, detalle=True); R = d['R']; M = S6.COM17['M']; P = C17.P
pr = lambda p, c, l: M[p]['precios'][c][C17.LX[l]['clase']] if l not in ('FIN', 'PUE') else M[p]['precios'][c]['pueblo']
V = pl['com']['ventas']; cm = pl['com']
for y in [int(a) for a in os.environ.get('ANIOS', '1,4,8,12').split(',')]:
    ing_m = {}; ing_s = {}
    for k, v in V.items():
        p, c, l = k.split('|'); q = v[y] if y < len(v) else 0
        ing_m[c] = ing_m.get(c, 0) + q * pr(p, c, l)
    o = d['com'][y]
    for (p, c, l), q in o['x'].items(): ing_s[c] = ing_s.get(c, 0) + q * pr(p, c, l)
    fy = 1.0
    staff_m = cm['vendedores'][y] * (C17.costo_anual(550) + 240) + cm['administrativos'][y] * C17.costo_anual(550) + cm['responsable'][y] * (C17.costo_anual(1200) + 540)
    flete_m = sum(0 for _ in [0])
    print(2027 + y, 'ingresos canal milp', {c: round(v) for c, v in ing_m.items()}, 'sim', {c: round(v) for c, v in ing_s.items() if v})
    print('     staff milp', round(staff_m), 'sim pers', {k: round(v) for k, v in o['costo_personal'].items() if v}, 'sim costos', {k: round(v) for k, v in o['costos'].items() if v})
    print('     milp flete viajes', cm['flete'][y], 'propio', cm['propio'][y], 'sim viajes', {l: (round(a, 2), round(b, 2)) for l, (a, b) in o['viajes'].items() if a + b > 0})
    print('     sim sin vender', {p: round(v) for p, v in o['sin_vender'].items() if v > 20}, 'L POC', round(d['L']['POC'][y], 1), 'plan POC', round(sum(pl['b']['POC'][:y+1]), 1))
for y in [int(a) for a in os.environ.get('ANIOS', '1,4,8,12').split(',')]:
    rm = 0.0
    for k, v in V.items():
        p, c, l = k.split('|'); q = v[y] if y < len(v) else 0
        rm += q * pr(p, c, l) * (1 - P['incobrable'][c] - P['tarjeta'].get(c, 0.0)) - q / (1 - P['merma'][c] * (1.0 if p in C17.PERECIBLE else 0.25)) * com18.acond(p)
    print(2027 + y, 'ingreso neto com milp', round(rm), 'sim ventas', round(R['ventas'][y]), 'sim incob', round(d['com'][y]['costos']['incobrables']), 'com_costo', round(R['com_costo'][y]), 'com_pers', round(R['com_personal'][y]), 'costos', round(R['costos'][y]), 'mo', round(R['mo_contratada'][y]), 'coord', round(R['coord'][y]), 'inv', round(R['inversion'][y]), 'repo', round(R['reposicion'][y]), 'ctc', round(R['ctc'][y]), 'ev', round(R['evitado'][y]))
