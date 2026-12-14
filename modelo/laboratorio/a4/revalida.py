# Revalida una solución con el motor corregido: fallas del plan original y plan reparado (se guarda aparte).
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, dst = sys.argv[1], sys.argv[2]
r = json.load(open(src)); spec = r['spec']; pl0 = copy.deepcopy(r['plan']); preparar(spec)
def fallas(pl, m, d):
    bio19.ND = len(next(iter(pl['b'].values())))
    f = ['balance_' + p for p in m['neg']] + ['tierra_' + k for k in m['tierra']] + m['reglas'] + ['instalacion_' + k for k in m['falta_inst']]
    f += (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else []) + (['pisos'] if bio19.pisos_ok(pl) else [])
    f += ([] if all(d['R']['agua_dem'][y] <= d['R']['agua_disp'][y] + 1e-6 for y in range(25)) else ['agua']) + ([] if m['contrat_ok'] else ['contratados'])
    return f
K = ('ext', 'van_cj', 'e20', 'e25', 'aporte', 'cob', 'cobf_min', 'sost60', 'emp')
m0, d0 = medir_lab(pl0); f0 = fallas(pl0, m0, d0)
pl = copy.deepcopy(pl0); h = repara_completo(pl); m, d = medir_lab(pl); f = fallas(pl, m, d)
print(src.split('/')[-1], 'ANTES', {k: (round(m0[k]) if isinstance(m0[k], float) and abs(m0[k]) > 2 else m0[k]) for k in K}, f0)
print('   REPARACIONES', h); print('   DESPUÉS', {k: (round(m[k]) if isinstance(m[k], float) and abs(m[k]) > 2 else m[k]) for k in K}, f)
print('   agua', {k: (pl0['wat'].get(k), pl['wat'].get(k)) for k in pl['wat'] if pl0['wat'].get(k) != pl['wat'].get(k)})
json.dump(dict(spec=spec, plan=pl, metr={k: v for k, v in m.items() if k not in ('neg', 'tierra', 'falta_inst', 'reglas')}, fallas=f, origen=src, reparaciones=h), open(dst, 'w'), default=float)
