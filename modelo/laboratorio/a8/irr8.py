# Rentabilidad incremental entre dos configuraciones: TIR y valor actual al 10 % del flujo institucional (transferencias + autoconsumo − aportes externos).
import sys, json, numpy as np
F = {}
for l in open('/home/claude/lab/a8/out/fichas.jsonl'):
    r = json.loads(l); F[r['nom']] = r
def flujo(r): return np.array(r['T'], float) + np.array(r['evit'], float) - np.array(r['inj'], float)
def tir(c):
    lo, hi = -0.5, 1.0
    f = lambda i: sum(x / (1 + i) ** (t + 1) for t, x in enumerate(c))
    if f(lo) * f(hi) > 0: return None
    for _ in range(200):
        m = (lo + hi) / 2
        if f(lo) * f(m) <= 0: hi = m
        else: lo = m
    return round(m * 100, 1)
for par in sys.argv[1:]:
    a, b = par.split('>'); ra, rb = F[a], F[b]; d = flujo(rb) - flujo(ra)
    print(json.dumps(dict(de=a, a=b, d_ext=rb['ext'] - ra['ext'], d_bind=rb['bind'] - ra['bind'], d_e20=rb['e20'] - ra['e20'], d_treg=rb['treg'] - ra['treg'],
                          tir=tir(list(d)), va10=round(float(sum(x / 1.1 ** (t + 1) for t, x in enumerate(d)))), acum=[round(float(x)) for x in np.cumsum(d)[:16]])))
