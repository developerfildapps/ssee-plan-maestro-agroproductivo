import os
import numpy as np
from scipy.optimize import linprog
CAT = dict(gestacion=dict(n='Cerdas gestantes', dieta='cerda_gestacion', dia=2.4), crecimiento=dict(n='Crecimiento de 25 a 60 kg', dieta='cerdo_crecimiento', dia=(60 - 25) * 2.5 / 45.0), terminacion=dict(n='Terminación de 60 a 100 kg', dieta='cerdo_engorde', dia=(100 - 60) * 3.1 / 45.0))
DM_ING = dict(maiz=0.88, soya=0.89, polvillo=0.9, aceite=0.99, nucleo=0.95, carbonato=0.99)

def _ing(tec, pm):
    import capa_i, capa_e
    P12 = capa_i.P12
    return dict(maiz=(3300, 8.0, 0.2, 0.02, 2.2, pm), soya=(3250, 46.0, 2.55, 0.3, 4.0, capa_e.P_SOYA), polvillo=(2900, 12.5, 0.45, 0.08, 8.0, P12['polvillo'][tec]), aceite=(8300, 0.0, 0.0, 0.0, 0.0, P12['aceite'][tec]), nucleo=(0, 0.0, 2.0, 16.0, 0.0, capa_e.P_NUC), carbonato=(0, 0.0, 0.0, 38.0, 0.0, P12['carbonato']))

def racion(cat, tec='cen', pm=None):
    import capa_i
    c = CAT[cat]
    esp, em, pb, lys, ca, fb, pol, ace, nuc = capa_i.REQ[c['dieta']]
    ING = _ing(tec, pm)
    K = list(ING)
    F0 = c['dia']
    dm0 = F0 * 0.88
    A = []
    b = []
    A.append([-ING[k][0] for k in K])
    b.append(-(em * F0))
    A.append([-ING[k][1] for k in K])
    b.append(-(pb * F0))
    A.append([-ING[k][2] for k in K])
    b.append(-(lys * F0))
    A.append([-ING[k][3] for k in K])
    b.append(-(ca * F0))
    A.append([ING[k][4] - fb for k in K])
    b.append(0.0)
    A.append([1 - pol if k == 'polvillo' else -pol for k in K])
    b.append(0.0)
    A.append([1 - ace if k == 'aceite' else -ace for k in K])
    b.append(0.0)
    A.append([1 - 0.1 if k == 'carbonato' else -0.1 for k in K])
    b.append(0.0)
    A.append([DM_ING[k] for k in K])
    b.append(dm0)
    Aeq = [[1.0 if k == 'nucleo' else 0.0 for k in K]]
    beq = [nuc * F0]
    r = linprog([ING[k][5] for k in K], A_ub=A, b_ub=b, A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * len(K), method='highs')
    if not r.success:
        return None
    x = dict(zip(K, r.x))
    return dict(kg=x, costo=float(r.fun), maiz=x['maiz'], resto=float(r.fun - x['maiz'] * ING['maiz'][5]), seco=float(sum(x.values())))

def bases(tec='cen', pm=None):
    return {cat: racion(cat, tec, pm) for cat in CAT}
