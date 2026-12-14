import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
b = json.load(open(sys.argv[1])); spec = json.load(open('/home/claude/v19b/r/B300.json'))['spec']; preparar(spec)
m, d = medir_lab(b['plan']); print({k: m[k] for k in ('neg', 'tierra', 'contrat_ok', 'e25', 'ext')}); print('LAND', LAND, 'hired_max', G.get('hired_max_mes'))
L = d['L']; print({a: round(float(L[a][-1]), 2) for a in L if L[a][-1] > 1e-6})
