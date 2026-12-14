import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
f = sys.argv[1]; r = json.load(open(f)); spec = r['spec']; preparar(spec); pl = copy.deepcopy(r['plan']); bio19.ND = len(pl['b']['GUR'])
print('vacas antes', bio19.vacas_ok(pl)[:3])
pl2, mv = bio19.repara_vacas(pl); pl = pl2
for it in range(40):
    d = simular(pl, detalle=True); le = np.array(d['prod']['leche'][:25])
    if le.min() >= -1.0: break
    y = int(np.argmin(le)); falta = -le[y]; q = pl['b']['QUE']; c = max(i for i in range(min(y, len(q) - 1) + 1) if q[i] > 1e-6)
    paso = min(q[c], falta / 10000.0 * 1.05 + 0.01); q[c] = round(q[c] - paso, 3)
m, d = medir_lab(pl)
print('vacas después', bio19.vacas_ok(pl)[:3], 'retención', {a: round(sum(pl['b'][a]), 2) for a in ('VASr', 'VAKr')}, 'QUE', round(sum(pl['b']['QUE']), 2), m['neg'], m['reglas'], 'e20', round(m['e20']), 'ext', round(m['ext']), 'aporte', round(m['aporte']), 'vancj', round(m['van_cj']), 'sost', m['sost60'])
