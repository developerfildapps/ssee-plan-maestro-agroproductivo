# Comparación económica con fechas efectivas de los aportes. Uso: compara.py salida.jsonl plan1 plan2 ... (E por defecto: USD 7, un mes de reserva)
import sys, json, copy; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
out = sys.argv[1]; E = json.loads(sys.argv[2])
def tir(f):
    f = np.array(f, float); npv = lambda r: float((f / (1 + r) ** np.arange(1, len(f) + 1)).sum())
    sg = np.sign(f[np.abs(f) > 1]); camb = int((np.diff(sg) != 0).sum()) if len(sg) > 1 else 0
    lo, hi = -0.5, 5.0
    if npv(lo) * npv(hi) > 0: return None, camb
    for _ in range(200):
        m = (lo + hi) / 2
        if npv(lo) * npv(m) <= 0: hi = m
        else: lo = m
    return round((lo + hi) / 2, 4), camb
for f in sys.argv[3:]:
    spec, pl = L.setup(f, E); p, o, d, T, inj_y = L.ev(pl, full=True); R = d['R']
    ev = np.array(R['evitado'][:25], float)
    inj0, inj0_y, T0, ext0 = L.transf(p, d, 0)
    cm = caja_mensual(p, meses=300); mm = int(np.argmin(np.cumsum(cm['unidad']))); ym = mm // 12
    invac = float(np.sum(np.array(R['inversion'][:ym + 1])) + np.sum(np.array(R['com_inv'][:ym + 1])))
    r = dict(plan=f.split('/')[-1], E=E, o=o, inj_y=[round(x) for x in inj_y], T=[round(x) for x in T], ev=[round(x) for x in ev],
             res0=dict(ext=round(inj0), vaT=round(float((T0 * L.DF).sum())), vainj=round(float((inj0_y * L.DF).sum())), prim=next((2027 + y for y in range(25) if T0[y] > 1), None)),
             mes_min=mm, inv_hasta_min=round(invac), tir_inst=tir(T + ev - inj_y), tir_mon=tir(T - inj_y),
             bind=round(o['vaT'] + o['vaev'] - o['vainj']))
    print(json.dumps({k: v for k, v in r.items() if k not in ('inj_y', 'T', 'ev')}), flush=True); open(out, 'a').write(json.dumps(r) + '\n')
