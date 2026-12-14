# Reevalúa un plan con el motor corregido: reparaciones (instalaciones según destino) y métricas completas
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import regla, bio19
src, dst = sys.argv[1], sys.argv[2]; r = json.load(open(src)); spec = r['spec']; pl = copy.deepcopy(r['plan']); preparar(spec)
c = regla.repara_todo(pl, S, A, FIX); m, d = medir_lab(pl); bio19.ND = len(next(iter(pl['b'].values())))
f = ['balance_' + p for p in m['neg']] + ['tierra_' + k for k in m['tierra']] + m['reglas'] + ['instalacion_' + k for k in m['falta_inst']] + (['vacas'] if bio19.vacas_ok(pl) else []) + (['pisos'] if bio19.pisos_ok(pl) else []) + ([] if all(d['R']['agua_dem'][y] <= d['R']['agua_disp'][y] + 1e-6 for y in range(25)) else ['agua']) + ([] if m['contrat_ok'] else ['contratados'])
print('cambios', c); print({k: (round(v) if isinstance(v, float) and abs(v) > 2 else v) for k, v in m.items() if k not in ('neg', 'tierra', 'falta_inst', 'reglas')}, f)
json.dump(dict(spec=spec, plan=pl, metr={k: v for k, v in m.items() if k not in ('neg', 'tierra', 'falta_inst', 'reglas')}, fallas=f, origen=src), open(dst, 'w'), default=float)
