# Uso de la demanda accesible por producto en régimen (2045): vendido sobre capacidad comercial por canal y localidad.
import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
P_ = sys.argv[1]; spec, pl, r = cargar(P_); preparar(spec); d = simular(pl, detalle=True)
M = S.COM17['M']; PROD = S.COM17.get('PROD') or {}
pc = S.COM17['pc']
y = 18; c = d['com'][y]; x = c['x']; out = {}
for p in ('pollo', 'cerdo', 'chp', 'queso', 'tilapia', 'huevo', 'canap'):
    if p not in M: continue
    vend = sum(v for (pp, ch, l), v in x.items() if pp == p); caps = 0.0; usado = {}; libres = {}
    for ch in M[p]['precios']:
        if ch == 'ORI': continue
        for l in C17.LID:
            k = C17.capacidad(p, ch, l, pc, 9)
            if k <= 0: continue
            caps += k; v = x.get((p, ch, l), 0.0); usado[ch + '-' + l] = round(v / k, 2)
            if v < 0.98 * k: libres[ch + '-' + l] = round(k - v)
    out[p] = dict(vendido=round(vend), cap_accesible=round(caps), uso=round(vend / caps, 3) if caps else None, ing=round(c['ing'].get(p, 0)), libres=dict(sorted(libres.items(), key=lambda t: -t[1])[:5]),
                  ori=round(x.get((p, 'ORI', 'ORI'), 0.0) + sum(v for (pp, ch, l), v in x.items() if pp == p and ch == 'ORI')))
print(P_.split('/')[-1], json.dumps(out))
