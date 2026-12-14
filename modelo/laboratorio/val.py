import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
for f in sys.argv[1:]:
    r = json.load(open(f)); spec = r['spec']; preparar(spec)
    m, d = medir_lab(r['plan']); print(f.split('/')[-1], 'reglas', m['reglas'], 'falta_inst', m['falta_inst'], 'neg', m['neg'], 'tierra', m['tierra'], 'e20', round(m['e20']), 'ext', round(m['ext']))
