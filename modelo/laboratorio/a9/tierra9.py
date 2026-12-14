# Combinaciones de palancas con el uso de tierra por clase. Uso: tierra9.py plan '[[mv,...],...]'
import sys, json; sys.path.insert(0,'/home/claude/lab/a9'); import lib9 as N
N.instala(); L = N.L
from motor import *
f, seqs = sys.argv[1], json.loads(sys.argv[2])
spec, p0 = L.setup(f, N.E9)
for s in [[]] + seqs:
    p = p0
    for mv in s: p = L.mueve(p, tuple(x if not isinstance(x, list) else tuple(x) for x in mv))
    q, o, d, T, inj = L.ev(p, full=True); m, d2 = medir_lab(q)
    print(json.dumps(s), json.dumps({k: o[k] for k in ('ext','e20','vancj','treg','evit','apT','cobT','emp_prod','emp_com','hpico')}), 'tierra', m['tierra'], 'fallas', o['fallas'][:6], flush=True)
