import sys, json, copy; sys.argv_ = list(sys.argv); out = sys.argv[4]; sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], '1e9', '/tmp/pr_x', '0']
exec(open('/home/claude/lab/a6/busca.py').read().split("base = copy.deepcopy(pl0);")[0])
y1 = next(i for i, x in enumerate(pl0['b']['PRE']) if x > 1e-6); pl = copy.deepcopy(pl0); pl['fix']['PRES'] = y1
p0, o0 = evalua(copy.deepcopy(pl0)); pf, o = evalua(pl); print('antes', o0); print('PRES', 2027 + y1, o)
json.dump(dict(spec=spec, plan=pf, metr=o), open(out, 'w'), default=float)
