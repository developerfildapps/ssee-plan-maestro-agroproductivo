# Guadúa: volumen vendido por precio, con inversión fija o redimensionada. La preservación sigue a lo vendido y a la caña disponible.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import regla, bio19
spec0, pl0, _ = cargar('/home/claude/lab/cand/C7r.json'); nd = len(pl0['b']['GUR'])
def prep(p, q):
    sp = dict(spec0); sp['p_canap'] = p; sp['c17'] = dict(spec0.get('c17', {}), cap_ori=dict(canap=float(q), cana=0.0, lechon=0.0))
    preparar(sp); C17._MEMO.clear()
def evaluar(pl):
    for it in range(4):
        regla.repara_instalaciones(pl, FIX)
        m, d = medir_lab(pl)
        if 'cana' not in m['neg']: return m, d
        R = d['R']; av = (np.array(R['cana_cosecha'][:nd], float) - np.array(R['cana_obra'][:nd], float) + np.array(R['cana_comprada'][:nd], float)) / 1000.0
        L = np.minimum(np.cumsum(pl['b']['PRE']), np.floor(np.maximum(av, 0.0) * 100) / 100.0)
        for y in range(1, nd): L[y] = max(L[y], L[y - 1]) if av[y] >= L[y - 1] else L[y]
        pl['b']['PRE'] = [round(float(x), 3) for x in np.maximum(np.diff(np.concatenate([[0.0], L])), 0.0)]
    return m, d
def plan(modo, q):
    pl = copy.deepcopy(pl0); b = pl['b']
    if modo == 'R' and q <= 9546:
        b['GUB'] = [0.0]*nd; need = max(0.0, q - 4250.0); b['GUL'] = [x*min(1.0, need/5296.0) for x in b['GUL']]
    b['PRE'] = [x*q/12000.0 for x in b['PRE']]
    if q == 0: pl['fix']['PRES'] = None
    return pl
out = {}
for modo in ('R',):
    for p in (5, 6, 7):
        for q in (6000, 9000):
            pass
            prep(p, q); pl = plan(modo, q); m, d = evaluar(pl); R = d['R']
            ok = not m['neg'] and not m['tierra'] and not m['reglas'] and not m['falta_inst']
            vend = float(np.mean([sum(v for (pp, c, l), v in (d['com'][y].get('ventas_q') or {}).items() if pp == 'canap') if isinstance(d.get('com'), list) and d['com'][y] else 0 for y in range(15, 25)])) if False else None
            k = '%s_p%d_v%d' % (modo, p, q)
            out[k] = dict(ext=m['ext'], e20=m['e20'], van_cj=m['van_cj'], aporte=m['aporte'], cob=m['cob'], sost=m['sost60'], ok=ok, neg=m['neg'], pre=round(sum(pl['b']['PRE']), 2),
                          gul=round(sum(pl['b']['GUL']), 2), gub=round(sum(pl['b']['GUB']), 2), pres=pl['fix'].get('PRES'))
            print(k, {a: (round(v) if isinstance(v, float) else v) for a, v in out[k].items()}, flush=True)
json.dump(out, open('/home/claude/lab/a3/guadua2b.json', 'w'), indent=0, default=float)
