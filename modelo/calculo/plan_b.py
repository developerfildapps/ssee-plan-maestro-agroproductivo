import os
import sys, json, copy, os
None
import plan_a as L
from motor import *
O7 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salidas') + os.sep
O8 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salidas') + os.sep
E7 = {'orden': [7], 'p_canap': 7}
GR = dict(cerdos=(('CEC', 'CEK', 'CER', 'CEB', 'CEE', 'LEC', 'CHP', 'CHL', 'CHC', 'CHA'), ('SIT2', 'SALA')), pollos=(('POC', 'POB'), ('SALm',)), leche=(('VAS', 'VAK', 'VAB', 'VASr', 'VAKr', 'VABr', 'VAF', 'VAFr', 'QUE'), ('LAC',)), tilapia=(('TIL',), ()), guadua=(('GUR', 'GUB', 'GUL', 'GUF', 'PRE'), ('PRES',)), mani=(('MAN', 'MNI'), ('TOS',)), cacao=(('CAC',), ()), frutales=(('FRU',), ()), menores=(('ARR', 'CAC', 'CAF', 'FRU', 'HUE', 'LEG', 'MAN', 'MIE', 'MNI', 'MZB', 'MZP', 'MZL', 'PLA', 'GAP'), ('TOS', 'MOL', 'BEN', 'EXT', 'VIV', 'RIE', 'BOD')))
_DON = {}

def donante(nom):
    if nom not in _DON:
        _DON[nom] = json.load(open(nom if nom.startswith('/') else O7 + nom + '.json'))['plan']
    return _DON[nom]

def obras_comunes(p):
    for k in ('SIT', 'CAM', 'MOL2', 'PIL'):
        req = [a for a in FIX[k].get('req', []) if a in p['b']]
        y1 = min([next((j for j, x in enumerate(p['b'][a]) if x > 1e-09), 99) for a in req] + [99])
        p['fix'][k] = None if y1 == 99 else y1
    y = next((j for j, x in enumerate(p['b'].get('PRE', [])) if x > 1e-09), None)
    if y is not None:
        p['fix']['PRES'] = y

def hib(p, don, grupos):
    p = copy.deepcopy(p)
    pd = donante(don)
    nd = len(p['b']['GUR'])
    for g in grupos:
        if g == 'com':
            p['com'] = copy.deepcopy(pd['com'])
            continue
        if g.startswith('loc:'):
            l = g[4:]
            lo = dict(p['com']['locales'])
            if l in pd['com']['locales']:
                lo[l] = pd['com']['locales'][l]
            p['com']['locales'] = lo
            continue
        for a in GR[g][0]:
            if a in pd['b']:
                v = list(pd['b'][a])
                p['b'][a] = (v + [0.0] * nd)[:nd]
            elif a in p['b']:
                p['b'][a] = [0.0] * nd
        for k in GR[g][1]:
            p['fix'][k] = pd['fix'].get(k)
        if g == 'cerdos':
            p['com']['cerdas_compradas'] = list(pd['com'].get('cerdas_compradas') or [])
    obras_comunes(p)
    return p

def aplica(p, mv):
    if mv[0] == 'hib':
        return hib(p, mv[1], mv[2])
    return L.mueve(p, tuple(mv))
K = ('ext', 'e20', 'e25', 'vancj', 'treg', 'cobT', 'cobM', 'vaT', 'prim', 'prims', 's60T', 'emp_prod', 'ind', 'emp_com', 'hpico', 'fallas')

def corto(o):
    return {k: o[k] for k in K}
