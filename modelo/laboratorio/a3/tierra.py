import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar('/home/claude/lab/cand/C7r.json'); preparar(spec)
print('LAND', {k: round(v, 2) for k, v in LAND.items()})
L = {a: sum(v) for a, v in pl['b'].items()}
for cl in LAND:
    us = {a: round(L[a]*A[a]['land'][1], 2) for a in L if a in A and A[a]['land'][0] == cl and L[a] > 0}
    print(cl, us, 'usado', round(sum(us.values()), 2))
print('MZP rinde kg/ha', -A['MZP']['maiz'], 'MZB', -A['MZB']['maiz'] if 'MZB' in A else None, 'UB MZP', UB.get('MZP'), 'UB MZB', UB.get('MZB'), 'MZB land', A['MZB']['land'] if 'MZB' in A else None)
