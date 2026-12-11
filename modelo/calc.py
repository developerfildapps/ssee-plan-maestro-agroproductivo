# -*- coding: utf-8 -*-
import sys, json, numpy as np
sys.path.insert(0, '/home/claude/v5')
import sistema as S
from sistema import *
S.G['ptope'] = 100
r = json.load(open('/home/claude/v5/res_modelos.json')); T = json.load(open('res_techo.json'))
out = {}
plF = r['F']['plan']
def reg(pl, **kw):
    d = simular(pl, detalle=True, **kw); R = d['R']; k = simular(pl, **kw)
    return dict(van=k['van_aporte'], regimen=float(np.mean(R['aporte'][15:25])), a2036=float(R['aporte'][9]), gasto=float(R['gasto_com'][20]),
                ventas=float(np.mean(R['ventas'][15:25])), evit=float(np.mean(R['evitado'][15:25])), jor=float(np.mean(R['jornales'][15:25])),
                mo=float(np.mean(R['mo_contratada'][15:25])), coord=float(np.mean(R['coord'][15:25])), inv10=k['inv_10a'], inv1=k['inv_inicial'], cap=k['max_capital'],
                cob_alim=float(R['cob_alim'][20]), van_econ=k['van_econ'])
out['F'] = reg(plF)
# café al rinde medio de Manabí 2025 (1.602 t / 9.468 ha = 169 kg/ha) frente a 368 kg/ha
ym = {a: np.full(NY, 169.0/368.0 if a == 'CAF' else 1.0) for a in AK}
out['F_cafe_manabi'] = reg(plF, ym=ym)
ym2 = {a: np.full(NY, (169.0/368.0 if a == 'CAF' else (13.6/25.0 if a == 'CAC' else 1.0))) for a in AK}
out['F_cafe_cacao_manabi'] = reg(plF, ym=ym2)
S.G['hired_max_mes'] = 3000.0
for k in ('T1_techo_finca', 'T2_techo_agua_libre'):
    pl = T[k]['plan']
    if k.startswith('T2'): S.G['arroyo_m3d'] = 300.0
    out[k] = reg(pl); out[k]['L'] = T[k]['L2036']; out[k]['wat'] = pl['wat']; out[k]['maiz_comp'] = T[k]['maiz_comp'][20]; out[k]['cerdo_v2'] = T[k]['v2']['cerdo'][20]
    out[k]['econ_pago'] = reg(pl, sunk_frac=0.0)['regimen']
    S.G['arroyo_m3d'] = 0.0
out['F']['econ_pago'] = reg(plF, sunk_frac=0.0)['regimen']
# márgenes unitarios del modelo
P = S.PROD; A_ = S.A; g = S.G
u = {}
u['cacao_ha'] = 25*150 - 450*1.05; u['cacao_ha_pago'] = u['cacao_ha'] - 70*20; u['cacao_ha_manabi'] = 13.6*150 - 450*1.05
u['cafe_ha'] = 368/46*220 - 250*1.05; u['cafe_ha_pago'] = u['cafe_ha'] - 55*20; u['cafe_ha_manabi'] = 169/46*220 - 250*1.05
u['cerdo_lote'] = 735*2.93 - 1190*1.05 - 1660*g['p_maiz_c']; u['cerdo_lote_pago'] = u['cerdo_lote'] - 30*20
for pz in (2.80, 3.36, 3.80): u[f'gal100_{pz}'] = 876*pz - 1477*1.05 - 2400*g['p_maiz_c']
u['miel10'] = 180*4 - 150*1.05
out['unit'] = u
obj = 0.6*100*450*12*11/12; out['objetivo'] = obj; out['objetivo12'] = 0.6*100*450*12
gap = obj - out['F']['regimen']; out['brecha'] = gap
out['req'] = dict(cacao_ha=gap/u['cacao_ha'], cacao_ha_manabi=gap/u['cacao_ha_manabi'], cafe_ha=gap/u['cafe_ha'], cafe_ha_manabi=gap/u['cafe_ha_manabi'],
                  cerdos=gap/u['cerdo_lote']*10, gallinas_050=gap/0.50/8.76, cubetas_050=gap/0.50, retiro_pn_11=gap/11.0, retiro_pn_22=gap/22.0)
json.dump(out, open('res_calc.json', 'w'), indent=1)
for k, v in out.items(): print(k, {a: (round(b, 1) if isinstance(b, float) else b) for a, b in v.items()} if isinstance(v, dict) else round(v))
