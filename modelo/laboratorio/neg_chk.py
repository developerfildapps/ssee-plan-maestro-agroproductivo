import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar('/home/claude/v19b/r/B300.json'); preparar(spec)
m, d = medir_lab(pl); print('B300 base neg', m['neg'], {p: round(float(np.min(v[:25]))) for p, v in d['prod'].items() if np.min(v[:25]) < 1})
for f in ('A200', 'C400'):
    spec, pl, r = cargar(f'/home/claude/v19b/r/{f}.json'); preparar(spec); m, d = medir_lab(pl); print(f, 'neg', m['neg'])
