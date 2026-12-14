# Diagnóstico marginal por bloque: quitar el bloque (con sus instalaciones exclusivas) y escalarlo ±10 %, con todos los efectos sobre las demás actividades.
import sys, json; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
f, out = sys.argv[1], sys.argv[2]; e = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
spec, pl0 = L.setup('/home/claude/lab/a6/' + f + '.json', dict({'p_canap': 7}, **e)); _, o0 = L.ev(pl0)
K = ('ext','e20','vancj','aporte','cob','vaT','caja7','invpv','agua','jor','emp_prod','maizc','hpico')
open(out,'a').write(json.dumps(dict(plan=f, e=e, op='base', o=o0))+'\n')
MAY = ('cer','cria','chac','poc','lech','queso','pre','gul','gub','gur','hue','mani')
for k in L.BQ:
    acts = [a for a in L.BQ[k][0] if a in pl0['b'] and sum(pl0['b'][a]) > 1e-9]
    if not acts: continue
    ops = [(k,'rm',0)] + ([(k,'sc',0.9),(k,'sc',1.1)] if k in MAY else [])
    for mv in ops:
        try: p, o = L.ev(L.mueve(pl0, mv))
        except Exception as ex: print(mv, 'ERR', ex); continue
        dlt = {x: round(o[x] - o0[x], 4 if x=='cob' else 0) for x in K}
        r = dict(plan=f, e=e, op=mv, d=dlt, fallas=o['fallas'][:3], sost=o['sost'])
        print(json.dumps(r), flush=True); open(out,'a').write(json.dumps(r)+'\n')
