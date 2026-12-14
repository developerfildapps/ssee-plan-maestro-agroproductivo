# Híbridos: base + grupos tomados de un donante. Uso: hib2.py base donante '[[grupos],...]' [guardar_prefijo]
import sys, json, copy; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
fb, fd, combos = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]); pref = sys.argv[4] if len(sys.argv) > 4 else None
spec, pb = L.setup(fb, {'p_canap': 7}); _, pd = L.setup(fd, {'p_canap': 7})
GR = dict(cerdos=(('CEC','CEK','CER','CEB','CEE','LEC','CHP','CHL','CHC','CHA'), ('SIT2','SALA')), pollos=(('POC','POB'), ('SALm',)),
          leche=(('VAS','VAK','VAB','VASr','VAKr','VABr','VAF','VAFr','QUE'), ('LAC',)), tilapia=(('TIL',), ()), guadua=(('GUR','GUB','GUL','GUF','PRE'), ('PRES',)),
          menores=(('ARR','CAC','CAF','FRU','HUE','LEG','MAN','MIE','MNI','MZB','MZP','MZL','PLA','GAP'), ('TOS','MOL','BEN','EXT','VIV','RIE','BOD')))
for i, S in enumerate(combos):
    p = copy.deepcopy(pb)
    for g in S:
        if g == 'com': p['com'] = copy.deepcopy(pd['com']); continue
        if g == 'agua': p['wat'] = dict(pd['wat']); continue
        for a in GR[g][0]:
            if a in pd['b']: p['b'][a] = list(pd['b'][a])
        for k in GR[g][1]: p['fix'][k] = pd['fix'].get(k)
        if g == 'cerdos': p['com']['cerdas_compradas'] = list(pd['com'].get('cerdas_compradas') or [])
    for k in ('SIT', 'CAM', 'MOL2', 'PIL'):
        req = [a for a in FIX[k].get('req', []) if a in p['b']]
        y1 = min([next((j for j, x in enumerate(p['b'][a]) if x > 1e-9), 99) for a in req] + [99]); p['fix'][k] = None if y1 == 99 else y1
    y = next((j for j, x in enumerate(p['b']['PRE']) if x > 1e-9), None)
    if y is not None: p['fix']['PRES'] = y
    q, o = L.ev(p); print(S, json.dumps({k: o[k] for k in ('ext','e20','vaT','cob','sost','emp_prod','emp_com','fallas')}), flush=True)
    if pref: L.guarda('%s_%d.json' % (pref, i), spec, q, o)
