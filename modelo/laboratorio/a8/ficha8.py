# Ficha de una configuración con 7 personas: métricas, transferencias por año, maduración, empleo por tipo y contratación.
# Uso: ficha8.py plan.json salida.jsonl nombre ['E']
import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
f, out, nom = sys.argv[1], sys.argv[2], sys.argv[3]; e = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {'orden': [7], 'p_canap': 7}
spec, pl = L.setup(f, e); p, o, d, T, inj = L.ev(pl, full=True); R = d['R']
oy = G.get('orden_y') or [25]; esm = np.array(d['jm_esp']); jm = np.array(d['jm']); reg = slice(15, 25)
H = []
for y in range(25):
    tot = jm[y]; cap = oy[min(y, len(oy) - 1)] * G['jor_anio'] / 12.0
    gen = np.maximum(0.0, tot - (esm[y] if G.get('esp_contr') else 0.0)); H.append(tot - np.minimum(gen, cap))
H = np.array(H); pk = H.max(axis=1); mn = H.min(axis=1); m1 = 250 / 12.0
treg = float(T[reg].mean()); mad = next((2027 + y for y in range(25) if all(T[k] >= 0.9 * treg for k in range(y, 25))), None)
g = np.array(R['gasto_com'][:25]); ev_ = np.array(R['evitado'][:25])
r = dict(nom=nom, plan=f.split('/')[-1], E=e, **{k: o[k] for k in ('ext','e20','e25','vancj','aporte','treg','cob','cobT','cobM','s60T','s60M','vaT','vainj','vaev','prim','prims','emp_prod','ind','emp_com','hpico','fallas','agua')},
         bind=o['vaT'] + o['vaev'] - o['vainj'], madur=mad, T=[round(float(x)) for x in T], inj=[round(float(x)) for x in inj], evit=[round(float(x)) for x in ev_],
         agro_tot=round(float((jm[reg].sum(axis=1) - esm[reg].sum(axis=1)).mean()) / 250, 1), ind_tot=round(float(esm[reg].sum(axis=1).mean()) / 250, 1),
         orden_fte=round(float(np.array(R['jor_hundidos'][reg]).mean()) / 250, 1),
         pico_max=round(float(pk.max())), anio_pico=2027 + int(np.argmax(pk)), meses_300=int((H > 300 + 1e-6).sum()), meses_400=int((H > 400 + 1e-6).sum()),
         pers_pico=round(float(pk.max()) / m1, 1), perm_reg=round(float(mn[reg].mean()) / m1, 1), estac_reg=round(float((pk - mn)[reg].mean()) / m1, 1),
         pago_reg=round(float(np.mean(R['mo_contratada'][reg]))), com_pers=round(float(np.mean(R['com_personal'][reg]))),
         gasto_reg=round(float(g[reg].mean())), evit_reg=round(float(ev_[reg].mean())), picos=[round(float(x)) for x in pk[:14]])
print(json.dumps({k: v for k, v in r.items() if k not in ('T', 'inj', 'picos', 'evit')}))
open(out, 'a').write(json.dumps(r, default=str) + '\n')
