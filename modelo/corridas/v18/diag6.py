import sys, json, os
f = sys.argv[1]; Y = int(sys.argv[2]); sys.argv = ['x']
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
R0 = json.load(open(f)); spec = R0['spec']
import v13
from v13 import *
import comercial17 as C17, com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
escenario13('cen', 'loc', avi=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5), comercial=True); com18.P18.update(spec.get('p18', {}))
pl = R0['plan']; d = simular(pl, detalle=True)
mv = {}; sv = {}
M = S6.COM17['M']
for k, v in pl['com']['ventas'].items():
    p, c, l = k.split('|')
    if c in ('MIN', 'INS', 'LOC'):
        pr = M[p]['precios'][c]['pueblo' if l in ('PUE', 'FIN') else C17.LX[l]['clase']]; mv[(p, c)] = mv.get((p, c), 0.0) + v[Y] * pr
for (p, c, l), q in d['com'][Y]['x'].items():
    if c in ('MIN', 'INS', 'LOC'):
        pr = M[p]['precios'][c][C17.LX[l]['clase']]; sv[(p, c)] = sv.get((p, c), 0.0) + q * pr
ks = sorted(set(mv) | set(sv), key=lambda k: -abs(mv.get(k, 0) - sv.get(k, 0)))
for k in ks[:18]: print(k, 'milp', round(mv.get(k, 0)), 'sim', round(sv.get(k, 0)))
print('total milp', round(sum(mv.values())), 'sim', round(sum(sv.values())), 'sin vender', {p: round(v) for p, v in d['com'][Y]['sin_vender'].items() if v > 1})
