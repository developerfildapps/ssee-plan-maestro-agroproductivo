import json, numpy as np, v83
from v83 import *
o81={}; [o81.update(json.load(open(f))) for f in ('res_v81_a.json','res_v81_b.json')]
o83={}
for f in ('res_v83_a.json','res_v83_b.json'):
    try: o83.update(json.load(open(f)))
    except Exception as ex: print('falta',f)
out={}
def ev(pl):
    d=simular(pl,detalle=True); R=d['R']; ac=np.cumsum(R['aporte'])
    return float(np.mean(R['aporte'][15:25])), float(d['K']['van_aporte']), float(-ac.min())
for k in ('prudente_sin','central_sin','favorable_sin','prudente_bosque','central_bosque','favorable_bosque'):
    if k not in o83: continue
    e,b=k.split('_'); v83.escenario83(e,b=='bosque')
    r81=ev(o81[k]['plan']); r83=ev(o83[k]['plan'])
    print(k,'plan81 reg %d VAN %d pico %d'%r81,'| plan83 reg %d VAN %d pico %d'%r83,'PV',o83[k]['L']['PV'][-1])
    out[k]=o83[k]; out[k]['origen']='83'
json.dump(out,open('res_v83_final.json','w'),indent=1)
# sensibilidades del central sin bosque sobre el plan elegido
if 'central_sin' in out:
    pl=out['central_sin']['plan']
    v83.escenario83('central',False); base=ev(pl)[0]; print('central base',round(base))
    v83.escenario83('central',False,ref_precios=True); print('  con precios de la carnicería de referencia',round(ev(pl)[0]))
    v83.escenario83('central',False); PROD['pollo']['s1']=(PROD['pollo']['s1'][0],1.30*LB); print('  pollo 1,30',round(ev(pl)[0]))
    v83.escenario83('central',False); PROD['canap']['s2']=3.50; print('  caña 3,50',round(ev(pl)[0]))
    v83.escenario83('central',False); PROD['canap']['s2']=7.00; print('  caña 7,00',round(ev(pl)[0]))
    v83.escenario83('central',False)
    for p in v83.QP: PROD[p]['q']=v83.QP[p]
    print('  consumo conservador',round(ev(pl)[0]))
    v83.escenario83('central',False)
