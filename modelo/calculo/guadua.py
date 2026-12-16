import os
import sys, json
None
import modelo as M
CUR = dict(modelo=[0, 0, 0, 0, 0.5, 1], prudente=[0, 0, 0, 0, 0.25, 0.5, 0.75, 1], tardia=[0, 0, 0, 0, 0, 0, 0.5, 1])
pid, fy, cur = (sys.argv[1], float(sys.argv[2]), sys.argv[3])
if pid == 'C':
    import config_c
    o = config_c.evalua(E_extra={'fy': fy, 'ramp': CUR[cur]}, fc_mods=[])
else:
    o = M.evalua(pid, {'fy': fy, 'ramp': CUR[cur]}, fc_mods=[])
r = dict(propuesta=pid, rendimiento=fy, curva=cur, **{k: o[k] for k in ('ext', 'vancj', 'e20', 'bind', 'treg', 'cobT', 'cob41', 'prim', 'prims', 'fallas')})
open(os.environ.get('SSEE_SALIDA', 'guadua.jsonl'), 'a').write(json.dumps(r, default=float) + '\n')
print(r['propuesta'], fy, cur, r['ext'], r['e20'])
