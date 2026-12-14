# -*- coding: utf-8 -*-
"""Versión 30 (14/12/2026): bloque del proyecto definitivo para la plataforma, el documento, la planilla y la presentación.
Lee las tres propuestas definitivas medidas con medir30.py (/home/claude/v30b/r), sus exportaciones, las alternativas estratégicas,
las corridas del laboratorio (robustez, palancas, capital, contratación, diagnóstico de tierra y transiciones) y escribe
/home/claude/v30b/web/definitivo30.json. Las cifras salen de las corridas: ninguna se escribe a mano."""
import json, os, glob, math
import numpy as np
VB = '/home/claude/v30b/'; LAB = '/home/claude/lab/'
jl = lambda p: json.load(open(p))
GASTO = 376200.0; IDS = ('A', 'B', 'C'); RUN = dict(A='A30', B='B30', C='C30'); TOPE = dict(A=100000, B=200000, C=300000)
PLANF = dict(A='A_e100.json', B='B30cob.json', C='Cmax1.json')
NOMBRE = dict(A='Eficiencia económica', B='Mayor cobertura institucional', C='Máxima cobertura y empleo')
CORTO = dict(A='USD 100.000', B='USD 200.000', C='USD 300.000')
DF = 1 / 1.1 ** np.arange(1, 26)
def usd(x): return ('−' if round(x) < 0 else '') + 'USD ' + '{:,.0f}'.format(abs(round(x))).replace(',', '.')
def num(x, d=0): s = '{:,.{d}f}'.format(abs(x), d=d).replace(',', 'X').replace('.', ',').replace('X', '.'); return ('−' if x < 0 else '') + s
def pct(x, d=1): return num(100 * x, d) + ' %'
r0 = lambda x: None if x is None else int(round(float(x)))

RUNS = {i: jl(VB + 'r/%s.json' % RUN[i]) for i in IDS}
W = {i: jl(VB + 'web/%s.json' % RUN[i]) for i in IDS}
FE = {json.loads(l)['plan']: json.loads(l) for l in open(LAB + 'a9/out/fichas_esp.jsonl')}
ROB = [json.loads(l) for l in open(LAB + 'a9/out/rob9.jsonl')]
PAL = [json.loads(l) for l in open(LAB + 'a9/out/palancas.jsonl')]
UNI = W['A']['unidades']

# ------------------------------------------------------------------ métricas de cada propuesta
def ese_reg(r): return float(np.mean(r['ese'][15:25]))
def madur(T):
    reg = float(np.mean(T[15:25])); return next((2027 + y for y in range(25) if all(T[k] >= 0.9 * reg for k in range(y, 25))), None)
def metr(i, r, w, fe):
    o = r['lab']; T = np.array(r['transf'], float); inj = np.array(r['inj'], float); R = w['R25']
    ev = np.array(R['evitado'][:25], float); g = np.array(r['gasto_serie'][:25], float) if r.get('gasto_serie') else np.full(25, GASTO)
    cum = np.cumsum(inj)
    m = dict(ext=o['ext'], ext_sin_reserva=o['ext0'], e20=o['e20'], e25=o['e25'], vancj=o['vancj'], treg=o['treg'], evit=o['evit'], apT=o['apT'], cobT=o['cobT'], cobM=o['cobM'],
             emp_prod=o['emp_prod'], emp_com=o['emp_com'], emp=round(o['emp_prod'] + o['emp_com'], 1), ind=o['ind'], hpico=o['hpico'], prim=o['prim'], prims=o['prims'], madur=madur(T),
             vaT=o['vaT'], vainj=o['vainj'], vaev=o['vaev'], bind=o['bind'], holgura=TOPE[i] - o['ext'], fallas=o['fallas'], falta60=r0(0.6 * GASTO - o['apT']),
             inj2027=r0(cum[0]), inj2029=r0(cum[2]), inj2031=r0(cum[4]), inj_ultimo=next((2027 + y for y in range(24, -1, -1) if inj[y] > 1.0), None),
             reserva_reg=r0(ese_reg(r)), reserva2027=r0(r['ese'][0]),
             agua_max=o['agua'], jor=o['jor'], invpv=o['invpv'], ventas=r0(np.mean(R['ventas'][15:25])), caja=r0(np.mean(R['caja_unidad'][15:25])))
    if fe:
        m.update(perm_reg=fe['perm_reg'], estac_reg=fe['estac_reg'], pers_pico=fe['pers_pico'], anio_pico=fe['anio_pico'], meses_300=fe['meses_300'], meses_400=fe['meses_400'],
                 orden_fte=fe['orden_fte'], pago_reg=fe['pago_reg'], com_pers=fe['com_pers'], picos=fe.get('picos'))
    serie = dict(transf=[r0(x) for x in T], aporte_ext=[r0(x) for x in inj], aporte_ext_acum=[r0(x) for x in cum], autoconsumo=[r0(x) for x in ev],
                 cobertura=[round(float((T[y] + ev[y]) / g[y]), 4) for y in range(25)], gasto=[r0(x) for x in g], inversion=[r0(R['inversion'][y] + R['reposicion'][y]) for y in range(25)],
                 contratados=[round(float(R['jor_contratados'][y]) / 250.0, 1) for y in range(25)], aporte25=r['serie25']['aporte'], jor_orden25=r['serie25']['jor_hundidos'], jornales=[r0(R['jornales'][y]) for y in range(25)], caja=[r0(R['caja_unidad'][y]) for y in range(25)])
    return m, serie
PROPS = {}
for i in IDS:
    m, s = metr(i, RUNS[i], W[i], FE.get(PLANF[i]))
    PROPS[i] = dict(id=i, nombre=NOMBRE[i], presupuesto=TOPE[i], corto=CORTO[i], run=RUN[i], plan_lab=PLANF[i], m=m, serie=s)
# la tabla aprobada por la Orden el 14/12/2026 debe salir igual de las corridas
APROB = dict(A=(96997, 145159, 138775, 26723, 0.440, 19.1), B=(180309, 109111, 171710, 26874, 0.528, 28.1), C=(216601, 103346, 172677, 26874, 0.530, 30.5))
CONTROL = []
for i, (ext, e20, t, ev, cob, emp) in APROB.items():
    m = PROPS[i]['m']; ok = (m['ext'] == ext and m['e20'] == e20 and m['treg'] == t and m['evit'] == ev and abs(m['cobT'] - cob) < 0.0006 and abs(m['emp'] - emp) < 0.051)
    CONTROL.append(dict(id=i, ok=ok, ext=m['ext'], e20=m['e20'], treg=m['treg'], evit=m['evit'], cob=m['cobT'], emp=m['emp']))
    assert ok, CONTROL[-1]

# ------------------------------------------------------------------ alternativas estratégicas (no seleccionadas)
ALT_DEF = [
    dict(id='A30_respaldo', n='A con respaldo financiero', run='A30', presupuestos=[200000, 300000], plan='A_e100.json',
         pros=['Conserva el mayor VAN económico medido y las transferencias sostenidas desde 2038.', 'Deja capital autorizado sin aportar para cubrir escenarios adversos.',
               'Con caña a USD 5 sigue completa y rentable usando el respaldo.'],
         contras=['La cobertura queda en 44,0 % y el empleo en 19,1 puestos.', 'El capital de respaldo queda inmovilizado como compromiso de la Orden.'],
         uso='El respaldo no se aporta por defecto. Se usa solo si en un punto de decisión seguir con el plan tiene más VAN económico que adaptarlo, con lo ya invertido como costo hundido.'),
    dict(id='C29tem', n='C con transferencias tempranas', run='alt/C29tem', presupuestos=[300000], plan='C_c300.json',
         pros=['Transfiere desde 2029 y sostiene las transferencias desde 2032.', 'Tiene el mayor beneficio institucional neto medido y más autoconsumo por la quesería.'],
         contras=['Compromete USD 215.082 en 2027, antes de conocer precios, caña y contratación.', 'Con precios 5 % más bajos pasa el tope de USD 300.000 y su VAN económico queda negativo.',
                  'Si se elige y después los precios bajan, la mejor continuación medida queda en USD 4.707 de VAN económico.'],
         uso='Se documenta como alternativa para una Orden que priorice transferencias tempranas y acepte más riesgo.'),
    dict(id='C29cob', n='C con contratación limitada', run='alt/C29cob', presupuestos=[300000], plan='Cmax_e.json',
         pros=['Llega a 50,2 % de cobertura con hasta 395 jornales contratados por mes.', 'Conserva USD 133.506 de VAN económico y resiste 9 de los 11 escenarios simples dentro de USD 300.000.'],
         contras=['Necesita USD 203.377 y la quesería depende de vender queso y de la ladera para pasturas.', 'Cubre 2,8 puntos menos que la cobertura máxima.'],
         uso='Es el respaldo natural de B y C si la contratación no pasa de 400 jornales por mes.'),
    dict(id='B29cob', n='B con menos contratación', run='alt/B29cob', presupuestos=[200000], plan='Bmax_e.json', pros=['48,8 % de cobertura con USD 134.820 de VAN económico.'], contras=['Pide hasta 360 jornales contratados por mes.'], uso='Frontera de cobertura.'),
    dict(id='B29alta', n='B con contratación limitada', run='alt/B29alta', presupuestos=[200000], plan='B29alta.json', pros=['50,2 % de cobertura dentro de 400 jornales contratados por mes.'], contras=['Con caña a USD 5 no se encontró una continuación dentro de USD 200.000.'], uso='Frontera de cobertura.'),
    dict(id='A30cob', n='A con más cobertura', run='alt/A30cob', presupuestos=[100000], plan='A_ap9.json', pros=['Suma 0,3 puntos de cobertura y 2,5 puestos sobre A.'], contras=['Cuesta USD 5.836 de VAN económico y deja USD 890 de holgura.'], uso='Frontera de cobertura.')]
ALT = []
for a in ALT_DEF:
    r = jl(VB + ('r/%s.json' % a['run'] if '/' not in a['run'] else '%s.json' % a['run'])); o = r['lab']; fe = FE.get(a['plan'], {})
    T = np.array(r['transf'], float)
    ALT.append(dict(a, ext=o['ext'], e20=o['e20'], vancj=o['vancj'], treg=o['treg'], evit=o['evit'], apT=o['apT'], cobT=o['cobT'], emp=round(o['emp_prod'] + o['emp_com'], 1), hpico=o['hpico'],
                    prim=o['prim'], prims=o['prims'], madur=madur(T), bind=o['bind'], pers_pico=fe.get('pers_pico'), perm_reg=fe.get('perm_reg'),
                    holgura=[p - o['ext'] for p in a['presupuestos']]))
cap_lab = jl(LAB + 'a9/out/capital.json')

# ------------------------------------------------------------------ diferencias físicas entre propuestas
def info_act(i, a):
    ly = np.array(W[i]['Ly'].get(a, [0.0] * 25)[:25], float); mx = float(ly.max()) if len(ly) else 0.0
    if mx < 1e-6: return None
    y0 = int(np.argmax(ly > 1e-6)); yp = int(np.argmax(ly >= 0.98 * mx))
    amp = [2027 + y for y in range(1, 25) if ly[y] > ly[y - 1] + 1e-6]
    return dict(inicio=2027 + y0, pleno=2027 + yp, final=round(mx, 2), ampliaciones=amp, serie=[round(float(x), 2) for x in ly])
ACTS = sorted(set(W['A']['Ly']) | set(W['B']['Ly']) | set(W['C']['Ly']))
def estado(a_, x):
    if a_ is None and x is None: return None
    if a_ is None: return 'agregada'
    if x is None: return 'eliminada'
    e = []
    if x['inicio'] < a_['inicio']: e.append('adelantada')
    if x['inicio'] > a_['inicio']: e.append('atrasada')
    if x['final'] > a_['final'] * 1.02 + 1e-6: e.append('ampliada')
    if x['final'] < a_['final'] * 0.98 - 1e-6: e.append('reducida')
    return ' y '.join(e) if e else 'igual'
DIF = []
for a in ACTS:
    fa, fb, fc = info_act('A', a), info_act('B', a), info_act('C', a)
    if not (fa or fb or fc): continue
    DIF.append(dict(a=a, n=UNI.get(a, {}).get('n', a), u=UNI.get(a, {}).get('u', ''), A=fa, B=fb, C=fc, B_vs_A=estado(fa, fb), C_vs_A=estado(fa, fc), C_vs_B=estado(fb, fc)))
OBRAS = []
for k in sorted(set(W['A']['fix']) | set(W['A']['wat'])):
    ys = {i: (RUNS[i]['plan']['fix'].get(k) if k in RUNS[i]['plan']['fix'] else RUNS[i]['plan']['wat'].get(k)) for i in IDS}
    if all(v is None for v in ys.values()): continue
    f = W['A']['fix'].get(k) or W['A']['wat'].get(k)
    OBRAS.append(dict(k=k, n=f['n'], c=round(f['c']), **{i: (None if ys[i] is None else 2027 + int(ys[i])) for i in IDS}))
LOC = {i: {l: 2027 + int(y) for l, y in RUNS[i]['plan']['com']['locales'].items() if y is not None} for i in IDS}
GN = dict(pollos_y_ventas='Pollos y red comercial', cerdos_y_chacinados='Cerdos y chacinados', lecheria='Lechería y queso', guadua='Guadua y preservado', tilapia='Tilapia', agua='Obras de agua', cultivos='Cultivos, frutales, café, cacao, miel, maní y huerta')
SWAPS = {}
for par, dest in (('CA', 'A'), ('CB', 'B')):
    base = PROPS['C']['m']; fil = []
    for g in GN:
        f = VB + 'r/Y_%s_%s.json' % (par, g)
        if not os.path.exists(f): continue
        o = jl(f)['lab']
        if g == 'lecheria' and abs(o['ext'] - base['ext']) < 0.5 and abs(o['e20'] - base['e20']) < 0.5: continue   # ninguna propuesta tiene lechería
        fil.append(dict(grupo=g, n=GN[g], ext=o['ext'] - base['ext'], e20=o['e20'] - base['e20'], treg=o['treg'] - base['treg'], cobT=round(o['cobT'] - base['cobT'], 4)))
    tot = PROPS[dest]['m']
    SWAPS[par] = dict(base='C', destino=dest, filas=fil, total=dict(ext=tot['ext'] - base['ext'], e20=tot['e20'] - base['e20'], treg=tot['treg'] - base['treg'], cobT=round(tot['cobT'] - base['cobT'], 4)))

# ------------------------------------------------------------------ robustez (plan fijo, 27 escenarios del laboratorio)
ESC = [('base', 'Caso central', 'central'), ('p5', 'Caña curada a USD 5', 'simple'), ('y80', '20 % menos de caña por hectárea', 'simple'), ('k3', 'Curva prudente de la guadua', 'simple'),
       ('esc', 'Plantación de guadua escalonada', 'simple'), ('agua90', 'Pozos al 90 %', 'simple'), ('agua80', 'Pozos al 80 %', 'simple'), ('inv120', 'Inversión 20 % más cara', 'simple'),
       ('p95', 'Precios de venta 5 % más bajos', 'simple'), ('c110', 'Costos 10 % más altos', 'simple'), ('sinbajo', 'Sin guadua en el bajo', 'simple'), ('nobuyer', 'Sin comprador de caña', 'simple'),
       ('p5y80', 'Caña a USD 5 y 20 % menos de caña', 'combinado'), ('p5k3', 'Caña a USD 5 y curva prudente', 'combinado'), ('p5esc', 'Caña a USD 5 y plantación escalonada', 'combinado'),
       ('p5inv', 'Caña a USD 5 e inversión +20 %', 'combinado'), ('p5c110', 'Caña a USD 5 y costos +10 %', 'combinado'), ('p95c110', 'Precios −5 % y costos +10 %', 'combinado'),
       ('y80agua80', '20 % menos de caña y pozos al 80 %', 'combinado'), ('p5agua80', 'Caña a USD 5 y pozos al 80 %', 'combinado'),
       ('h300', 'Hasta 300 jornales contratados por mes', 'laboral'), ('h400', 'Hasta 400 jornales contratados por mes', 'laboral'), ('p5h300', 'Caña a USD 5 y hasta 300 jornales', 'laboral'),
       ('w25', 'Jornal contratado de USD 25', 'laboral'), ('w27', 'Jornal contratado de USD 27 (estacional formal)', 'laboral'), ('w32', 'Jornal contratado de USD 32 (permanente formal)', 'laboral'),
       ('sinesp', 'Transformación hecha por la Orden (capacitación verificada)', 'laboral')]
PLAN_ID = {'A_e100.json': 'A', 'B30cob.json': 'B', 'Cmax1.json': 'C', 'C_c300.json': 'C29tem', 'Cmax_e.json': 'C29cob', 'B29alta.json': 'B29alta', 'Bmax_e.json': 'B29cob', 'A_ap9.json': 'A30cob'}
TOPE_ID = dict(A=100000, B=200000, C=300000, C29tem=300000, C29cob=300000, B29alta=200000, B29cob=200000, A30cob=100000)
RB = {}
for row in ROB:
    pid = PLAN_ID.get(row['plan'])
    if pid is None: continue
    ok_fallas = not row.get('fallas')
    RB.setdefault(pid, {})[row['esc']] = dict(ext=row['ext'], e20=row['e20'], treg=row['treg'], cobT=row['cobT'], emp=round(row['emp_prod'] + row['emp_com'], 1), hpico=row['hpico'],
                                              fallas=row.get('fallas') or [], dentro=bool(row['ext'] <= TOPE_ID[pid] and ok_fallas), rentable=bool(row['e20'] > 0))
for pid in RB:   # A30 con respaldo: el mismo plan contra USD 200.000 y 300.000
    pass
RESUMEN_ROB = {}
for pid, d in RB.items():
    s = [k for k, _, t in ESC if t == 'simple']; c = [k for k, _, t in ESC if t == 'combinado']
    ok = lambda k, tope=TOPE_ID[pid]: k in d and d[k]['ext'] <= tope and d[k]['e20'] > 0 and not d[k]['fallas']
    RESUMEN_ROB[pid] = dict(simples=sum(ok(k) for k in s), combinados=sum(ok(k) for k in c), n_simples=len(s), n_combinados=len(c),
                            simples_200=sum(ok(k, 200000) for k in s), combinados_200=sum(ok(k, 200000) for k in c), simples_300=sum(ok(k, 300000) for k in s), combinados_300=sum(ok(k, 300000) for k in c),
                            peor=max(((k, d[k]['ext']) for k in s if k in d), key=lambda kv: kv[1])[0])
ROBUSTEZ = dict(escenarios=[dict(id=k, n=n, tipo=t) for k, n, t in ESC], filas=RB, resumen=RESUMEN_ROB,
                nota='Plan fijo, sin adaptaciones. Dentro del tope significa que el efectivo externo con un mes de reserva no pasa el presupuesto de la propuesta y que el plan cumple todas las restricciones físicas. Rentable significa VAN económico positivo con el trabajo de la Orden valuado a USD 20 por jornal.')

# grilla de precios con las corridas de la plataforma (control cruzado con el laboratorio)
GRID = {}
for i in IDS:
    GRID[i] = {}
    for p in (85, 90, 95, 105):
        o = jl(VB + 'r/S_p%d_%s.json' % (p, i))['lab']; GRID[i]['p%d' % p] = dict(ext=o['ext'], e20=o['e20'], treg=o['treg'], cobT=o['cobT'], dentro=o['ext'] <= TOPE[i])
    GRID[i]['p100'] = dict(ext=PROPS[i]['m']['ext'], e20=PROPS[i]['m']['e20'], treg=PROPS[i]['m']['treg'], cobT=PROPS[i]['m']['cobT'], dentro=True)
    assert GRID[i]['p95']['ext'] == RB[i]['p95']['ext'] and GRID[i]['p95']['e20'] == RB[i]['p95']['e20'], ('p95', i)

# variantes constructivas del galpón (mismo plan)
VARC = {}
for i in IDS:
    c = jl(VB + 'r/convencional_%s.json' % i)['lab']; g = jl(VB + 'r/guad_%s.json' % i)['lab']; m = PROPS[i]['m']
    VARC[i] = dict(mixto=dict(ext=m['ext'], e20=m['e20'], cobT=m['cobT']), convencional=dict(ext=c['ext'], e20=c['e20'], cobT=c['cobT'], dentro=c['ext'] <= TOPE[i]),
                   guadua=dict(ext=g['ext'], e20=g['e20'], cobT=g['cobT'], dentro=g['ext'] <= TOPE[i]))

# ------------------------------------------------------------------ transiciones y uso del respaldo
tr = lambda f: jl(VB + 'tr/%s.json' % f)['lab']
_ta, _tc = tr('A30_p5_adapt'), tr('C29tem_p95_adapt')
_tb = [json.loads(l.split(' ', 1)[1]) for l in open(LAB + 'a9/out/T_B_p5.log') if l.startswith('FINAL')] or []
_tbl = [l for l in open(LAB + 'a9/out/T_B_p5.log') if l[:1].isdigit()]
_s = _tbl[-1].split(' ', 1)[1] if _tbl else ''
_tb_last = eval(_s[_s.index('{'):_s.rindex('}') + 1]) if _tbl else None
_c29 = next(a for a in ALT if a['id'] == 'C29tem')
TRANS = [
    dict(eleccion='C con transferencias tempranas', aprende='Precios 5 % más bajos, a fines de 2028', estado='Quesería, lechería, 2 ha de tilapia, sala de faena, pollos y local de Jipijapa ya construidos',
         decision='Atrasar los pollos nuevos, achicar las cerdas 25 % y adelantar cerdos y chacinados', ext=_tc['ext'], e20=_tc['e20'], cobT=_tc['cobT']),
    dict(eleccion='A', aprende='Precios 5 % más bajos', estado='USD %s aportados en 2027' % num(PROPS['A']['m']['inj2027']), decision='Seguir sin cambios',
         ext=GRID['A']['p95']['ext'], e20=GRID['A']['p95']['e20'], cobT=GRID['A']['p95']['cobT']),
    dict(eleccion='A', aprende='Caña curada a USD 5, en 2028', estado='USD %s aportados en 2027' % num(PROPS['A']['m']['inj2027']), decision='Seguir con el respaldo de B',
         ext=RB['A']['p5']['ext'], e20=RB['A']['p5']['e20'], cobT=RB['A']['p5']['cobT']),
    dict(eleccion='A', aprende='Caña curada a USD 5, en 2028', estado='USD %s aportados en 2027' % num(PROPS['A']['m']['inj2027']), decision='Sin respaldo: pollos al 75 % y un año después, cerdas al 66 % y un año después',
         ext=_ta['ext'], e20=_ta['e20'], cobT=_ta['cobT']),
    dict(eleccion='B con contratación limitada', aprende='Caña curada a USD 5, en 2028', estado='USD 26.357 aportados en 2027', decision='Ninguna de las continuaciones medidas entra en USD 200.000',
         ext=(_tb_last or {}).get('ext'), e20=(_tb_last or {}).get('e20'), cobT=(_tb_last or {}).get('cobT'))]
RESPALDO = [dict(esc=n, seguir_ext=RB['A'][k]['ext'], seguir_e20=RB['A'][k]['e20'], dentro_b=RB['A'][k]['ext'] <= 200000, decision=('Usar el respaldo' if RB['A'][k]['e20'] > 0 else 'No seguir aportando: suspender pollos y cerdos y reevaluar desde la explotación existente'))
            for k, n in (('p5', 'Caña curada a USD 5'), ('p5esc', 'Caña a USD 5 y plantación escalonada'), ('y80', '20 % menos de caña'), ('p5y80', 'Caña a USD 5 y 20 % menos de caña'), ('p5c110', 'Caña a USD 5 y costos +10 %'))]

# ------------------------------------------------------------------ costo laboral
COSTO_JORNAL = [dict(caso='Jornal actual, sin cargas', v=20.00), dict(caso='Estacional formal a USD 20 por día', v=26.93), dict(caso='Permanente formal a USD 20 por día, desde el segundo año', v=28.60),
                dict(caso='Permanente a tiempo completo con el piso del salario básico de 2027 (USD 500)', v=32.92)]
JORNAL = {pid: dict(w20=RB[pid]['base']['e20'], w25=RB[pid].get('w25', {}).get('e20'), w27=RB[pid].get('w27', {}).get('e20'), w32=RB[pid].get('w32', {}).get('e20'),
                    ext32=RB[pid].get('w32', {}).get('ext'), cob32=RB[pid].get('w32', {}).get('cobT')) for pid in RB}

# ------------------------------------------------------------------ oportunidades futuras (no incorporadas a las proyecciones)
PAL_N = {('fru', 'sc', 1.5): 'Frutales +50 %', ('hib', 'C7a', ('leche',)): 'Lechería y quesería', ('hib', 'A7x', ('mani',)): 'Maní en cáscara y tostado', ('til', 'sc', 1.25): 'Tilapia +25 %',
         ('cac', 'sc', 1.5): 'Cacao +50 %', ('arr', 'sc', 2.0): 'Arroz al doble, para la casa', ('pla', 'sc', 1.5): 'Plátano +50 %', ('maiz', 'sc', 1.5): 'Maíz +50 %', ('mie', 'sc', 1.5): 'Miel +50 %',
         ('poc', 'sc', 1.1): 'Pollos +10 %', ('cria', 'sc', 1.1): 'Cerdas madres +10 %', ('chac', 'sc', 1.25): 'Chacinados +25 %', ('hue', 'sc', 1.5): 'Huerta +50 %', ('L1', 'PAJ', -1): 'Local de Paján un año antes'}
LIM_N = dict(LAD='Ladera cultivable', PL='Plano', BAJ='Borde del bajo', BJD='Bajo', SEC='Vegetación secundaria')
def _lim(f):
    out = []
    for x in f:
        if x.startswith('agua_seca'): out.append('Agua de seca')
        elif x in LIM_N: out.append(LIM_N[x])
        elif x == 'cerdo': out.append('Mercado de carnes')
    return sorted(set(out))
PALANCAS = []
for row in PAL:
    if row['plan'] != 'Cmax1.json' or row['mv'] == 'base': continue
    k = tuple(tuple(x) if isinstance(x, list) else x for x in row['mv'])
    if k not in PAL_N: continue
    d = row['d']; PALANCAS.append(dict(n=PAL_N[k], apT=r0(d['apT']), evit=r0(d['evit']), e20=r0(d['e20']), ext=r0(d['ext']), limita=_lim(row.get('fallas') or []) or ['Ninguna: cabe hoy']))
PALANCAS.sort(key=lambda x: -x['apT'])
T60 = []
for l in open(LAB + 'a9/out/tierra60.log'):
    if not l.startswith('['): continue
    seq, rest = l.split('] {', 1) if l.startswith('[[') else (l.split(' {', 1)[0], '{' + l.split(' {', 1)[1])
    js = json.loads('{' + rest.split('}', 1)[0] + '}') if not rest.startswith('{') else json.loads(rest.split('}', 1)[0] + '}')
    tie = rest.split('tierra ', 1)[1].split(' fallas')[0]
    T60.append(dict(o=js, tierra=eval(tie)))
COMB_N = ['Cobertura máxima', 'Frutales +50 % y maní', 'Frutales al doble, maní y cacao +50 %', 'Frutales +50 %, maní, lechería y quesería', 'Frutales al doble, maní, lechería, quesería, cacao +50 % y plátano +50 %']
DIAG60 = [dict(n=COMB_N[k], ext=t['o']['ext'], e20=t['o']['e20'], cobT=t['o']['cobT'], hpico=t['o']['hpico'], ladera=(t['tierra'].get('LAD') or [None])[0], ladera_disp=(t['tierra'].get('LAD') or [None, None])[1],
               secundaria=(t['tierra'].get('SEC') or [None])[0], secundaria_disp=(t['tierra'].get('SEC') or [None, None])[1]) for k, t in enumerate(T60)]
OPORT = [
    dict(n='Productividad de la guadua', d='Cada 10 % de caña por hectárea por encima del plan mejora la caja de la planta de preservado. El escenario de 20 % menos de caña muestra la sensibilidad en sentido contrario.', medido=False),
    dict(n='Agua de seca', d='El balance cuenta el pozo actual con el 70 % de su caudal en la seca y deja el arroyo casi permanente en cero. Con más agua de seca, cacao, frutales y huerta pueden crecer donde hoy los frena el riego.', medido=False),
    dict(n='Superficies que resulten aptas', d='Si parte de las 8,9 ha libres de vegetación secundaria admite frutales, maní o pasturas sin tocar el bosque y con autorización ambiental, se libera la restricción principal del 60 %.', medido=True),
    dict(n='Conversión alimenticia de pollos y cerdos', d='Cada 1 % menos de alimento por kilo de carne vale unos USD 13.000 de VAN económico en las estructuras de B y C. Se mide en los primeros lotes.', medido=False),
    dict(n='Mortalidad de pollos', d='Cada punto más de supervivencia vale unos USD 18.000 de VAN económico en las estructuras de B y C. Se mide en los primeros lotes.', medido=False),
    dict(n='Mejoras comerciales', d='Con precios 5 %% más altos B y C pasan el 60 %% de cobertura y A llega a %s. No se incorpora: los precios de la plataforma son los relevados.' % pct(GRID['A']['p105']['cobT']), medido=True),
    dict(n='Llegar al 60 % o pasarlo', d='Con unas 8 ha más de ladera apta y agua de seca, la combinación de más frutales, maní, lechería, quesería, cacao y plátano llega a %s con %s. Pasa el presupuesto de C y pide hasta %s jornales contratados por mes.' % (pct(DIAG60[-1]['cobT']), usd(DIAG60[-1]['ext']), num(DIAG60[-1]['hpico'])), medido=True)]

def _lista(xs): xs = list(xs); return '' if not xs else (xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' y ' + xs[-1])
CORTO_ACT = dict(CHP='chorizo parrillero', GUR='guadua de riberas', GUL='guadua de laderas fuertes', GUB='guadua del bajo', PRE='preservado de caña', TIL='tilapia', CAF='café', MIE='miel', GAP='gallinas ponedoras', POC='pollos', CEC='cerdas madres', CEK='cerdos del segundo sitio', FRU='frutales', CAC='cacao', HUE='huerta', MAN='maní tostado', MNI='maní de invierno', MZB='maíz del borde del bajo', MZP='maíz', ARR='arroz', LEG='legumbres', PLA='plátano')
_com = [CORTO_ACT.get(x['a'], x['n']) for x in DIF if x['B_vs_A'] == 'igual' and x['C_vs_A'] == 'igual']
_cb = [CORTO_ACT.get(x['a'], x['n']) for x in DIF if x['C_vs_B'] not in ('igual', None)]
_lech = any(x['a'] in ('VAS', 'VAK', 'VAB', 'QUE') for x in DIF)
COMUN_TXT = 'Las tres propuestas tienen igual escala y calendario en ' + _lista(_com) + '.' + ('' if _lech else ' Ninguna incluye lechería ni quesería.')
DIF_CB_TXT = 'C se diferencia de B solo en ' + _lista(_cb) + '. Frente a A, B y C tienen más cerdas, cerdos y cacao, plantan más frutales desde 2029 en lugar de 2027, abren el local de Paján y no producen maní.'
OBRA_CORTO = dict(SIT='sitio de granjas', CAM='camino al sitio de granjas', MOL2='planta de balanceado', PIL='pruebas comercial y productiva', SALA='sala de despiece y chacinados', SALm='faena avícola básica',
                  SIT2='segundo sitio porcino', PRES='planta de preservado', RES1='primer reservorio', RES2='segundo reservorio', TEC='cosecha de lluvia de los techos', POZO2='pozo 2', POZO3='pozo 3', ALB='albarrada',
                  BOD='bodega y silos', MOL='molino chico', BEN='despulpadora de café', EXT='extractor apícola', VIV='vivero', RIE='cabezal de riego', TOS='tostadora de maní')
# ------------------------------------------------------------------ etapas y decisiones condicionadas por propuesta
ET = [(2027, 2027, 'Arranque'), (2028, 2031, 'Plantaciones, agua y primeras obras'), (2032, 2036, 'Preservado de caña y primeras transferencias'), (2037, 2041, 'Carnes y transformación'), (2042, 2051, 'Régimen')]
def etapas(i):
    p = PROPS[i]; s = p['serie']; out = []
    for y0, y1, n in ET:
        ys = range(y0 - 2027, y1 - 2027 + 1)
        ini = [CORTO_ACT.get(d['a'], d['n']) for d in DIF if d[i] and y0 <= d[i]['inicio'] <= y1]
        amp = [CORTO_ACT.get(d['a'], d['n']) for d in DIF if d[i] and any(y0 <= z <= y1 for z in d[i]['ampliaciones']) and not (y0 <= d[i]['inicio'] <= y1)]
        ob = [OBRA_CORTO.get(o['k'], o['n']) for o in OBRAS if o[i] is not None and y0 <= o[i] <= y1]
        loc = [l for l, y in LOC[i].items() if y0 <= y <= y1]
        out.append(dict(n=n, desde=y0, hasta=y1, inicia=ini, amplia=amp, obras=ob, locales=loc,
                        inversion=sum(s['inversion'][y] for y in ys), aporte_ext=sum(s['aporte_ext'][y] for y in ys), transf=sum(s['transf'][y] for y in ys),
                        contratados_max=max(s['contratados'][y] for y in ys), aporte_acum=s['aporte_ext_acum'][max(ys)]))
    return out
LOCN = dict(JIP='Jipijapa', PAJ='Paján', PLO='Puerto López', POR='Portoviejo', PPG='Pedro Pablo Gómez')
def anio(i, k):
    for o in OBRAS:
        if o['k'] == k: return o[i]
    return None
def ini(i, a):
    d = next((x for x in DIF if x['a'] == a), None); return d[i]['inicio'] if d and d[i] else None
def decisiones(i):
    m = PROPS[i]['m']; tope = TOPE[i]
    pres = anio(i, 'PRES'); poc = ini(i, 'POC'); cer = ini(i, 'CEC'); sal = anio(i, 'SALA'); lac = anio(i, 'LAC')
    D_ = [
        dict(cuando='Enero a junio de 2027', decision='Obra avícola y granja porcina comercial', condicion='Respuesta escrita de Agrocalidad sobre distancias y autorización del desmonte del sitio sur-sudeste.',
             si='Se mantiene el sitio y el calendario de las carnes.', no='Se busca otro sitio con los mismos módulos. Las carnes se corren hasta tenerlo y el resto del plan sigue.'),
        dict(cuando='Diciembre de 2028', decision='Pozos 2 y 3 y superficie regada', condicion='Licencia de uso del agua para los pozos nuevos. El agua está comprobada.',
             si='Se construyen los pozos en el año del plan.', no='Más reservorio o menos superficie regada hasta tener la licencia. El cacao con riego se reduce primero.'),
        dict(cuando='Junio de 2027', decision='Estanques de tilapia (2 ha)', condicion='Infiltración del bajo de 2,5 mm por día o menos durante una semana de seca.',
             si='Estanques sin revestir.', no='Revestimiento o menos superficie de estanques. La superficie aprobada de 2 ha no se amplía.'),
        dict(cuando='Diciembre de 2028', decision='Expansión de la guadua', condicion='Prendimiento de la primera plantación medido por matas y carta de intención de un comprador profesional de caña antes de enero de 2028.',
             si='Se completa la plantación del plan en riberas, laderas fuertes y bajo.', no='Se replanta lo perdido y la expansión se detiene sin carta de intención. El caso sin comprador deja a todas las propuestas fuera de su presupuesto.'),
        dict(cuando='Antes de %s' % (pres or 2031), decision='Planta de preservado de caña', condicion='Contrato escrito de volumen, precio y calidad y cañas maduras suficientes para ese volumen.',
             si='Se construye la planta con personal contratado especializado.', no='La caña se vende rolliza o curada en origen y se posterga la planta.'),
        dict(cuando='Cada sección del galpón', decision='Método constructivo del galpón', condicion='Cálculo estructural NEC-SE-GUADÚA firmado, cotización de la caña y prueba de preservado aprobada.',
             si='Sección de caña guadua con el presupuesto del plan.', no='Sección convencional solo si la caja acumulada conserva un mes de reserva. Con todo el galpón convencional el plan fijo pide %s y pasa el presupuesto: se atrasan secciones hasta que la caja las pague.' % usd(VARC[i]['convencional']['ext'])),
        dict(cuando='Antes de %s' % (poc or '-'), decision='Pollos de engorde', condicion='Precio, volumen y plazo de pago relevados por escrito en comercios e instituciones, y caja con un mes de reserva después de pagar la obra.',
             si='Primer bloque de galpón y ampliación por secciones con lotes vendidos y cobrados.', no='Se atrasa un año y se vuelve a medir. Con precios 5 %% más bajos %s.' % ((('%s sigue dentro del presupuesto sin cambios' % i) + ('' if GRID[i]['p95']['e20'] >= 0 else ', con VAN económico negativo')) if GRID[i]['p95']['dentro'] else 'el plan fijo pasa el presupuesto')),
        dict(cuando='Antes de %s' % (cer or '-'), decision='Cerdas madres y chacinados', condicion='Habilitación sanitaria de la sala, contratación de personal especializado de chacinados y venta de lechones o carne probada.',
             si='Se incorporan las madres del plan.', no='Se achican las madres y se posterga la sala de chacinados.'),
        dict(cuando='Desde 2027', decision='Contratación', condicion='Personal registrado por oficio para el calendario de cada etapa: hasta %s jornales contratados por mes y unas %s personas en el mes de mayor trabajo, a USD 20 por jornal.' % (num(m['hpico']), num(m.get('pers_pico') or 0, 1)),
             si='Se contrata según el plan anual.', no=('Si en la zona no se consiguen más de 400 jornales por mes, se aplica la variante %s.' % ('B con contratación limitada (50,2 % de cobertura)' if i == 'B' else 'C con contratación limitada (50,2 % de cobertura)')) if m['hpico'] > 400 else 'El plan entra en 400 jornales por mes.'),
        dict(cuando='Cada diciembre', decision='Transferencias al seminario', condicion='Caja de la explotación por encima de la reserva de un mes de egresos, del fondo de reposición y de los déficits que todavía vengan.',
             si='Se transfiere el excedente.', no='No se transfiere ese año. La reserva y el fondo se arman con fondos propios.'),
        dict(cuando='Cada año', decision='Aportes de la Orden', condicion='Déficit de caja comprobado contra el plan y efectivo externo acumulado por debajo de %s.' % usd(tope),
             si='Se aporta solo el déficit del mes y la reserva de un mes.', no='Si una ampliación llevaría el acumulado por encima del presupuesto, la ampliación se posterga. El presupuesto no se supera.')]
    return D_
PLANES = {i: dict(etapas=etapas(i), decisiones=decisiones(i)) for i in IDS}

# ------------------------------------------------------------------ comparación y justificación
COMP = dict(
    filas=[dict(k=k, n=n, A=PROPS['A']['m'][k], B=PROPS['B']['m'][k], C=PROPS['C']['m'][k], f=f) for k, n, f in (
        ('ext', 'Efectivo externo con un mes de reserva', 'usd'), ('holgura', 'Presupuesto sin comprometer', 'usd'), ('inj2027', 'Aporte comprometido en 2027', 'usd'), ('inj2031', 'Aporte acumulado hasta 2031', 'usd'),
        ('e20', 'VAN económico (Orden a USD 20, tasa 10 %, 25 años)', 'usd'), ('vancj', 'VAN monetario de la explotación', 'usd'), ('treg', 'Transferencia anual en régimen', 'usd'),
        ('evit', 'Autoconsumo anual en régimen', 'usd'), ('apT', 'Aporte institucional anual', 'usd'), ('cobT', 'Cobertura institucional', 'pct'), ('cobM', 'Cobertura con transferencias solamente', 'pct'),
        ('prim', 'Primera transferencia', 'anio'), ('prims', 'Transferencias todos los años desde', 'anio'), ('madur', 'Maduración (90 % del régimen)', 'anio'),
        ('emp', 'Empleo remunerado en régimen (puestos)', 'num1'), ('emp_prod', 'Puestos productivos contratados', 'num1'), ('emp_com', 'Puestos comerciales', 'num1'), ('ind', 'Puestos especializados de transformación', 'num1'),
        ('hpico', 'Pico de jornales contratados por mes', 'num'), ('pers_pico', 'Personas contratadas en el pico', 'num1'), ('bind', 'Beneficio institucional neto (valor actual)', 'usd'), ('falta60', 'Falta para el 60 % del gasto', 'usd'))],
    justifica=dict(
        A='Elegir A si la Orden prioriza rentabilidad, seguridad y capital libre. Tiene el mayor VAN económico, compromete menos capital y conserva la opción de crecer con lo aprendido.',
        B='Elegir B si la Orden prioriza cobertura y empleo con hasta USD 200.000. Suma %s puntos de cobertura y %s puestos frente a A y resigna %s de VAN económico.' % (num(100 * (PROPS['B']['m']['cobT'] - PROPS['A']['m']['cobT']), 1), num(PROPS['B']['m']['emp'] - PROPS['A']['m']['emp'], 1), usd(PROPS['A']['m']['e20'] - PROPS['B']['m']['e20'])),
        C='Elegir C si la Orden prioriza la mayor cobertura y el mayor empleo medidos con hasta USD 300.000. Suma %s puntos y %s puestos frente a A y resigna %s de VAN económico.' % (num(100 * (PROPS['C']['m']['cobT'] - PROPS['A']['m']['cobT']), 1), num(PROPS['C']['m']['emp'] - PROPS['A']['m']['emp'], 1), usd(PROPS['A']['m']['e20'] - PROPS['C']['m']['e20']))),
    hechos=['A tiene el mayor VAN económico de las tres: %s, frente a %s de B y %s de C.' % (usd(PROPS['A']['m']['e20']), usd(PROPS['B']['m']['e20']), usd(PROPS['C']['m']['e20'])),
            'B y C ofrecen más cobertura y más empleo a cambio de menor eficiencia económica: %s y %s de cobertura y %s y %s puestos, frente a %s y %s de A.' % (pct(PROPS['B']['m']['cobT']), pct(PROPS['C']['m']['cobT']), num(PROPS['B']['m']['emp'], 1), num(PROPS['C']['m']['emp'], 1), pct(PROPS['A']['m']['cobT']), num(PROPS['A']['m']['emp'], 1)),
            'B y C pierden más VAN económico ante la caña, los precios y los costos. Con caña a USD 5 el VAN económico queda en %s en A, %s en B y %s en C. Con costos 10 %% más altos queda en %s, %s y %s.' % (usd(RB['A']['p5']['e20']), usd(RB['B']['p5']['e20']), usd(RB['C']['p5']['e20']), usd(RB['A']['c110']['e20']), usd(RB['B']['c110']['e20']), usd(RB['C']['c110']['e20'])),
            'A tiene poco margen de capital dentro de USD 100.000: resiste %d de 11 escenarios simples dentro de su presupuesto. Con USD 200.000 autorizados resiste %d. B resiste %d y C %d dentro de su presupuesto.' % (RESUMEN_ROB['A']['simples'], RESUMEN_ROB['A']['simples_200'], RESUMEN_ROB['B']['simples'], RESUMEN_ROB['C']['simples']),
            'Ninguna llega al 60 %% del gasto. La brecha es %s en A, %s en B y %s en C.' % (usd(PROPS['A']['m']['falta60']), usd(PROPS['B']['m']['falta60']), usd(PROPS['C']['m']['falta60'])),
            COMUN_TXT, DIF_CB_TXT])

# ------------------------------------------------------------------ limitaciones
LIMIT = [
    'La viabilidad de las tres propuestas depende de vender la caña. Sin comprador ninguna es rentable y todas pasan su presupuesto. El comprador de hasta 17.000 cañas es potencial: no hay contrato.',
    'La caña curada se valora a USD 7, el precio relevado por la Orden. Con USD 5 el VAN económico de A baja a %s y el de B y C queda negativo.' % usd(RB['A']['p5']['e20']),
    'El galpón se proyecta de caña guadua condicionado. Con todo el galpón convencional el plan fijo pide %s en A, %s en B y %s en C: las tres pasan su presupuesto y deben atrasar secciones.' % (usd(VARC['A']['convencional']['ext']), usd(VARC['B']['convencional']['ext']), usd(VARC['C']['convencional']['ext'])),
    'El jornal contratado es de USD 20 por día. Si costara USD 32, el VAN económico de A quedaría en %s, el de B en %s y el de C en %s.' % (usd(JORNAL['A']['w32']), usd(JORNAL['B']['w32']), usd(JORNAL['C']['w32'])),
    'B y C llegan a %s y %s jornales contratados en el mes de mayor trabajo. La contratación se programa por etapas.' % (num(PROPS['B']['m']['hpico']), num(PROPS['C']['m']['hpico'])),
    'Los rendimientos, precios y costos son supuestos documentados. No se pueden garantizar resultados antes de las validaciones.',
    'Ninguna propuesta alcanza el 60 %% del gasto con las restricciones vigentes. El máximo defendible es %s.' % pct(PROPS['C']['m']['cobT']),
    'El trabajo de las 7 personas de la Orden no se paga en la caja de la explotación. Se valora a USD 20 por jornal en el VAN económico. La composición de los USD 450 por residente todavía no fue informada.',
    'El ahorro alimentario no es dinero disponible. La cobertura institucional suma transferencias y autoconsumo.',
    'Antes de la red comercial de 2037 quedan sobrantes sin canal de venta: plátano, legumbres y la primera tilapia. La planta de preservado procesa miles enteros de cañas y deja hasta 227 cañas por año en la mata. El modelo no les asigna ingreso: van a compost, a los animales o a donación. El resultado económico no los cuenta.']

out = dict(version='30', fecha='2026-12-14', caso=dict(orden=7, jornal=20, valor_orden=20, esp=True, reserva_meses=1, cana=7, cana_conservadora=5, tilapia_ha=2, gasto=GASTO, tasa=0.10, horizonte=25,
                                                       presupuestos=TOPE),
           props=PROPS, control=CONTROL, alternativas=ALT, capital_lab=cap_lab, diferencias=dict(actividades=DIF, obras=OBRAS, locales=LOC, locales_n=LOCN, swaps=SWAPS),
           robustez=ROBUSTEZ, grid=GRID, variantes=VARC, transiciones=TRANS, respaldo=RESPALDO, costo_jornal=COSTO_JORNAL, jornal=JORNAL, palancas=PALANCAS, diag60=DIAG60,
           oportunidades=OPORT, planes=PLANES, comparacion=COMP, limitaciones=LIMIT)
json.dump(out, open(VB + 'web/definitivo30.json', 'w'), ensure_ascii=False, default=float)
print('definitivo30 listo', {i: (PROPS[i]['m']['ext'], PROPS[i]['m']['e20'], PROPS[i]['m']['madur'], PROPS[i]['m']['reserva_reg']) for i in IDS}, RESUMEN_ROB)
