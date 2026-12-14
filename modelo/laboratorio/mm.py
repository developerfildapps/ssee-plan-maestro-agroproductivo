import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar('/home/claude/v19/r1/B_e25.json'); preparar(spec)
m, d = medir_lab(pl); R = d['R']
mi = r['milp']; apm = np.array(mi['ap'])
print('HO', S.HO, 'ND', ND, 'NY', NY)
print('año  MILP_ap  sim_ap  sim_jh  sim_rep')
for y in range(len(apm)): print(2027+y, round(apm[y]), round(R['aporte'][y]), round(R['jor_hundidos'][y]), round(R['reposicion'][y]))
print('sim 2045-2051 ap', [round(x) for x in R['aporte'][18:25]], 'rep', [round(x) for x in R['reposicion'][18:25]])
df = 1/1.1**np.arange(1, 26); wgt = np.array([df[y] if y < S.HO-1 else df[S.HO-1:].sum() for y in range(S.HO)])
print('MILP: sum wgt*ap', round(float((wgt*apm).sum())), ' sim VP ap 25', round(m['van_ap']), 'e25', round(m['e25']), 'MILP objetivo', round(mi['objetivo']))
print('sim: sum wgt*sim_ap', round(float((wgt*np.array(R['aporte'][:S.HO])).sum())))
hc = np.array([-p.get('h', 0.0) for p in mi['ap_partes']])/25.0
print('MILP h jornales por año', [round(x) for x in hc])
print('MILP Σwgt h', round(float((wgt*hc).sum())), ' Σwgt s', round((float((wgt*apm).sum()) - mi['objetivo'])/25))
jt = np.array(R['jor_hundidos'][:S.HO]) + np.array(R['jor_contratados'][:S.HO]) - np.array(R['com_fte'][:S.HO])*250
print('sim jornales totales por año', [round(x) for x in jt])
print('sim Σwgt jornales', round(float((wgt*jt).sum())))
