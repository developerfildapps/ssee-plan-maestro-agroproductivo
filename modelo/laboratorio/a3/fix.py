import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar('/home/claude/lab/cand/C7r.json'); preparar(spec)
for k, F in FIX.items():
    print(k, round(F['c']), F.get('req'), {q: F[q] for q in F if q not in ('c','req','nota','desc')} , '| C7r:', pl['fix'].get(k), '|', (F.get('nota') or F.get('desc') or '')[:90])
print('WAT', {k: (round(W['c']), pl['wat'].get(k)) for k, W in WAT.items()})
print('C7r b final', {a: round(sum(v),2) for a, v in pl['b'].items() if sum(v) > 1e-6})
print('com', pl.get('com'))
