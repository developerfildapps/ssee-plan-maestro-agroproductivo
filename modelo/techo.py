# -*- coding: utf-8 -*-
import sys, json, numpy as np
sys.path.insert(0, '/home/claude/v5')
import sistema as S
from sistema import *
S.G['ptope'] = 100
r = json.load(open('/home/claude/v5/res_modelos.json'))
out = {}
def res(nombre, pl, extra=None):
    k = simular(pl); d = simular(pl, detalle=True); R = d['R']; L = d['L']
    o = dict(plan=pl, van_aporte=k['van_aporte'], van_econ=k['van_econ'], inv_inicial=k['inv_inicial'], inv_10a=k['inv_10a'], max_capital=k['max_capital'],
             aporte=[round(float(x)) for x in R['aporte']], ventas=[round(float(x)) for x in R['ventas']], evitado=[round(float(x)) for x in R['evitado']],
             gasto=[round(float(x)) for x in R['gasto_com']], jornales=[round(float(x)) for x in R['jornales']], mo=[round(float(x)) for x in R['mo_contratada']],
             L2036={a: round(float(L[a][9]), 2) for a in AK}, pers=[float(x) for x in d['pers']], cob_alim=[round(float(x), 3) for x in R['cob_alim']],
             v2={p: [round(float(x), 1) for x in d['v2'][p]] for p in PK}, maiz_vend=[round(float(x)) for x in R['maiz_vend']], maiz_comp=[round(float(x)) for x in R['maiz_comp']], agua_ok=k['agua_ok'])
    if extra: o.update(extra)
    out[nombre] = o
    reg = float(np.mean(R['aporte'][15:25])); g = float(R['gasto_com'][20])
    print(nombre, 'VAN', round(k['van_aporte']), 'inv1', round(k['inv_inicial']), 'inv10', round(k['inv_10a']), 'cap', round(k['max_capital']), 'aporte2036', round(R['aporte'][9]), 'regimen', round(reg), 'gasto', round(g), 'cob', round(reg/g*100, 1), 'jor', round(R['jornales'][14]), 'L', o['L2036'], 'wat', pl.get('wat'))
    json.dump(out, open('/home/claude/v6/res_techo.json', 'w'), indent=1)
# F de 5.1 con tope 100
res('F51_tope100', r['F']['plan'])
which = sys.argv[1:] or ['T1', 'T2']
base = dict(K=1e6, obj='aporte', aprendizaje=False, alb=True, tlim=150)
if 'T1' in which:
    S.G['hired_max_mes'] = 3000.0
    pl = redondear(optimizar(dict(base, ub=dict(GAL=300, CER=300, CAF=12.1, CAC=12.1, HUE=1.9, MIE=5))))
    res('T1_techo_finca', pl)
if 'T2' in which:
    S.G['hired_max_mes'] = 3000.0; S.G['arroyo_m3d'] = 300.0
    pl = redondear(optimizar(dict(base, ub=dict(GAL=300, CER=300, CAF=12.1, CAC=12.1, HUE=1.9, MIE=5))))
    res('T2_techo_agua_libre', pl); S.G['arroyo_m3d'] = 0.0
