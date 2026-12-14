# Robustez con plan fijo y 7 personas. Uso: rob8.py salida.jsonl tope plan1 [plan2 ...]
import sys, json, subprocess
out, tope = sys.argv[1], float(sys.argv[2])
B7 = {'p_canap': 7, 'orden': [7], 'esp': 1}
def e(**k): d = dict(B7); d.update(k); return d
ESC = dict(base=e(), p5=e(p_canap=5), y80=e(fy=0.8), k3=e(ramp=[0, 0, 0, 0, 0.25, 0.5, 0.75, 1]), esc=e(cap=[0, 3]), agua90=e(agua_f=0.9), agua80=e(agua_f=0.8),
           inv120=e(st={'f_inv_p': 1.2}), p95=e(st={'f_precio': 0.95}), c110=e(st={'f_costo': 1.1}), sinbajo=e(sinbajo=1), nobuyer=e(nobuyer=1),
           h300=e(hcap=300), h400=e(hcap=400), w25=e(jw=25.0), w27=e(jw=27.0), w32=e(jw=32.0), sinesp=e(esp=0),
           p5y80=e(p_canap=5, fy=0.8), p5k3=e(p_canap=5, ramp=[0, 0, 0, 0, 0.25, 0.5, 0.75, 1]), p5esc=e(p_canap=5, cap=[0, 3]), p5inv=e(p_canap=5, st={'f_inv_p': 1.2}),
           p5c110=e(p_canap=5, st={'f_costo': 1.1}), p95c110=e(st={'f_precio': 0.95, 'f_costo': 1.1}), y80agua80=e(fy=0.8, agua_f=0.8), p5agua80=e(p_canap=5, agua_f=0.8),
           p5h300=e(p_canap=5, hcap=300))
code = r'''
import sys, json, math; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
f, k, e = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]); nb = e.pop('nobuyer', 0); sb = e.pop('sinbajo', 0); jw = e.pop('jw', 0)
spec, pl = L.setup(f, e)
if jw: G['jornal'] = float(jw)
b = pl['b']
if nb:
    for a in ('GUL', 'GUB', 'GUR', 'GUF', 'PRE'):
        if a in b: b[a] = [0.0] * len(b[a])
    pl['fix']['PRES'] = None
if sb:
    b['GUB'] = [0.0] * len(b['GUB'])
    cana = sum(b['GUR']) * A['GUR']['out']['cana'] + sum(b['GUL']) * A['GUL']['out']['cana']
    cap = math.floor(cana / 1000.0 + 1e-9); acu = 0.0; nv = []
    for x in b['PRE']:
        q = max(0.0, min(x, cap - acu)); nv.append(q); acu += q
    b['PRE'] = nv; y = next((i for i, x in enumerate(nv) if x > 1e-9), None); pl['fix']['PRES'] = y
p, o = L.ev(pl); print(json.dumps(dict(esc=k, **{x: o[x] for x in ('ext','e20','e25','vancj','aporte','treg','cobT','cobM','s60T','vaT','vainj','vaev','prim','emp_prod','ind','emp_com','hpico','fallas')})))
'''
open('/tmp/rob9_1.py', 'w').write(code)
sel = [s for s in sys.argv[3:] if s.startswith('--')]; files = [s for s in sys.argv[3:] if not s.startswith('--')]
keys = sel[0][2:].split(',') if sel else list(ESC)
for f in files:
    for k in keys:
        r = subprocess.run(['python3', '/tmp/rob9_1.py', f, k, json.dumps(ESC[k])], capture_output=True, text=True).stdout.strip().split('\n')[-1]
        try: d = json.loads(r)
        except Exception: d = dict(esc=k, err=r[:200])
        d['plan'] = f.split('/')[-1]; d['tope'] = tope; print(json.dumps(d), flush=True); open(out, 'a').write(json.dumps(d) + '\n')
