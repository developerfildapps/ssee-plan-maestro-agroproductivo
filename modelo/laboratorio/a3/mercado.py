import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar('/home/claude/lab/cand/C7r.json'); preparar(spec)
d = simular(pl, detalle=True); y = 18; c = d['com'][y]; pc = S.COM17['pc']
x = c['x']; tot = {}
for k, v in x.items():
    if isinstance(k, tuple) and len(k) == 3 and v > 1e-6: tot.setdefault(k[0], {})[(k[1], k[2])] = v
for p in ('pollo', 'cerdo', 'chp', 'queso', 'tilapia', 'huevo', 'leche', 'canap', 'miel', 'cafe', 'cacao'):
    if p not in tot and p not in pc: continue
    caps = {(cc, l): C17.capacidad(p, cc, l, pc, 9) for cc in ('MIN', 'INS', 'LOC', 'MAY') for l in C17.LID}
    vend = tot.get(p, {})
    print(p, 'prod %.0f' % float(d['prod'][p][y]) if p in d['prod'] else '', 'vendido', round(sum(vend.values())), 'capacidad', round(sum(v for v in caps.values() if np.isfinite(v))))
    for (cc, l), q in sorted(vend.items(), key=lambda z: -z[1])[:8]: print('   ', cc, l, round(q), 'de', round(caps.get((cc, l), float('nan'))) if (cc, l) in caps else 'ORI')
print('sin_vender', {p: round(v) for p, v in (c.get('sin_vender') or {}).items() if v > 1})
print('clientes', c.get('clientes')); print('locales', c.get('locales'))
