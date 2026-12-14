# Plan crudo de una corrida: optimizador con inversiones fijas frente al simulador (trabajo y flujos por año)
import sys, time; sys.path.insert(0, '/home/claude/lab')
from motor import *
r = json.load(open(sys.argv[1])); spec = r['spec']; preparar(spec); com18.P18.update(json.loads(sys.argv[2]) if len(sys.argv) > 2 else {})
pl = copy.deepcopy(r['plan']); raw = copy.deepcopy(pl); raw.update(pl['milp']['plan_crudo'])
FJ = dict(b={(a, y): v for a, vv in raw['b'].items() if a in S.AK for y, v in enumerate(vv[:ND])}, fix=raw['fix'], wat=raw['wat'])
capa = com18.Capa(S.COM17['M'], S.COM17['pc'], S.COM17.get('fy27', 5/12))
mod = dict(spec.get('mod', {})); obj_m = mod.pop('obj', None); mod.pop('van_econ_min', None)
m = modelo13(None, tlim=300, obj='van', lb_final=dict(TIL=2.0), **mod); m['com_hook'] = capa; m['fijar'] = FJ
t = time.time(); plm = optimizar(m); mi = plm['milp']; print('optimizador', round(time.time() - t), 's', mi['mensaje'][:60])
raw['com'] = plm['com']
d = simular(raw, detalle=True); R = d['R']
jt = np.array(R['jor_hundidos']) + np.array(R['jor_contratados']) - np.array(R['com_fte'])*250
print('año  ap_opt ap_sim | jornales opt(s+h) sim | s_opt h_opt | econ20 opt sim')
for y in range(len(mi['ap'])):
    eo = mi['ap'][y] - 20*mi['s'][y]; es = R['aporte'][y] - 20*R['jor_hundidos'][y]
    print(2027+y, round(mi['ap'][y]), round(R['aporte'][y]), '|', round(mi['s'][y] + mi['h'][y]), round(jt[y]), '|', round(mi['s'][y]), round(mi['h'][y]), '|', round(eo), round(es))
y = 10
print('partes optimizador', 2027+y, {k: v for k, v in mi['ap_partes'][y].items()})
c = d['com'][y]
print('sim', 2027+y, {k: round(float(R[k][y])) for k in ('ventas', 'evitado', 'costos', 'mo_contratada', 'estructura', 'coord', 'inversion', 'reposicion', 'ctc', 'com_costo', 'com_personal', 'credito_N', 'maiz_vend', 'maiz_comp')})
print('sim personal comercial', c['personal'], {k: round(v) for k, v in c['costo_personal'].items()}, 'costos com', {k: round(v) for k, v in c['costos'].items()})
print('plan com optimizador', {k: v for k, v in plm['com'].items() if k in ('responsable', 'vendedores', 'administrativos', 'locales', 'camiones')})
pa = {p: PROD[p]['pa'] for p in PROD}
aus = {k[3:]: v for k, v in mi['ap_partes'][y].items() if k.startswith('au_')}
sim_au = {p: round(float(d['auto'][p][y]) * pa[p]) for p in d['auto'] if abs(d['auto'][p][y]) > 1e-6}
print('autoconsumo opt vs sim', {p: (round(aus.get(p, 0)), sim_au.get(p, 0)) for p in set(aus) | set(sim_au) if abs(aus.get(p, 0) - sim_au.get(p, 0)) > 50})
