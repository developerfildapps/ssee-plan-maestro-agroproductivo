import sys, json; sys.argv=['x']
import v11
from v11 import *
from scipy.optimize import milp
o=json.load(open('/home/claude/v11/res_post11.json'))
ok=True
for k,(t,p,kw) in dict(P5=('cen','loc',{}),C160b=('cen','loc',{}),C175l=('cen','loc',{}),INF=('cen','loc',{}),PED=('cen','loc',dict(pedidos=True)),OPT=('opt','loc',{})).items():
    escenario11(t,p,**kw); m=medir11(o[k]['plan']); r=o[k]
    d=[abs(m[q]-r[q]) for q in ('aporte','caja','cap_mes','wc_incluido','fte')]
    print(k, round(m['aporte']), round(m['caja']), round(m['cap_mes']), round(m['wc_incluido']), round(m['fte'],1), 'dif max', round(max(d),3), m['pruebas'][:1]); ok&=max(d)<1
print('REPRODUCE', ok)
