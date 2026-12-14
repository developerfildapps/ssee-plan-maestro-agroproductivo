import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
import flujos132 as F
spec, pl, r = cargar('/home/claude/v19b/r/B300.json')
preparar(spec)
m, d = medir_lab(pl)
print({k: (round(v) if isinstance(v, float) and abs(v) > 50 else (round(v, 3) if isinstance(v, float) else v)) for k, v in m.items()})
c = F.calcular(pl, d)
N = {}
R = d['R']; ny = 25; df = DF25; J = 25.0
def pv(x): return float((np.array(x, float)[:ny]*df).sum())
rows = []
for a, e in c['econ'].items():
    ing = pv(e['facturacion']) + pv(e['ahorro']); tr = pv(e['transf_salida']) - pv(e['transf_entrada'])
    cd = pv(e['costo_directo']); jo = pv(e['jornales'])*J; inv = pv(e['inversion'])
    rows.append((a, round(ing), round(tr), round(cd), round(jo), round(inv), round(ing+tr-cd-jo-inv), round(float(np.mean(np.array(e['jornales'])[15:25]))),
                 round(float(np.mean((np.array(e['facturacion'])+np.array(e['ahorro'])+np.array(e['transf_salida'])-np.array(e['transf_entrada'])-np.array(e['costo_directo']))[15:25]) / max(1e-9, np.mean(np.array(e['jornales'])[15:25]))), 1)))
rows.sort(key=lambda x: x[6])
print('%-6s %9s %8s %9s %9s %8s %9s %6s %7s' % ('act', 'VPingr', 'VPtr', 'VPcosto', 'VPjor25', 'VPinv', 'VPecon', 'jor/a', 'VA/jor'))
for x in rows: print('%-6s %9d %8d %9d %9d %8d %9d %6d %7.1f' % x)
sa = sum(x[6] for x in rows); print('suma actividades', sa)
# partidas no asignadas a actividades
it = {}
it['instalaciones y agua (inversión no de actividad)'] = -(pv(R['inversion']) - sum(pv(e['inversion']) for e in c['econ'].values()))
it['reposiciones'] = -pv(R['reposicion'])
it['mano de obra contratada no de actividad (comercial, teca)'] = None
jt = pv(R['jornales']) - sum(pv(e['jornales']) for e in c['econ'].values())
it['jornales no asignados x25'] = -jt*J
it['estructura'] = -pv(R['estructura']); it['coordinación y administración'] = -pv(R['coord'])
it['costo comercial y otros costos no asignados'] = -(pv(R['costos']) - sum(pv(e['costo_directo']) for e in c['econ'].values()))
it['ventas no asignadas (maíz, teca, otros)'] = pv(R['ventas']) - sum(pv(e['facturacion']) for e in c['econ'].values())
it['ahorro no asignado'] = pv(R['evitado']) - sum(pv(e['ahorro']) for e in c['econ'].values())
if 'ctc' in R: it['capital de trabajo comercial (ctc)'] = -pv(R['ctc'])
it.pop('mano de obra contratada no de actividad (comercial, teca)')
for k, v in it.items(): print('%-55s %9d' % (k, round(v)))
print('total recompuesto', round(sa + sum(it.values())), 'e25 modelo', round(m['e25']))
print('claves R', [k for k in R.keys()][:80])
print('---- conciliación exacta de partidas generales (VP 25 años, 10 %)')
act_jor = sum(np.array(e['jornales'], float) for e in c['econ'].values())
jm_tot = np.array(R['jor_hundidos']) + np.array(R['jor_contratados']) - np.array(R['com_fte'])*250.0
print('jornales jm - suma actividades (VP jornales):', round(pv(jm_tot - act_jor)))
gen = {}
gen['personal comercial (com_personal)'] = -pv(R['com_personal'])
gen['costo comercial (com_costo, con imprevistos)'] = -pv(np.array(R['com_costo'])*(1+G['imprev']))
gen['otros costos no asignados'] = -(pv(R['costos']) - sum(pv(e['costo_directo']) for e in c['econ'].values()) - pv(np.array(R['com_costo'])*(1+G['imprev'])))
gen['inversión comercial (camiones, locales, notificaciones)'] = -pv(R['com_inv'])
gen['reposición comercial'] = -pv(R['com_repo'])
gen['capital de trabajo comercial'] = -pv(R['ctc'])
inv_act = sum(pv(e['inversion']) for e in c['econ'].values())
gen['instalaciones fijas y agua'] = -(pv(R['inversion']) - inv_act - pv(R['com_inv']))
gen['reposiciones de actividades e instalaciones'] = -(pv(R['reposicion']) - pv(R['com_repo']))
gen['estructura'] = -pv(R['estructura']); gen['coordinación y administración'] = -pv(R['coord'])
gen['ventas no asignadas'] = pv(R['ventas']) - sum(pv(e['facturacion']) for e in c['econ'].values())
gen['teca: jornales x25'] = None
gen.pop('teca: jornales x25')
gen['jornales de jm fuera de actividades x25'] = -pv(jm_tot - act_jor)*25
tot = sa + sum(gen.values())
for k, v in gen.items(): print('%-55s %9d' % (k, round(v)))
print('actividades', sa, 'total', round(tot), 'modelo', round(m['e25']), 'dif', round(m['e25'] - tot))
print('com_inv en inversion?', round(pv(R['com_inv'])), 'com_fte reg', round(float(np.mean(np.array(R['com_fte'])[15:25])), 2), 'com_personal reg', round(float(np.mean(np.array(R['com_personal'])[15:25]))))
# instalaciones por partida
print('---- instalaciones fijas')
for k, y0 in pl['fix'].items():
    if y0 is None or k not in FIX: continue
    v = np.zeros(ny); v[int(y0)] += FIX[k]['c']
    for y in range(int(y0)+1, ny):
        if (y - y0) % FIX[k]['vida'] == 0: v[y] += FIX[k]['c']*0.7
    print('%-6s %-50s año %d costo %8d VP %8d' % (k, FIX[k].get('n', '')[:50], 2027 + int(y0), FIX[k]['c'], round(pv(v))))
for k, y0 in pl['wat'].items():
    if y0 is None or k not in WAT: continue
    print('%-6s agua año %d costo %8d' % (k, 2027 + int(y0), WAT[k]['c']))
json.dump(dict(m=m, act={x[0]: x[1:] for x in rows}, gen=gen), open('/home/claude/lab/desc_B300.json', 'w'), default=float)
