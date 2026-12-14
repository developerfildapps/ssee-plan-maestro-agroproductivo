import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar('/home/claude/v19b/r/B300.json'); preparar(spec)
d = simular(pl, detalle=True); R = d['R']
y = 17
c = d['com'][y]
for k in ('ing_canal', 'ing_loc', 'clientes', 'costos', 'personal', 'costo_personal', 'fte', 'locales', 'camiones', 'km_propio', 'km_flete', 'viajes', 'perdida', 'merma'):
    v = c[k]
    if isinstance(v, dict): v = {str(a): (round(b, 1) if isinstance(b, (int, float)) else b) for a, b in v.items()}
    print(k, ':', str(v)[:600])
# ingreso por producto y canal
ing = c['x']; agg = {}
for key, q in ing.items():
    if q < 1e-6: continue
    p, ch = key[0], key[1]; agg.setdefault(p, {}).setdefault(ch, 0.0); agg[p][ch] += q
for p, v in agg.items(): print(p, {k: round(x) for k, x in v.items()})
