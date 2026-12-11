import json,sys,time
sys.argv=['x']
import v12
from v12 import *
escenario12('cen','loc')
D=G['dietas']
for k,v in D.items(): print(k, round(v['costo'],3), v['mezcla'], round(v['em']), round(v['pb'],1), round(v['lys'],2))
pm=G['p_maiz_c']
for a in ('POC','POB','CEC','CEE','CEB','LEC','PD','PV'): print(a, 'cost', round(A[a]['cost'],1), 'maiz', round(A[a].get('maiz',0),1), 'total', round(A[a]['cost']+A[a].get('maiz',0)*pm,1), 'jor', round(A[a]['jor'],2), 'inv', round(A[a]['inv'],1), A[a]['out'])
print('pollo USD/kg alimento', round((A['POC']['cost']-100*0.825-20+A['POC']['maiz']*pm)/434,4), 'cerdo', round((A['CEC']['cost']/10-27.5-9.6+A['CEC']['maiz']/10*pm)/ (sum(PRES['cerdo'].values())*1.03),4))
for n in (0.25,0.5,1,2,4,8):
    print(n, {m: (round(ped_costo(n,m)['total_pago']/n), round(ped_costo(n,m)['jor']/n)) for m in ('puntos','domicilio','retiro')})
escenario12('cen','loc'); a2={a:(A[a]['inv'],A[a]['cost']) for a in A}; escenario12('con','ref','pedidos'); escenario12('cen','loc'); print('idempotente', all(abs(a2[a][0]-A[a]['inv'])<1e-9 and abs(a2[a][1]-A[a]['cost'])<1e-9 for a in a2))
