# Escenarios por solución: central, caña a USD 5, sin comprador (sólo ribera, sin planta), precios -5 %, costos +10 %, inversión +20 %, caña 5 + inversión +20 %.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab')
from motor import *
ESC = [('central', {}, {}), ('cana5', {}, dict(p_canap=5.0)), ('sin_comprador', dict(cana=False), {}), ('precio95', dict(f_precio=0.95), {}), ('costos110', dict(f_costo=1.10), {}),
       ('inversion120', dict(f_inv_p=1.2), {}), ('cana5_inv120', dict(f_inv_p=1.2), dict(p_canap=5.0))]
res = {}
SEL = sys.argv[3] if len(sys.argv) > 3 else None
for f in sys.argv[2:3]:
    spec0, pl0, _ = cargar(f); nd = len(pl0['b']['GUR']); n = f.split('/')[-1].replace('.json', ''); res[n] = {}
    for e, st, sp in ESC:
        if SEL and e != SEL: continue
        spec = dict(spec0); spec.update(sp); preparar(spec, st); C17._MEMO.clear(); pl = copy.deepcopy(pl0)
        if e == 'sin_comprador':
            for a in ('PRE', 'GUL', 'GUB', 'GUF'):
                if a in pl['b']: pl['b'][a] = [0.0] * nd
            pl['fix']['PRES'] = None
        m, d = medir_lab(pl)
        res[n][e] = dict(ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'])
        print(n, e, res[n][e], flush=True)
open(sys.argv[1], 'a').write(json.dumps(res) + '\n')
