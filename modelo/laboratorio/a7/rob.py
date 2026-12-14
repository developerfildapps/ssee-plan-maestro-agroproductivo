# Robustez con plan fijo. Uso: rob.py salida.jsonl tope plan1 [plan2 ...]
import sys, json, copy, subprocess; sys.path.insert(0,'/home/claude/lab/a7')
out, tope = sys.argv[1], float(sys.argv[2])
ESC = dict(base={'p_canap': 7}, p5={'p_canap': 5}, y80={'p_canap': 7, 'fy': 0.8}, y600={'p_canap': 7, 'fy': 0.706}, k3={'p_canap': 7, 'ramp': [0, 0, 0, 0, 0.25, 0.5, 0.75, 1]},
           inv120={'p_canap': 7, 'st': {'f_inv_p': 1.2}}, p95={'p_canap': 7, 'st': {'f_precio': 0.95}}, c110={'p_canap': 7, 'st': {'f_costo': 1.1}},
           o7={'p_canap': 7, 'orden': [7]}, o15={'p_canap': 7, 'orden': [15]}, prog={'p_canap': 7, 'orden': [7, 7, 7, 10, 13, 16, 19, 22, 25]}, nobuyer={'p_canap': 7, 'nobuyer': 1},
           agua80={'p_canap': 7, 'agua_f': 0.8}, j25={'p_canap': 7})
code = r'''
import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
f, k, e = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]); nb = e.pop('nobuyer', 0)
spec, pl = L.setup(f, e)
if nb:
    for a in ('GUL', 'GUB', 'GUF', 'PRE'):
        if a in pl['b']: pl['b'][a] = [0.0] * len(pl['b'][a])
    pl['fix']['PRES'] = None
p, o = L.ev(pl); print(json.dumps(dict(esc=k, **{x: o[x] for x in ('ext','e20','e25','vancj','aporte','cob','sost','vaT','treg','emp_prod','emp_com','hpico','fallas')})))
'''
open('/tmp/rob1.py', 'w').write(code)
for f in sys.argv[3:]:
    for k, e in ESC.items():
        r = subprocess.run(['python3', '/tmp/rob1.py', f, k, json.dumps(e)], capture_output=True, text=True).stdout.strip().split('\n')[-1]
        try: d = json.loads(r)
        except Exception: d = dict(esc=k, err=r[:200])
        d['plan'] = f.split('/')[-1]; d['tope'] = tope; print(json.dumps(d), flush=True); open(out, 'a').write(json.dumps(d) + '\n')
