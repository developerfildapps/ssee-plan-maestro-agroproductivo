import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
e = json.loads(sys.argv[1])
for f in sys.argv[2:]:
    spec, pl = L.setup(f, e); p, o = L.ev(pl)
    print(f.split('/')[-1], json.dumps({k: o[k] for k in ('ext','e20','vancj','aporte','cob','cobT','s60T','cobM','vaT','emp_prod','ind','emp_com','hpico','fallas')}), flush=True)
