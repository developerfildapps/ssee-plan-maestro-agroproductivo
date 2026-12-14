# Búsqueda dirigida con 7 personas. Uso: corre8.py semilla tope salida obj maxi ['PISO'] ['E']
import sys, json, os, time; sys.path.insert(0,'/home/claude/lab/a9'); import lib9 as N; B = N.B
N.instala(); L = N.L
src, tope, out, obj, maxi = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5])
piso = json.loads(sys.argv[6]) if len(sys.argv) > 6 and sys.argv[6] != '-' else None
e = json.loads(sys.argv[7]) if len(sys.argv) > 7 else N.E9
f = src if src.startswith('/') else B.O7 + src + '.json'
spec, pl0 = L.setup(f, e)
BL = ('cer','cria','chac','poc','lech','queso','til','pre','mani','gul','gub','gur','fru','cac','pla','caf','hue','leg','arr','maiz','mie')
SH = [(k, 'sh', s) for k in BL for s in (-1, 1)] + [('pl', 'sh', -1), ('pl', 'sh', 1)]
SC = [(k, 'sc', f_) for k in ('cer','cria','chac','poc','lech','queso','pre','gul','gub','gur','fru','cac','mani') for f_ in (0.75, 0.9, 1.1, 1.25)]
LOC = [('L1', l, s) for l in pl0['com']['locales'] for s in (-1, 1, 'rm')]
SW = [('sw', 'MNI>FRU', 0.25), ('sw', 'MNI>PLA', 0.25)]
HB = [('hib', d, g) for d in ('B7x', 'C7a', 'A7x') for g in (('leche',), ('tilapia',), ('pollos', 'loc:JIP'), ('cerdos',), ('guadua',), ('menores',), ('mani',))]
HB = [h for h in HB if not src.startswith(h[1])]
MV = SH + SC + LOC + SW + HB
if os.environ.get('MVSET') == 'nodelay': MV = [m for m in MV if not (m[1] == 'sh' and m[2] == 1 and m[0] in ('poc','pl','cer','cria','chac','lech','queso','til','pre'))]
if os.environ.get('MVSET') == 'adapt': MV = [m for m in MV if m[0] != 'hib']
if os.environ.get('MVSET') == 'lib': MV = [m for m in SH if m[2] == 1] + [m for m in SC if m[2] in (0.75, 0.9)] + [m for m in LOC if m[2] in (1, 'rm')]
t0 = time.time()
pf, of, hist = L.busca2(pl0, tope, MV, maxi=maxi, obj=obj, log=True, piso=piso)
p2, o2 = L.ev(pf); L.guarda(out, spec, p2, o2, hist)
print('FINAL', round(time.time() - t0), json.dumps(N.corto(o2)), flush=True)
