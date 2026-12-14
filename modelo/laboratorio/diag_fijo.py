# ¿Por qué el optimizador rechaza un plan semilla? Prueba quitando grupos de restricciones.
import sys, time; sys.path.insert(0, '/home/claude/lab')
from motor import *
spf = json.load(open(sys.argv[1])); sem = json.load(open(sys.argv[2]))['plan']; preparar(spf)
FJ = dict(b={(a, y): v for a, vv in sem['b'].items() if a in S.AK for y, v in enumerate(vv[:ND])}, fix=sem['fix'], wat=sem['wat'])
TL = 8
def prueba(nom, K, mod, fj=FJ):
    capa = com18.Capa(S.COM17['M'], S.COM17['pc'], S.COM17.get('fy27', 5/12))
    m = modelo13(K, tlim=TL, obj='aporte', lb_final=dict(TIL=2.0), **mod); m['com_hook'] = capa; m['highs'] = True; m['fijar'] = fj
    t = time.time()
    try: p = optimizar(m); print(nom, 'FACTIBLE', round(p['milp']['objetivo']), round(time.time() - t), 's', flush=True); return True
    except Exception as e:
        inf_ = 'Infeasible' in str(e); print(nom, 'infactible' if inf_ else 'sin prueba', str(e)[:60], round(time.time() - t), 's', flush=True); return not inf_
#
#
#
acts = sorted(set(a for (a, y) in FJ['b']))
malas = []
for a in acts:
    fj = dict(b={k: v for k, v in FJ['b'].items() if k[0] == a})
    if sum(fj['b'].values()) < 1e-9: continue
    ok = prueba('solo ' + a, None, {}, fj)
    if not ok: malas.append(a)
print('actividades que el optimizador rechaza fijadas:', malas)
for a in malas: print(a, [round(sem['b'][a][y], 3) for y in range(ND)], 'UB', UB.get(a))
