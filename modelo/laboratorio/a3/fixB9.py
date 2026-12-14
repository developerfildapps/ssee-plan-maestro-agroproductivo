import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import regla, bio19
src, dst = sys.argv[1], sys.argv[2]
r = json.load(open(src)); spec = r['spec']; pl = copy.deepcopy(r['plan']); preparar(spec)
m0, _ = medir_lab(pl); print('antes', m0['reglas'], m0['falta_inst'], round(m0['ext']), round(m0['e20']), round(m0['aporte']))
print('TIL antes', pl['b'].get('TIL'))
c = regla.repara_todo(pl, S, A, FIX); print('cambios', c); print('TIL después', pl['b'].get('TIL'))
m, d = medir_lab(pl); bio19.ND = len(pl['b']['TIL'])
print('después', m['reglas'], m['falta_inst'], m['neg'], m['tierra'], 'ext', round(m['ext']), 'e20', round(m['e20']), 'e25', round(m['e25']), 'vancj', round(m['van_cj']), 'aporte', round(m['aporte']), 'cob', round(m['cob'], 3), 'sost', m['sost60'], 'emp', round(m['emp'], 1), 'vacas', bio19.vacas_ok(pl), 'cerdas', bio19.cerdas_ok(pl), 'pisos', bio19.pisos_ok(pl), 'agua', bool(all(d['R']['agua_dem'][y] <= d['R']['agua_disp'][y] + 1e-6 for y in range(25))))
json.dump(dict(spec=spec, plan=pl, metr={k: v for k, v in m.items() if k not in ('neg','tierra','falta_inst','reglas')}, origen=src, cambios=c), open(dst, 'w'), default=float)
