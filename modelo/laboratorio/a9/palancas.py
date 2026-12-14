# Inventario de palancas sobre una configuración. Uso: palancas.py plan salida.jsonl
import sys, json; sys.path.insert(0,'/home/claude/lab/a9'); import lib9 as N
N.instala(); L = N.L
f, out = sys.argv[1], sys.argv[2]
spec, p0 = L.setup(f, N.E9); _, o0 = L.ev(p0)
open(out, 'a').write(json.dumps(dict(plan=f.split('/')[-1], mv='base', o=N.corto(o0))) + '\n'); print('base', N.corto(o0), flush=True)
MV = [('cac','sc',1.25),('cac','sc',1.5),('fru','sc',1.25),('fru','sc',1.5),('pla','sc',1.5),('caf','sc',1.5),('mie','sc',1.5),('hue','sc',1.5),('leg','sc',1.5),
      ('arr','sc',1.5),('arr','sc',2.0),('maiz','sc',1.5),('til','sc',1.25),('chac','sc',1.25),('cer','sc',1.1),('cria','sc',1.1),('poc','sc',0.9),('poc','sc',1.1),
      ('gap','sc',2.0),('hib','C7a',('leche',)),('hib','B7x',('leche',)),('hib','A7x',('mani',)),('hib','C7a',('tilapia',)),('L1','PAJ','rm'),('L1','PAJ',-1),('L1','JIP',-1)]
for mv in MV:
    try: _, o = L.ev(L.mueve(p0, mv))
    except Exception as ex: print(mv, 'ERR', ex); continue
    d = {k: (o[k] - o0[k] if isinstance(o[k], (int, float)) and k not in ('prims',) else o[k]) for k in ('ext','e20','vancj','treg','evit','apT','emp_prod','emp_com','hpico')}
    r = dict(plan=f.split('/')[-1], mv=mv, d=d, fallas=o['fallas'][:3]); print(json.dumps(r), flush=True); open(out, 'a').write(json.dumps(r) + '\n')
