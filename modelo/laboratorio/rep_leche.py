# Repara faltantes de leche bajando el queso del año de la cohorte que corresponde, hasta cerrar el balance de 25 años.
import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
f, out = sys.argv[1], sys.argv[2]
r = json.load(open(f)); spec = r['spec']; preparar(spec); pl = copy.deepcopy(r['plan'])
for it in range(40):
    d = simular(pl, detalle=True); le = np.array(d['prod']['leche'][:25])
    if le.min() >= -1.0: break
    y = int(np.argmin(le)); falta = -le[y]
    # baja la cohorte de queso más reciente activa hasta ese año
    q = pl['b']['QUE']; c = max(i for i in range(min(y, len(q) - 1) + 1) if q[i] > 1e-6)
    paso = min(q[c], falta / 10000.0 * 1.05 + 0.01); q[c] = round(q[c] - paso, 3)
m, d = medir_lab(pl)
print('leche mínima', round(float(np.min(d['prod']['leche'][:25]))), 'QUE', [round(x, 2) for x in pl['b']['QUE']], {k: m[k] for k in ('neg', 'reglas', 'falta_inst', 'tierra')}, 'e20', round(m['e20']), 'ext', round(m['ext']), 'aporte', round(m['aporte']), 'sost', m['sost60'], 'vancj', round(m['van_cj']))
r['plan'] = pl; r['metr_lab'] = {k: v for k, v in m.items()}; json.dump(r, open(out, 'w'), default=float)
