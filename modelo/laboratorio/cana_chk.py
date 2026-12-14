import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar('/home/claude/v19b/r/B300.json'); preparar(spec)
print('PROD cana', {k: PROD['cana'].get(k) for k in ('s1','s2','pa','dem')}, 'canap', {k: PROD['canap'].get(k) for k in ('s1','s2','pa')})
print('A PRE out', A['PRE']['out'], 'inv', A['PRE']['inv'], 'cost', A['PRE']['cost'], 'jor', A['PRE']['jor'])
for a in ('GUR','GUL','GUB'): print(a, A[a]['out'], 'jor', A[a]['jor'], 'cost', A[a]['cost'], 'inv', A[a]['inv'], 'ramp', A[a]['ramp'][:10])
for nm, esc in (('base', {}), ('GUL0_GUR0', dict(GUL=0.0, GUR=0.0)), ('GUL0', dict(GUL=0.0))):
    p2 = copy.deepcopy(pl)
    for a, f in esc.items(): p2['b'][a] = [x*f for x in p2['b'][a]]
    d = simular(p2, detalle=True); R = d['R']
    y = 17
    print(nm, 'prod cana', round(d['prod']['cana'][y]), 'canap', round(d['prod']['canap'][y]), 'cana_obra', round(R['cana_obra'][y]), 'cana_comprada', round(R['cana_comprada'][y]), 'cosecha', round(R['cana_cosecha'][y]),
          'v2 canap', round(d['v2']['canap'][y]) if 'canap' in d['v2'] else None, 'desp cana', round(d['desp']['cana'][y]), 'ing canap', round(d['ing']['canap'][y]) if 'canap' in d['ing'] else None)
