# Búsqueda dirigida. Uso: corre.py plan.json 'E' tope salida obj ratio conjunto maxi
import sys, json, os; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
src, E, tope, out, obj, ratio, cj, maxi = sys.argv[1], json.loads(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6] == '1', sys.argv[7], int(sys.argv[8])
spec, pl0 = L.setup(src, E)
SH = [(k, 'sh', s) for k in ('cer', 'chac', 'poc', 'lech', 'queso', 'til', 'pre', 'mani') for s in (-1, 1)] + [('loc', 'sh', 1), ('loc', 'sh', -1)]
SC = [(k, 'sc', f) for k in ('cer', 'cria', 'chac', 'poc', 'lech') for f in (0.9, 1.1)] + [('pre', 'sc', 0.9), ('mani', 'sc', 1.25)]
GU = [('gul', 'sc', 0.5), ('gul', 'sc', 0.0), ('gub', 'sc', 0.5), ('gub', 'sc', 0.0)]
MV = dict(full=SH + SC, guad=SH + SC + GU, sh=SH, fino=SC + [(k, 'sc', f) for k in ('cer', 'cria', 'poc') for f in (0.95, 1.05)])[cj]
LOC = [('L1', l, s) for l in pl0['com']['locales'] for s in (-1, 1)]
MV = MV + LOC
if os.environ.get('XMV'): MV = MV + [tuple(m) for m in json.loads(os.environ['XMV'])]
PISO = json.loads(os.environ.get('PISO', 'null'))
if os.environ.get('MODO') == 'x': pf, of, hist = L.busca2(pl0, tope, MV, maxi=maxi, obj=obj, log=True, piso=PISO)
else: pf, of, hist = L.busca(pl0, tope, MV, maxi=maxi, obj=obj, log=True, ratio=ratio)
p2, o2 = L.ev(pf); L.guarda(out, spec, p2, o2, hist)
print('FINAL', json.dumps(o2), flush=True)
