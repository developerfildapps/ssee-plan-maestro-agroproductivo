# Guadúa: volumen vendido por precio, con inversión fija o redimensionada. La preservación sigue a lo vendido y a la caña disponible.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import regla, bio19
spec0, pl0, _ = cargar('/home/claude/lab/cand/C7r.json'); nd = len(pl0['b']['GUR'])
def prep(p, q):
    sp = dict(spec0); sp['p_canap'] = p; sp['c17'] = dict(spec0.get('c17', {}), cap_ori=dict(canap=float(q), cana=0.0, lechon=0.0))
    preparar(sp); C17._MEMO.clear()
def evaluar(pl):
    for it in range(8):
        regla.repara_instalaciones(pl, FIX)
        m, d = medir_lab(pl); pc = np.array(d['prod']['cana'][:nd], float)
        if 'cana' not in m['neg']: return m, d
        # la preservación no puede usar más caña que la cosechada ese año: se recorta en el año del faltante
        for y in range(nd):
            if pc[y] < -1.0:
                cum = np.cumsum(pl['b']['PRE']); cut = -pc[y]/1000.0 + 0.01
                for yy in range(y, -1, -1):
                    q = min(cut, pl['b']['PRE'][yy]); pl['b']['PRE'][yy] -= q; cut -= q
                    if yy + 1 < nd: pl['b']['PRE'][yy + 1] += q if y + 1 < nd and yy == y else 0.0
                    if cut <= 1e-9: break
                break
    return m, d
def plan(modo, q):
    pl = copy.deepcopy(pl0); b = pl['b']
    if modo == 'R' and q <= 9546:
        b['GUB'] = [0.0]*nd; need = max(0.0, q - 4250.0); b['GUL'] = [x*min(1.0, need/5296.0) for x in b['GUL']]
    b['PRE'] = [x*q/12000.0 for x in b['PRE']]
    if q == 0: pl['fix']['PRES'] = None
    return pl
out = {}
for modo in ('F', 'R'):
    for p in (5, 6, 7):
        for q in (0, 3000, 6000, 9000, 12000):
            if q == 0 and p != 7: continue
            prep(p, q); pl = plan(modo, q); m, d = evaluar(pl); R = d['R']
            ok = not m['neg'] and not m['tierra'] and not m['reglas'] and not m['falta_inst']
            vend = float(np.mean([sum(v for (pp, c, l), v in (d['com'][y].get('ventas_q') or {}).items() if pp == 'canap') if isinstance(d.get('com'), list) and d['com'][y] else 0 for y in range(15, 25)])) if False else None
            k = '%s_p%d_v%d' % (modo, p, q)
            out[k] = dict(ext=m['ext'], e20=m['e20'], van_cj=m['van_cj'], aporte=m['aporte'], cob=m['cob'], sost=m['sost60'], ok=ok, neg=m['neg'], pre=round(sum(pl['b']['PRE']), 2),
                          gul=round(sum(pl['b']['GUL']), 2), gub=round(sum(pl['b']['GUB']), 2), pres=pl['fix'].get('PRES'))
            print(k, {a: (round(v) if isinstance(v, float) else v) for a, v in out[k].items()}, flush=True)
json.dump(out, open('/home/claude/lab/a3/guadua2.json', 'w'), indent=0, default=float)
