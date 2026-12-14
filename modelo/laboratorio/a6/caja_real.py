# Caja mensual detallada 2027-2030 y descomposición del efectivo externo hasta el mínimo. Uso: caja_det.py <plan.json> <salida.json>
import sys, json, os; sys.path.insert(0, '/home/claude/lab')
CAL = os.environ.get('CAL', 'q1')
from motor import *
spec, pl, r = cargar(sys.argv[1]); _es = json.loads(os.environ.get('ESTRES', '{}')); spec = dict(spec, **_es.get('spec', {})); preparar(spec, _es.get('st'))
d = simular(pl, detalle=True); R = d['R']; L = d['L']; nd = len(pl['b']['GUR'])
b = {a: np.array(list(pl['b'].get(a, [0]*ND)) + [0]*(S.NY-ND), float) for a in S.AK}
M = 12 * int(sys.argv[3]) if len(sys.argv) > 3 else 300; M0 = 12; cat = {k: np.zeros(M) for k in ('inv_actividades', 'inv_galpon', 'inv_obras', 'inv_agua', 'inv_comercial', 'inv_otras', 'reposiciones', 'costos_granos', 'costos_operativos', 'jornales_contratados', 'estructura', 'personal_comercial', 'capital_trabajo', 'ventas_cafe', 'ventas_miel', 'ventas_maiz', 'ventas_resto')}
inv_items = {}
for y in range(M // 12):
    o = y * 12
    items = []
    for a in S.AK:
        v = b[a][y] * A[a]['inv']
        if v > 0: items.append(('act_' + a, a, v))
        if a == 'POC' and G.get('poc_sec'):
            g = (secciones_poc(b[a])[y] - b[a][y]) * G['poc_sec']['m2_lote'] * G['poc_sec']['cg']
            if g > 0: items.append(('galpon', 'POC', g))
    for k in S.FK:
        if pl['fix'].get(k) == y: items.append(('obra_' + k, k, FIX[k]['c']))
    for k in S.WK:
        if pl['wat'].get(k) == y: items.append(('agua_' + k, k, WAT[k]['c']))
    if R['com_inv'][y] > 0: items.append(('comercial', 'com', R['com_inv'][y]))
    tot_inv = R['inversion'][y]; resid = tot_inv - sum(v for _, _, v in items)
    if abs(resid) > 1: items.append(('otras', 'otras', resid))
    inv_items[2027 + y] = {n: round(v) for n, _, v in items}
    for n, key, v in items:
        if y == 0 and G.get('calendario27', True):
            if n == 'galpon' or key == 'POC': ms = [(3, 4, 5, 0.5), (6, 7, 8, 0.5)] if key == 'POC' else [((3, 4, 5), 0.5), ((6, 7, 8), 0.5)]
            if key == 'POC': parts = [((3, 4, 5), 0.5), ((6, 7, 8), 0.5)]
            elif key == 'com': parts = [((6,), 1.0)]
            elif n.startswith('agua_'): parts = [((6, 7, 8, 9, 10, 11), 1.0)]
            elif key in S.Q1_27 or n == 'otras': parts = [((0, 1, 2), 1.0)]
            elif key in S.Q2_27: parts = [((3, 4, 5), 1.0)]
            else: parts = [((6, 7, 8, 9, 10, 11), 1.0)]
        elif CAL == 'real':   # calendario constructivo por tipo de obra: estación seca previa al arranque, pago a medida que se construye
            SEP_NOV = (-4, -3, -2); JUL_OCT = (-6, -5, -4, -3); JUN_OCT = (-7, -6, -5, -4, -3); JUL_SEP = (-6, -5, -4); NOV_DIC = (-2, -1); OCT_NOV = (-3, -2)
            if n == 'galpon' or key in ('POC', 'MAN', 'TOS', 'SALm', 'BOD', 'MOL', 'BEN', 'EXT', 'VIV', 'RIE'): parts = [(SEP_NOV, 1.0)]
            elif key in ('SIT', 'SIT2', 'CAM', 'PIL', 'SALA', 'MOL2'): parts = [(JUL_OCT, 1.0)]
            elif key in ('LAC', 'QUE', 'PRES', 'PRE'): parts = [(SEP_NOV, 1.0)]
            elif key in ('CHP', 'CHL', 'CHC', 'CHA'): parts = [(OCT_NOV, 1.0)]
            elif key == 'TIL': parts = [(JUN_OCT, 1.0)]
            elif n.startswith('agua_'): parts = [(JUL_SEP, 1.0)] if key.startswith('POZO') else [(JUN_OCT, 1.0)]
            elif key == 'com': parts = [(NOV_DIC, 1.0)]
            else: parts = [((0, 1, 2), 1.0)]   # animales, cultivos, guadúa y otras: primer trimestre, con las lluvias
        elif CAL == 'anual': parts = [(tuple(range(12)), 1.0)]
        elif CAL == 'seco_previo': parts = [((-7, -6, -5, -4, -3, -2), 1.0)]   # junio a noviembre del año anterior
        elif CAL == 'q2': parts = [((3, 4, 5), 1.0)]
        else: parts = [((0, 1, 2), 1.0)]
        c = 'inv_galpon' if n == 'galpon' else 'inv_actividades' if n.startswith('act_') else 'inv_obras' if n.startswith('obra_') else 'inv_agua' if n.startswith('agua_') else 'inv_comercial' if n == 'comercial' else 'inv_otras'
        for ms_, f in parts:
            for m in ms_: cat[c][o + m] -= v * f / len(ms_)
    rm_ = tuple(range(12)) if CAL == 'anual' else (-6, -5, -4, -3) if CAL == 'real' else (-7, -6, -5, -4, -3, -2) if CAL == 'seco_previo' else (3, 4, 5) if CAL == 'q2' else (0, 1, 2)
    for m in rm_: cat['reposiciones'][o + m] -= R['reposicion'][y] / len(rm_) if y > 0 else 0.0
    granos = ('MZP', 'MZL', 'MZB', 'ARR', 'LEG')
    cg = sum(L[a][y] * A[a]['cost'] for a in granos) * (1 + G['imprev']); cot = R['costos'][y] - cg
    for m, f in zip([0, 1, 4, 5], [.3, .3, .2, .2]): cat['costos_granos'][o + m] -= cg * f
    ini = 3 if y == 0 else 0
    for m in range(ini, 12): cat['costos_operativos'][o + m] -= cot / (12 - ini)
    tot = d['jm'][y]; cap = cap_hundido()
    for m in range(12): cat['jornales_contratados'][o + m] -= max(0.0, tot[m] - cap) * G['jornal']; cat['estructura'][o + m] -= (R['estructura'][y] + R['coord'][y]) / 12.0
    vmz = R['maiz_vend'][y] * G['p_maiz_v']; cat['ventas_maiz'][o + 6] += vmz
    vcafe = d['ing']['cafe'][y]; vmiel = d['ing']['miel'][y]
    for m in (7, 8, 9): cat['ventas_cafe'][o + m] += vcafe / 3.0
    for m in (8, 9, 10, 11): cat['ventas_miel'][o + m] += vmiel / 4.0
    resto = R['ventas'][y] - vmz - vcafe - vmiel; iv = 7 if (y == 0 and G.get('calendario27', True)) else ini
    for m in range(iv, 12): cat['ventas_resto'][o + m] += resto / (12 - iv)
    mc_ = 6 if (y == 0 and G.get('calendario27', True)) else 0
    for m in range(mc_, 12): cat['personal_comercial'][o + m] -= R['com_personal'][y] / (12 - mc_)
    for m in range(iv, 12): cat['capital_trabajo'][o + m] -= R['ctc'][y] / (12 - iv)
tot = sum(cat.values()); ac = np.cumsum(tot); cm = caja_mensual(pl, meses=M); ref = np.cumsum(np.array(cm['unidad']))
i = int(np.argmin(ac)); print('mínimo reconstruido', round(float(ac[i])), 'mes', i, '(%d-%02d)' % (2027 + i // 12, i % 12 + 1), '| motor', round(float(ref.min())), 'mes', int(np.argmin(ref)))
desc = {k: round(float(v[:i + 1].sum())) for k, v in cat.items()}
print('descomposición hasta el mínimo', desc, 'suma', round(sum(desc.values())))
trim = {('%d-T%d' % (2027 + q // 4, q % 4 + 1)): {k: round(float(v[3*q:3*q+3].sum())) for k, v in cat.items() if abs(v[3*q:3*q+3].sum()) > 1} for q in range(M // 3)}
ventas_por_prod = {p: [round(float(d['ing'][p][y])) for y in range(5)] for p in d['ing'] if max(d['ing'][p][:5]) > 1}
prod_ini = {a: 2027 + next(y for y in range(nd) if sum(pl['b'][a][:y+1]) > 1e-6) for a in pl['b'] if sum(pl['b'][a]) > 1e-6}
obras = {k: 2027 + v for k, v in pl['fix'].items() if v is not None}
ocio = {}
for k, yk in pl['fix'].items():
    if yk is None: continue
    req = [a for a in FIX[k].get('req', []) if a in prod_ini]
    if req:
        y1 = min(prod_ini[a] for a in req)
        prim = min((2027 + y for y in range(10) for a in req for p, q in A[a].get('out', {}).items() if q > 0 and p in d['prod'] and d['prod'][p][y] > 1e-6), default=None)
        ocio[k] = dict(obra=2027 + yk, actividad=y1, primera_produccion=prim, costo=round(FIX[k]['c']))
vacas = {a: dict(unidades=[round(x, 2) for x in pl['b'][a][:5]], inv_unidad=round(A[a]['inv'])) for a in ('VAS', 'VAK', 'VAB', 'VASr', 'VAKr') if a in pl['b'] and sum(pl['b'][a]) > 0}
cerdas = (pl.get('com') or {}).get('cerdas_compradas')
out = dict(minimo=float(ac[i]), mes=i, motor=float(ref.min()), desc=desc, trimestres=trim, inversiones=inv_items, ventas=ventas_por_prod, inicio=prod_ini, obras=obras, ocio=ocio, vacas=vacas, cerdas=cerdas,
           cxc=[round(float(x)) for x in R['cxc'][:5]], ctc=[round(float(x)) for x in R['ctc'][:5]], mensual={k: [round(float(x)) for x in v] for k, v in cat.items()}, acum=[round(float(x)) for x in ac])
json.dump(out, open(sys.argv[2], 'w'), indent=0)
ref_ = np.array(ref); print('dif max mensual acumulada', round(float(np.abs(ac - ref_).max())), 'reposiciones totales', round(float(-cat['reposiciones'].sum())), 'capital de trabajo', round(float(-cat['capital_trabajo'].sum())))
print('acumulado por trimestre', [round(float(ac[3*q+2])) for q in range(M // 3)])
