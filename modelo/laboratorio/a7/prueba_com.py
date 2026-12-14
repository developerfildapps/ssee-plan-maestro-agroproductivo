import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
f, e = sys.argv[1], json.loads(sys.argv[2])
spec, pl0 = L.setup(f, e); _, o0 = L.ev(pl0); K=('ext','e20','vancj','aporte','cob','vaT','emp_com','emp_prod','sost')
print('base', {k:o0[k] for k in K}, flush=True)
for mv in json.loads(sys.argv[3]):
    p, o = L.ev(L.mueve(pl0, tuple(mv))); print(mv, {k:o[k] for k in K}, o['fallas'][:2], flush=True)
