# C sin dependencia de la caña: base sin venta (C21nc2) más guadúa por etapas según el volumen comprometido V y el precio p.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
base = sys.argv[1]; ref7 = json.load(open('/home/claude/lab/cand/C7r_v2.json'))['plan']
r0 = json.load(open(base)); spec0 = r0['spec']; nd = len(r0['plan']['b']['GUR'])
def prep(p, V):
    sp = dict(spec0); sp['p_canap'] = p; sp['c17'] = dict(spec0.get('c17', {}), cap_ori=dict(canap=float(V), cana=0.0, lechon=0.0)); preparar(sp); C17._MEMO.clear()
def arma(V):
    pl = copy.deepcopy(r0['plan']); b = pl['b']
    if V > 0:
        b['GUR'] = list(ref7['b']['GUR']); need = max(0.0, V - 4250.0); f = min(1.0, need / 5296.0)
        b['GUL'] = [x * f for x in ref7['b']['GUL']]
        pre = [0.0] * nd; pre[4] = V / 1000.0; b['PRE'] = pre
        pl['fix']['PRES'] = 4
    return pl
res = {}
for V in (0, 3000, 6000, 9000):
    for p in (5, 7):
        if V == 0 and p == 5: continue
        prep(p, V); pl = arma(V)
        if V > 0:
            d0 = simular(pl, detalle=True); R0 = d0['R']
            av = (np.array(R0['cana_cosecha'][:nd], float) - np.array(R0['cana_obra'][:nd], float)) / 1000.0
            Lp = np.minimum(np.cumsum(pl['b']['PRE']), np.floor(np.maximum(av, 0.0) * 100) / 100.0); Lp = np.maximum.accumulate(Lp)
            Lp = np.minimum(Lp, V / 1000.0); pl['b']['PRE'] = [round(float(x), 3) for x in np.diff(np.concatenate([[0.0], Lp]))]
            pre_full = [0.0] * nd
        h = repara_completo(pl); m, d = medir_lab(pl); bio19.ND = nd
        fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
        k = 'V%d_p%d' % (V, p); res[k] = dict(ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], fallas=fa, rep=h[:4])
        print(k, res[k], flush=True)
        json.dump(dict(spec=dict(spec0, p_canap=p), plan=pl, metr=res[k]), open('/home/claude/lab/cand/Cet_%s.json' % k, 'w'), default=float)
json.dump(res, open('/home/claude/lab/a4/c_etapas.json', 'w'), indent=0)
