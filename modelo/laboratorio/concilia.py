# Evalúa un plan con el optimizador (inversiones fijas) y con el simulador, año por año y por componente.
import sys, time; sys.path.insert(0, '/home/claude/lab')
from motor import *
f = sys.argv[1]; tl = int(sys.argv[2]) if len(sys.argv) > 2 else 300
spec, pl, r = cargar(f); preparar(spec)
for k, v in json.loads(sys.argv[3] if len(sys.argv) > 3 else '{}').items(): G[k] = v
nd = len(next(iter(pl['b'].values())))
FJ = dict(b={(a, y): v for a, vv in pl['b'].items() if a in S.AK for y, v in enumerate(vv[:ND])}, fix=pl['fix'], wat=pl['wat'])
capa = com18.Capa(S.COM17['M'], S.COM17['pc'], S.COM17.get('fy27', 5/12))
m = modelo13(None, tlim=tl, obj='van', lb_final=dict(TIL=2.0)); m['com_hook'] = capa; m['fijar'] = FJ
t = time.time(); plm = optimizar(m); print('optimizador', round(time.time()-t), 's', plm['milp']['mensaje'], 'brecha', plm['milp']['brecha'])
apm = np.array(plm['milp']['ap']); parts = plm['milp']['ap_partes']
d = simular(pl, detalle=True); R = d['R']
print('locales opt', plm['com'].get('locales'), 'plan', pl['com'].get('locales'))
print('año  optimizador  simulador  dif')
for y in range(len(apm)): print(2027+y, round(apm[y]), round(R['aporte'][y]), round(apm[y]-R['aporte'][y]))
json.dump(dict(apm=list(apm), parts=parts, com=plm['com'], ap_sim=list(map(float, R['aporte'][:len(apm)]))), open(f.replace('.json', '_concilia.json').replace('/v19b/r/', '/lab/cand/'), 'w'), default=float)
