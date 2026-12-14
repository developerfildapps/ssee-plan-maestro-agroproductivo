# Equilibrios de la guadúa sobre la C prudente (sin bajo): explotación, actividad forestal y planta de preservado.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
r0 = json.load(open('/home/claude/lab/cand/C21sb2r_v2.json')); spec0 = r0['spec']; nd = len(r0['plan']['b']['GUR'])
def prep(p, V, pres_c=None):
    sp = dict(spec0); sp['p_canap'] = p; sp['c17'] = dict(spec0.get('c17', {}), cap_ori=dict(canap=float(V), cana=0.0, lechon=0.0)); preparar(sp)
    if pres_c is not None: FIX['PRES']['c'] = pres_c
    C17._MEMO.clear()
def caso(V, modo):
    pl = copy.deepcopy(r0['plan']); b = pl['b']
    if modo == 'sin_guadua':
        for a in ('GUR', 'GUL', 'GUB', 'PRE'): b[a] = [0.0] * nd
        pl['fix']['PRES'] = None
    else:
        need = max(0.0, V - 4250.0); f = min(1.0, need / 5296.0); b['GUL'] = [x * f for x in b['GUL']]
        if modo == 'solo_plantacion' or V == 0: b['PRE'] = [0.0] * nd; pl['fix']['PRES'] = None
        else:
            L9 = np.cumsum(r0['plan']['b']['PRE']); Lv = np.minimum(L9, V / 1000.0); b['PRE'] = [round(float(x), 3) for x in np.diff(np.concatenate([[0.0], Lv]))]
    return pl
out = {}
for p, V, modo, pc in ((5, 3000, 'completo', None), (7, 3000, 'completo', None), (5, 6000, 'completo', None), (7, 6000, 'completo', None), (5, 9000, 'completo', None), (7, 9000, 'completo', None),
                       (5, 3000, 'completo', 0.0), (5, 9000, 'completo', 0.0)):
    prep(p, V, pc); pl = caso(V, modo)
    if modo == 'completo':
        if V >= 9000: pl['b']['GUL'] = list(r0['plan']['b']['GUL'])
        d0 = simular(pl, detalle=True); R0 = d0['R']
        av = (np.array(R0['cana_cosecha'][:nd], float) - np.array(R0['cana_obra'][:nd], float)) / 1000.0
        Lp = np.minimum(np.minimum(np.cumsum(pl['b']['PRE']), np.floor(np.maximum(av, 0.0) * 100) / 100.0), V / 1000.0); Lp = np.maximum.accumulate(Lp)
        pl['b']['PRE'] = [round(float(x), 3) for x in np.diff(np.concatenate([[0.0], Lp]))]
    h = repara_completo(pl); m, d = medir_lab(pl)
    k = '%s_V%d_p%d%s' % (modo, V, p, '_planta0' if pc == 0.0 else '')
    out[k] = dict(ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), fallas=m['neg'] + m['reglas'] + m['falta_inst'], gul=round(sum(pl['b']['GUL']), 2), pre=round(sum(pl['b']['PRE']), 2))
    print(k, out[k], flush=True)
json.dump(out, open('/home/claude/lab/a4/planta2.json', 'w'), indent=0)
