import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
spec, pl = L.setup(sys.argv[1], {'p_canap': 7})
for a in ('GUL', 'GUB', 'GUF', 'PRE'):
    if a in pl['b']: pl['b'][a] = [0.0] * len(pl['b'][a])
pl['fix']['PRES'] = None
p, o = L.ev(pl); L.guarda(sys.argv[2], spec, p, o); print(json.dumps({k: o[k] for k in ('ext','e20','vaT','cob','sost','fallas')}))
