import os
import sys, json, copy, os
None
import plan_b as B
L = B.L
np = B.np
E9 = {'orden': [7], 'p_canap': 7, 'esp': 1}
O9 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salidas') + os.sep
_ev0 = L.ev

def ev_ap(pl, full=False):
    r = _ev0(pl, full=True)
    p, o, d, T, inj = r
    ev_ = np.array(d['R']['evitado'][:25], float)
    reg = slice(15, 25)
    o['apT'] = round(float((T[reg] + ev_[reg]).mean()))
    o['evit'] = round(float(ev_[reg].mean()))
    o['bind'] = o['vaT'] + o['vaev'] - o['vainj']
    o['negext'] = -o['ext']
    return r if full else (p, o)

def instala():
    L.ev = ev_ap
    _m = L.mueve if not hasattr(L, '_m0') else L._m0
    L._m0 = _m
    L.mueve = lambda p, mv: B.hib(p, mv[1], mv[2]) if mv[0] == 'hib' else _m(p, mv)
K9 = ('ext', 'e20', 'vancj', 'treg', 'evit', 'apT', 'cobT', 'bind', 'emp_prod', 'ind', 'emp_com', 'hpico', 'prims', 'fallas')

def corto(o):
    return {k: o.get(k) for k in K9}
