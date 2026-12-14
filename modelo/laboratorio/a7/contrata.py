# Perfil de contratación con la Orden de un escenario. Uso: contrata.py plan 'E'
import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
f, e = sys.argv[1], json.loads(sys.argv[2]); spec, pl = L.setup(f, e); p, o, d, T, inj = L.ev(pl, full=True); R = d['R']
oy = G.get('orden_y') or [25]; esm = d.get('jm_esp')
H = []
for y in range(25):
    tot = np.array(d['jm'][y]); cap = oy[min(y, len(oy) - 1)] * G['jor_anio'] / 12.0
    gen = np.maximum(0.0, tot - (np.array(esm[y]) if G.get('esp_contr') else 0.0)); H.append(tot - np.minimum(gen, cap))
H = np.array(H); pk = H.max(axis=1); mn = H.min(axis=1)
r = dict(plan=f.split('/')[-1], E=e, pico_max=round(float(pk.max())), anio_pico=2027 + int(np.argmax(pk)), meses_200=int((H > 200 + 1e-6).sum()), meses_300=int((H > 300 + 1e-6).sum()), meses_400=int((H > 400 + 1e-6).sum()),
         personas_pico=round(float(pk.max()) / (250 / 12.0), 1), perm_reg=round(float(mn[15:25].mean()) / (250 / 12.0), 1), estac_reg=round(float((pk - mn)[15:25].mean()) / (250 / 12.0), 1),
         pago_reg=round(float(np.mean(R['mo_contratada'][15:25]))), fte_reg=o['emp_prod'], com=o['emp_com'], picos=[round(float(x)) for x in pk[:12]])
print(json.dumps(r))
