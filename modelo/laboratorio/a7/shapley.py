# Descomposición de Shapley de la diferencia entre dos planes por grupos de bloques. Uso: shapley.py planA planB salida
import sys, json, copy, itertools, math; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
fa, fb, out = sys.argv[1], sys.argv[2], sys.argv[3]
_, pa = L.setup(fa, {'p_canap': 7}); _, pb = L.setup(fb, {'p_canap': 7})
GR = dict(cerdos=(('CEC','CEK','CER','CEB','CEE','LEC','CHP','CHL','CHC','CHA'), ('SIT2','SALA')), pollos=(('POC','POB'), ('SALm',)),
          leche=(('VAS','VAK','VAB','VASr','VAKr','VABr','VAF','VAFr','QUE'), ('LAC',)), tilapia=(('TIL',), ()), guadua=(('GUR','GUB','GUL','GUF','PRE'), ('PRES',)))
asig = set(a for g in GR.values() for a in g[0]); asigf = set(k for g in GR.values() for k in g[1])
NOM = list(GR) + ['resto']
def hibrido(S):
    p = copy.deepcopy(pa)
    for g in S:
        if g == 'resto':
            for a in pb['b']:
                if a not in asig: p['b'][a] = list(pb['b'][a])
            for k in set(pa['fix']) | set(pb['fix']):
                if k not in asigf and k not in ('SIT', 'CAM', 'MOL2', 'PIL'): p['fix'][k] = pb['fix'].get(k)
            p['wat'] = dict(pb['wat']); p['com'] = copy.deepcopy(pb['com'])
        else:
            for a in GR[g][0]:
                if a in pb['b']: p['b'][a] = list(pb['b'][a])
            for k in GR[g][1]: p['fix'][k] = pb['fix'].get(k)
            if g == 'cerdos': p['com']['cerdas_compradas'] = list(pb['com'].get('cerdas_compradas') or [])
    for k in ('SIT', 'CAM', 'MOL2', 'PIL'):   # obras compartidas: el año en que la primera actividad que las usa las necesita
        req = [a for a in FIX[k].get('req', []) if a in p['b']]
        y1 = min([next((i for i, x in enumerate(p['b'][a]) if x > 1e-9), 99) for a in req] + [99])
        p['fix'][k] = None if y1 == 99 else y1
    return p
V = {}
for r in range(len(NOM) + 1):
    for S in itertools.combinations(NOM, r):
        _, o = L.ev(hibrido(S)); V[S] = o
        open(out, 'a').write(json.dumps(dict(S=list(S), e20=o['e20'], ext=o['ext'], vaT=o['vaT'], cob=o['cob'], fallas=o['fallas'][:2])) + '\n')
n = len(NOM); res = {}
for k in ('e20', 'ext', 'vaT', 'cob'):
    phi = {}
    for g in NOM:
        tot = 0.0
        for r in range(n):
            for S in itertools.combinations([x for x in NOM if x != g], r):
                Sg = tuple(x for x in NOM if x in S or x == g)
                w = math.factorial(r) * math.factorial(n - r - 1) / math.factorial(n)
                tot += w * (V[Sg][k] - V[tuple(x for x in NOM if x in S)][k])
        phi[g] = round(tot, 4 if k == 'cob' else 0)
    res[k] = phi
fin = dict(A=fa.split('/')[-1], B=fb.split('/')[-1], VA={k: V[()][k] for k in ('e20','ext','vaT','cob')}, VB={k: V[tuple(NOM)][k] for k in ('e20','ext','vaT','cob')}, shapley=res)
print(json.dumps(fin)); open(out, 'a').write(json.dumps(fin) + '\n')
