# Métricas homogéneas para la entrega final. Uso: final.py salida.jsonl 'nombre|plan|E_json|tope' ...
import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
out = sys.argv[1]
import subprocess
if len(sys.argv) > 3:
    for arg in sys.argv[2:]: subprocess.run(['python3', __file__, out, arg])
    sys.exit(0)
for arg in sys.argv[2:]:
    nom, f, e, tope = arg.split('|'); e = json.loads(e); tope = float(tope)
    spec, pl = L.setup(f, dict(e, p_canap=e.get('p_canap', 7))); p, o = L.ev(pl)
    e5 = dict(e, p_canap=5); spec, pl = L.setup(f, e5); p5, o5 = L.ev(pl)
    r = dict(nom=nom, plan=f.split('/')[-1], E=e, tope=tope, holgura=round(tope - o['ext']), bind=o['vaT'] + o['vaev'] - o['vainj'],
             p5=dict(ext=o5['ext'], e20=o5['e20'], e25=o5['e25'], vancj=o5['vancj'], cobT=o5['cobT'], s60T=o5['s60T']), **o)
    print(json.dumps({k: r[k] for k in ('nom','ext','holgura','vancj','e20','e25','treg','cob','cobM','s60M','cobT','s60T','vaT','emp_prod','ind','emp_com','bind','fallas')}), '| p5', r['p5'], flush=True)
    open(out, 'a').write(json.dumps(r, default=str) + '\n')
