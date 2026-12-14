# Caudal mínimo y obras adicionales según la oferta de agua del año seco. Uso: aguascan.py plan 'E'
import sys, json, copy; sys.path.insert(0,'/home/claude/lab/a7'); import lab7 as L
from motor import *
f = sys.argv[1]; e = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
base = None
for fa in (1.0, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7):
    ee = dict(e, p_canap=7); ee['agua_f'] = fa if fa < 1 else None
    spec, pl = L.setup(f, ee); w0 = dict(pl['wat']); p, o, d, T, inj = L.ev(pl, full=True)
    R = d['R']; dem = np.array(R['agua_dem'][:25]) * 1.1; ds = disp_seca(p, 25)
    w1 = p['wat']; cambios = {k: (w0.get(k), w1.get(k)) for k in set(w0) | set(w1) if w0.get(k) != w1.get(k)}
    costo = sum(WAT[k]['c'] for k, (a, b) in cambios.items() if a is None and b is not None)
    if base is None: base = o
    print(json.dumps(dict(plan=f.split('/')[-1], agua_f=fa, ext=o['ext'], e20=o['e20'], dext=o['ext'] - base['ext'], de20=o['e20'] - base['e20'], obras_nuevas_usd=round(costo),
                          cambios={k: [None if a is None else 2027 + a, None if b is None else 2027 + b] for k, (a, b) in cambios.items()},
                          dem_max=round(float(dem.max())), anio_dem_max=2027 + int(np.argmax(dem)), holgura_min=round(float((ds - dem).min())), fallas=o['fallas'][:2])), flush=True)
print('WAT', json.dumps({k: dict(c=v['c'], m3mes=v['m3mes']) for k, v in WAT.items()}))
