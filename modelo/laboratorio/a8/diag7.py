# Iteración 29: diagnóstico marginal por bloque con 7 personas de la Orden. Uso: diag7.py plan.json salida.jsonl ['E']
import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
f, out = sys.argv[1], sys.argv[2]; e = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {'orden': [7]}
spec, pl0 = L.setup(f, dict({'p_canap': 7}, **e)); _, o0 = L.ev(pl0)
K = ('ext','e20','vancj','treg','cobT','vaT','emp_prod','ind','emp_com','hpico')
nom = f.split('/')[-1]
open(out,'a').write(json.dumps(dict(plan=nom, e=e, op='base', o={x: o0[x] for x in K}))+'\n')
MAY = ('cer','cria','chac','poc','lech','queso','til','pre','gul','gub','gur','mani','fru','pla','cac','caf','mie','maiz','hue','leg','arr')
for k in L.BQ:
    acts = [a for a in L.BQ[k][0] if a in pl0['b'] and sum(pl0['b'][a]) > 1e-9]
    if not acts: continue
    ops = [(k,'rm',0),(k,'sc',0.5),(k,'sc',1.25),(k,'sh',-1),(k,'sh',1)] if k in MAY else [(k,'rm',0)]
    for mv in ops:
        try: p, o = L.ev(L.mueve(pl0, mv))
        except Exception as ex: print(mv, 'ERR', ex); continue
        r = dict(plan=nom, e=e, op=mv, d={x: round(o[x] - o0[x], 4 if x=='cobT' else 1) for x in K}, fallas=o['fallas'][:3])
        print(json.dumps(r), flush=True); open(out,'a').write(json.dumps(r)+'\n')
for l in list(pl0['com']['locales']):
    for v in ('rm', -1, 1):
        mv = ('L1', l, v); p, o = L.ev(L.mueve(pl0, mv))
        r = dict(plan=nom, e=e, op=mv, d={x: round(o[x] - o0[x], 4 if x=='cobT' else 1) for x in K}, fallas=o['fallas'][:3])
        print(json.dumps(r), flush=True); open(out,'a').write(json.dumps(r)+'\n')
