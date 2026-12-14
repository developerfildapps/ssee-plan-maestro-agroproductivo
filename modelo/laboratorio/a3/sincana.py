# Sin comprador de caña, bien definido: no se preserva ni se construye la planta. Plan fijo: plantaciones como estaban.
# Adaptativa: sin compromiso escrito antes de plantar, sólo la ribera (GUR).
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import regla
src = sys.argv[1]; spec, pl0, _ = cargar(src); preparar(spec, dict(cana=False)); nd = len(next(iter(pl0['b'].values())))
out = {}
for modo in ('fijo', 'ribera'):
    pl = copy.deepcopy(pl0)
    for a in (('PRE',) if modo == 'fijo' else ('PRE', 'GUL', 'GUB', 'GUF')):
        if a in pl['b']: pl['b'][a] = [0.0] * nd
    pl['fix']['PRES'] = None; regla.repara_instalaciones(pl, FIX)
    m, d = medir_lab(pl)
    out[modo] = {k: m[k] for k in ('ext', 'e20', 'e25', 'van_cj', 'aporte', 'cob', 'sost60')}; out[modo]['fallas'] = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra'])
    print(src.split('/')[-1], modo, {k: (round(v) if isinstance(v, float) and abs(v) > 2 else v) for k, v in out[modo].items()}, flush=True)
json.dump(out, open('/home/claude/lab/a3/sincana_%s' % src.split('/')[-1], 'w'), default=float)
