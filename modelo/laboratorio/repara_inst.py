import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
f = sys.argv[1]; r = json.load(open(f)); spec = r['spec']; preparar(spec); pl = r['plan']
nd = len(next(iter(pl['b'].values())))
for k, F_ in FIX.items():
    req = [a for a in F_.get('req', []) if a in pl['b']]
    y1 = next((y for y in range(nd) if any(sum(pl['b'][a][:y+1]) > 1e-6 for a in req)), None)
    if y1 is not None and (pl['fix'].get(k) is None or pl['fix'][k] > y1):
        alt = [k2 for k2, F2 in FIX.items() if k2 != k and set(F2.get('req', [])) >= set(req) and pl['fix'].get(k2) is not None and pl['fix'][k2] <= y1]
        if not alt: print('repara', k, pl['fix'].get(k), '->', y1); pl['fix'][k] = y1
json.dump(r, open(f, 'w'))
