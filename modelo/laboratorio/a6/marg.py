# Análisis marginal: cada movimiento de bloque sobre un plan, ordenado por costo en VAN económico por dólar de efectivo ahorrado.
import sys, json, copy; sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], sys.argv[3], '/tmp/marg_x', '0']
exec(open('/home/claude/lab/a6/busca.py').read().split("base = copy.deepcopy(pl0);")[0])
p0, o0 = evalua(copy.deepcopy(pl0)); print('base', o0, flush=True)
MV2 = MV + [('cer', 'sc', 0.9), ('poc', 'sc', 0.9), ('lech', 'sc', 0.9), ('til', 'sc', 0.5), ('pre', 'sh', 2)]
res = []
for mv in MV2:
    try:
        p, o = evalua(mueve(copy.deepcopy(pl0), mv))
    except Exception as e: continue
    dx = o0['ext'] - o['ext']; de = o['e20'] - o0['e20']
    res.append((mv, o['ext'], o['e20'], o['aporte'], o['fallas'][:2], dx, de))
for t in sorted(res, key=lambda t: t[1]): print(t, flush=True)
