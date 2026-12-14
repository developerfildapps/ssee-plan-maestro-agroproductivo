# A con crecimiento autofinanciado: a la A se le suman, k años más tarde y escaladas, las granjas, el chorizo y el local de la B.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
ra = json.load(open('/home/claude/lab/cand/A21cr_v2.json')); rb = json.load(open('/home/claude/lab/cand/B22n_v2.json'))
spec = ra['spec']; preparar(spec); nd = len(ra['plan']['b']['GUR'])
GRANJA = ('CEC', 'CEK', 'CHP', 'CHC', 'POC'); OBRAS = ('SIT', 'CAM', 'MOL2', 'BOD', 'PIL', 'SALA', 'SALm', 'SIT2')
def arma(k, f, fp):
    pl = copy.deepcopy(ra['plan']); pb = rb['plan']
    for a in GRANJA:
        v = [0.0] * nd
        for i, x in enumerate(pb['b'].get(a, [0] * nd)):
            j = min(nd - 1, i + k); v[j] += x * (fp if a == 'POC' else f)
        pl['b'][a] = [round(x, 3) for x in v]
    for o in OBRAS:
        y = pb['fix'].get(o)
        if y is not None and (pl['fix'].get(o) is None or pl['fix'][o] > min(nd - 1, y + k)): pl['fix'][o] = min(nd - 1, y + k)
    pl['com'] = copy.deepcopy(pb['com']); pl['com']['locales'] = {l: min(nd - 1, y + k) for l, y in pb['com']['locales'].items()}
    pl['com']['cerdas_compradas'] = [0.0] * k + list(pb['com'].get('cerdas_compradas', []))[:nd - k]
    return pl
res = []
for k in (4, 5, 6):
    for f, fp in ((1.0, 1.0), (0.7, 0.7), (1.0, 0.0), (0.5, 0.0)):
        pl = arma(k, f, fp); h = repara_completo(pl); m, d = medir_lab(pl); bio19.ND = nd
        fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
        x = dict(k=k, f=f, fp=fp, ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], emp=round(m['emp'], 1), fallas=fa)
        res.append(x); print(x, flush=True)
        json.dump(dict(spec=spec, plan=pl, metr=x), open('/home/claude/lab/cand/A22g_k%d_f%.1f_p%.1f.json' % (k, f, fp), 'w'), default=float)
