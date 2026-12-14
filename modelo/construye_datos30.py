# -*- coding: utf-8 -*-
"""Base única de datos de la plataforma (versión 13.2). Lee las corridas del modelo y los archivos del proyecto y
escribe public/data/proyecto.json. Versión 30 (14/12/2026, proyecto definitivo): las tres propuestas definitivas (A30, B30 cobertura y cobertura máxima) se leen de /home/claude/v30b,
medidas con el escenario del laboratorio (medir30.py); el bloque del proyecto definitivo sale de definitivo30.py; la versión 19 queda como historial.
Versión 19 (12/12/2026): las tres propuestas del refinamiento económico se leen de /home/claude/v19b
(copia de construye_datos.py de la versión 18, que las leía de /home/claude/v18b);
los bloques históricos (demografía, destino, huerta, sistema comercial) quedan fijos con los valores publicados de la versión del 11/12/2026. Ninguna cifra de la web se escribe a mano fuera de este archivo y del modelo.
Uso: python3 construye_datos.py [carpeta_web]"""
import json, sys, math, glob, os, re
import numpy as np
WEB = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/web/ssee'
V132 = '/home/claude/v132/'; V13 = '/home/claude/v13/'; V18B = os.environ.get('SSEE_BASE', '/home/claude/v30b/')   # nombre heredado: base de la versión publicada
CFG = json.load(open(V18B + 'config.json')); REC = CFG['rec']
REFIN = json.load(open('/home/claude/v19b/web/refin19.json'))   # refinamiento económico de la versión 19 (historial)
DEF = json.load(open(V18B + 'web/definitivo30.json'))           # versión 30: proyecto definitivo (definitivo30.py)
OUT = WEB + '/public/data/proyecto.json'
jl = lambda p: json.load(open(p))
NH = 25                                                    # horizonte de evaluación 2027-2051 (25 años); régimen 2042-2051
FECHA = '2026-12-14'; GASTO_MAX = 495000.0   # gasto anual con 100 residentes, la capacidad máxima
GASTO = 376200.0                                # gasto anual de régimen con 76 residentes (72 seminaristas y 4 padres)
AV = jl(V13 + 'avicola13.json')

# ------------------------------------------------------------------ sistema comercial (11/12/2026)
COM = json.load(open(V18B + 'web/comercial_datos.json'))
OLD = json.load(open('/home/claude/dest/bak/proyecto_antes_reopt.json'))   # plataforma publicada antes de la reoptimización
COM_CN = {c['id']: c['n'] for c in COM['canales']}
# ------------------------------------------------------------------ implementaciones
_NOMB = dict(A='Eficiencia económica', B='Mayor cobertura institucional', C='Máxima cobertura y empleo')
_CORTO = dict(A='USD 100.000', B='USD 200.000', C='USD 300.000')
_COL = dict(A='#6b7a3a', B='#8b5e3c', C='#1f3d2b')
IMPL = [dict(id=i, nombre=_NOMB[i], corto=_CORTO[i], run=CFG['impl'][i], run_prev=CFG['prev'][i], metodo=CFG.get('metodo', CFG['avi'])[i],
             tope=dict(A=100000, B=200000, C=300000)[i], antes=OLD['impl'][i]['antes'], color=_COL[i]) for i in ('A', 'B', 'C')]
# La implementación sin límite de efectivo externo (corrida conv_A) quedó retirada por la Orden el 11/12/2026: no se publica ni se vuelve a calcular.
# Sus corridas anteriores se conservan en modelo/corridas/resultados.
PUB = ''.join(im['id'] for im in IMPL)
METODO = dict(conv=dict(n='Construcción convencional contratada', obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5, cert='relevado',
                        nota='Presupuesto de referencia: galpón a USD 70 por m² relevado por la Orden y equipo a USD 30 por m², sin cotización.'),
              guad=dict(n='Estructura de caña guadua con mano de obra de la Orden', obra_m2=AV['pres']['obra_m2'], equipo_m2=AV['pres']['equipo_m2'], jor_m2=AV['pres']['jor_m2'], cert='hipotesis',
                        nota='Presupuesto desagregado. Solo el cemento tiene precio publicado. Condicionado a cotizaciones, cálculo estructural e inventario de caña.'),
              mixto=dict(n='Galpón de caña guadua condicionado desde la primera sección; convencional si falta una condición', obra_m2=AV['pres']['obra_m2'], equipo_m2=AV['pres']['equipo_m2'], jor_m2=AV['pres']['jor_m2'], cert='hipotesis',
                         obra_m2_2027=70.0, equipo_m2_2027=30.0, jor_m2_2027=1.5,
                         nota='La obra del galpón empieza en 2028 o 2029. Cada sección es de caña guadua con mano de obra de la Orden, con caña comprada hasta 2030 y propia desde 2031, si hay cálculo estructural según la norma NEC-SE-GUADÚA, cotización de la caña y prueba del preservado. Si falta una condición, la sección se hace convencional con el presupuesto de referencia de la Orden; la variante convencional y el escenario adverso sin guadua muestran el efecto.'))
RES_KEYS = ('aporte', 'caja', 'evitado', 'econ', 'ext', 'mes_ext', 'meses_neg', 'van', 'van_caja', 'tir', 'anio60', 'anio75', 'anio100', 'madura', 'primer_ingreso', 'primer_flujo',
            'primer_transferible', 'emp', 'jor', 'jorc', 'inv1', 'inv10', 'ac3', 'ac5', 'ac10', 'cj5', 'cj10', 'ventas', 'bruto', 'propia')
def resumen(r):
    o = {k: r.get(k) for k in RES_KEYS}
    g = r.get('gasto') or GASTO; o['gasto'] = g
    o['cobertura'] = r['aporte']/g; o['cobertura_caja'] = r['caja']/g; o['agua_faltante'] = r['agua13']['faltante_anual']; o['pruebas'] = r.get('pruebas', [])
    ap = r.get('ap') or []; o['primer_aporte'] = next((2027 + k for k, v in enumerate(ap) if v > 0), None)
    o['mes_ext_txt'] = mes_txt(r['mes_ext']); return o
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
def mes_txt(m): m = int(m) - 1; return f'{MESES[m % 12]} de {2027 + m // 12}'
runs = {os.path.basename(f)[:-5]: jl(f) for f in glob.glob(V18B + 'r/*.json')}
v13r = {os.path.basename(f)[:-5]: jl(f) for f in glob.glob(V13 + 'r/*.json')}
D = {}
for im in IMPL:
    r = runs[im['run']]; w = jl(V18B + 'web/%s.json' % im['run']); f = jl(V18B + 'web/fichas_%s.json' % im['run'])
    R25 = w['R25']; reg = lambda k: float(np.mean(R25[k][15:25]))
    cas = dict(ventas=reg('ventas'), costos=reg('costos'), mano_obra=reg('mo_contratada'), estructura=reg('estructura') + reg('coord'), inversion=reg('inversion'), reposicion=reg('reposicion'), evitado=reg('evitado'))
    # versión 30: con la red comercial desde 2037 el crédito a clientes crece en 2042 y entra en la caja del régimen
    cas['credito_clientes'] = cas['ventas'] - cas['costos'] - cas['mano_obra'] - cas['estructura'] - cas['inversion'] - cas['reposicion'] - reg('caja_unidad')
    cas['caja'] = cas['ventas'] - cas['costos'] - cas['mano_obra'] - cas['estructura'] - cas['inversion'] - cas['reposicion'] - cas['credito_clientes']; cas['aporte'] = cas['caja'] + cas['evitado']
    mens = {k: np.array(v, dtype=float) for k, v in w['mensual'].items()}
    tot = np.array(r['mensual'], dtype=float)                      # caja mensual del modelo: define el efectivo externo
    mens['costos'] = mens['costos'] + (tot - np.sum(list(mens.values()), axis=0))   # diferencia de redondeo de la réplica, menos de USD 1 por mes
    mens = {k: [round(float(x), 2) for x in v] for k, v in mens.items()}
    tot = np.sum([np.array(v) for v in mens.values()], axis=0); acum = np.cumsum(tot)
    D[im['id']] = dict(im, metodo_det=METODO[im['metodo']], resumen=resumen(r), cascada=cas,
                       anual={k: R25[k][:NH] for k in R25}, mensual=dict(mens, total=[round(float(x), 2) for x in tot], acumulado=[round(float(x), 2) for x in acum]),
                       partidas=w['partidas'], ventas_grupo=w['ventas_grupo'], costos_grupo=w['costos_grupo'], ventas_producto=w['ventas_producto'], Ly=w['Ly'], fisico=w['fisico'],
                       fix={k: (None if v is None else 2027 + int(v)) for k, v in r['plan']['fix'].items()}, wat={k: (None if v is None else 2027 + int(v)) for k, v in r['plan']['wat'].items()},
                       fichas=f['fichas'], prod=f['prod'], tierra=f['tierra'], dietas=f['dietas'], agua=r['agua13'], ap=r['ap'], cj=r['cj'], agua_cambios=r.get('agua_cambios', {}), canas=w['canas'])
for _i in D:                                     # versión 30: métricas de decisión del laboratorio (reserva de un mes y política P0)
    D[_i]['resumen'].update({k: v for k, v in DEF['props'][_i]['m'].items() if k not in ('caja', 'ventas')}); D[_i]['resumen']['cob_inst'] = DEF['props'][_i]['m']['cobT']
    D[_i]['def'] = DEF['props'][_i]['serie']
base = jl(V18B + 'web/%s.json' % CFG['impl'][REC])
UNI = base['unidades']; FIXD = base['fix']; WATD = base['wat']

# ------------------------------------------------------------------ auditoría de cierre: fuentes y usos, flujos, economía por actividad, mes de mayor necesidad
import flujos132 as FL
import hallazgos_auditoria as HALL
import sistema6 as S6
def trim27(k):
    # trimestre de 2027 de cada partida, igual que el calendario de caja del modelo (sistema6.inv27)
    if k == 'POC': return (2027.25, 2027.75)
    if k in S6.Q1_27: return (2027.0, 2027.25)
    if k in S6.Q2_27: return (2027.25, 2027.5)
    return (2027.5, 2028.0)
def fuentes_usos30(r, C, NYr=25):
    """Versión 30: fuentes y usos con la política aprobada. La Orden aporta lo que falta para mantener un mes de egresos operativos
    como reserva; cada diciembre sale la transferencia del plan (lab7.transf). Reproduce los aportes del efectivo externo."""
    cobros = np.array(C['ventas'], float); gastos = -(np.array(C['costos'], float) + np.array(C['mano_obra_estructura'], float))
    inv_fija = -np.array(C['inversion_fija'], float); ct = -np.array(C['capital_trabajo'], float); repo = -np.array(C['reposicion'], float)
    flujo = cobros - gastos - inv_fija - ct - repo; n = len(flujo); ese = r['ese']; T = r['transf']
    aporte = np.zeros(n); retiro = np.zeros(n); caja = np.zeros(n); bal = 0.0
    for m in range(n):
        y = m // 12; bal += flujo[m]; res = ese[y]
        if bal < res: aporte[m] = res - bal; bal = res
        if m % 12 == 11: retiro[m] = T[y]; bal -= T[y]
        caja[m] = bal
    cum = np.cumsum(flujo)
    mens = dict(cobros=cobros, aporte=aporte, gastos=gastos, inv_fija=inv_fija, capital_trabajo=ct, reposicion=repo, retiro=retiro, caja=caja, deficit_acum=cum, flujo=flujo,
                reserva=np.repeat(np.array(ese[:NYr], float), 12)[:n])
    anual = {k: [float(mens[k][y * 12:(y + 1) * 12].sum()) for y in range(NYr)] for k in ('cobros', 'aporte', 'gastos', 'inv_fija', 'capital_trabajo', 'reposicion', 'retiro', 'flujo')}
    anual['caja_inicial'] = [0.0] + [float(caja[y * 12 - 1]) for y in range(1, NYr)]; anual['caja_final'] = [float(caja[y * 12 + 11]) for y in range(NYr)]
    anual['deficit_cierre'] = [float(cum[y * 12 + 11]) for y in range(NYr)]; anual['deficit_max_anio'] = [float(-min(0.0, cum[y * 12:(y + 1) * 12].min())) for y in range(NYr)]
    anual['reserva'] = [float(x) for x in ese[:NYr]]
    assert abs(aporte.sum() - r['lab']['ext']) < max(5.0, 5e-5 * r['lab']['ext']), (aporte.sum(), r['lab']['ext'])
    return mens, anual
MESN = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
def r0(v): return [round(float(x)) for x in v]
for im in IMPL:
    i = im['id']; w = jl(V18B + 'web/%s.json' % im['run']); mens = D[i]['mensual']
    FUm, FUa = fuentes_usos30(runs[im['run']], {k: mens[k] for k in ('ventas', 'costos', 'mano_obra_estructura', 'inversion_fija', 'capital_trabajo', 'reposicion')})
    D[i]['fuentes'] = dict(mensual={k: [round(float(x), 2) for x in v] for k, v in FUm.items()}, anual={k: [round(float(x), 2) for x in v] for k, v in FUa.items()})
    D[i]['flujos'] = {p: {k: [round(float(x), 1) for x in v[:25]] for k, v in ds.items()} for p, ds in w['flujos'].items()}
    D[i]['conciliacion'] = w['conciliacion']
    # destino de toda la producción (11/12/2026): matriz física y económica por producto y año
    _r1 = lambda v: [round(float(x), 1) for x in v[:NH]]
    MXw = w['matriz']
    D[i]['matriz'] = dict(fis={p: {k: _r1(v) for k, v in f.items()} for p, f in MXw['fis'].items()},
                          eco={p: {k: _r1(v) for k, v in e.items()} for p, e in MXw['eco'].items()},
                          comunes={k: _r1(v) for k, v in MXw['comunes'].items()}, control={k: _r1(v) for k, v in MXw['control'].items()},
                          sub={k: dict(v, cantidad=_r1(v['cantidad'])) for k, v in MXw['sub'].items()}, dem=MXw['dem'], pe=[round(float(x), 6) for x in MXw['pe'][:NH]],
                          d14=MXw['d14'])
    EA = {}
    for a, e in w['econ_act'].items():
        if max(e['escala']) <= 1e-9: continue
        x = {k: v for k, v in e.items() if isinstance(v, list)}
        EA[a] = dict(unidad_fisica=e['unidad_fisica'], produccion={pp: [round(float(z)) for z in vv[:NH]] for pp, vv in e['produccion'].items()},
                     produccion_reg={pp: round(float(np.mean(vv[15:25]))) for pp, vv in e['produccion'].items()}, anual={k: [round(float(z), 2 if k == 'escala' else 0) for z in v[:NH]] for k, v in x.items()},
                     reg={k: round(float(np.mean(v[15:25])), 2) for k, v in x.items()},
                     inicio=next((2027 + y for y in range(NH) if e['escala'][y] > 1e-6), None),
                     pleno=next((2027 + y for y in range(25) if e['escala'][y] >= 0.98 * max(e['escala'])), None))
    D[i]['econ_act'] = EA
    # versión 30: antes de la red comercial de 2037 y con la planta de preservado de capacidad entera quedan sobrantes sin canal de venta.
    # Se publican con destino explícito (compost, alimento de los animales, donación o caña que queda en la mata), sin valor económico.
    SOB = {}
    for p_, f_ in D[i]['matriz']['fis'].items():
        sd = f_.get('sin_destino') or [0.0] * NH
        if max(sd) > 0.5:
            SOB[p_] = [round(float(x), 1) for x in sd]
            f_['sobrante'] = SOB[p_]; f_['sin_destino'] = [0.0] * len(sd); f_['diferencia'] = [round(float(a - b), 1) for a, b in zip(f_['diferencia'], sd)]
        else: f_['sobrante'] = [0.0] * len(sd)
    D[i]['sobrantes'] = SOB
    g = w['G']; jt = np.array(w['R25']['jornales'], float); jc = np.array(w['R25']['jor_contratados'], float)
    admj = g['adm_fijo'] + g['adm_frac'] * jt; admp = np.maximum(0.0, admj - g['adm_orden'])
    D[i]['trabajo'] = dict(jornales=r0(jt[:NH]), orden=r0((jt - jc)[:NH]), contratados=r0(jc[:NH]), adm_total=r0(admj[:NH]), adm_pagada=r0(admp[:NH]), adm_orden=g['adm_orden'],
                           puestos_pagados=[round(float(x), 1) for x in ((jc + admp) / 250.0)[:NH]], puestos_totales=[round(float(x), 1) for x in ((jt + admj) / 250.0)[:NH]],
                           reg=dict(jornales=round(float(jt[15:25].mean())), orden=round(float((jt - jc)[15:25].mean())), contratados=round(float(jc[15:25].mean())), adm_total=round(float(admj[15:25].mean())),
                                    adm_pagada=round(float(admp[15:25].mean())), puestos_pagados=round(float(((jc + admp) / 250.0)[15:25].mean()), 1), puestos_totales=round(float(((jt + admj) / 250.0)[15:25].mean()), 1)))
    # mes de mayor necesidad de efectivo
    ac = np.cumsum(np.array(mens['total'])); m = int(np.argmin(ac)); y = m // 12
    comp = ('ventas', 'costos', 'mano_obra_estructura', 'inversion_fija', 'capital_trabajo', 'reposicion')
    D[i]['pico'] = dict(mes=m + 1, txt='%s de %d' % (MESN[m % 12], 2027 + y), anio=2027 + y, deficit=round(float(-ac[m])),
                        acumulado={k: round(float(np.sum(mens[k][:m + 1]))) for k in comp},
                        del_anio={k: round(float(np.sum(mens[k][y * 12:m + 1]))) for k in comp},
                        caja_inicio_anio=round(float(ac[y * 12 - 1])) if y else 0,
                        partidas_anio=sorted([dict(k=pp['k'], n=pp['n'], v=pp['v'][y], ct=pp['ct'][y]) for pp in D[i]['partidas'] if pp['v'][y] > 0], key=lambda q: -q['v'])[:12],
                        fisico=D[i]['fisico'][y])

# ------------------------------------------------------------------ variantes y controles históricos
VAR = []                                                  # versión 18: cada propuesta con su método constructivo y con el alternativo, plan fijo
_VK = ('aporte', 'caja', 'ext', 'mes_ext', 'van', 'tir', 'anio60', 'madura', 'inv10', 'emp', 'ac10')
for im in IMPL:
    for n, met in ((im['run'], im['metodo']), ('convencional_' + im['id'], 'conv'), ('guad_' + im['id'], 'guad')):
        if n not in runs: continue
        r = runs[n]
        VAR.append(dict(id=n, metodo=met, plan=im['id'], tope=im['tope'], **{k: r.get(k) for k in _VK}, agua_cambios=r.get('agua_cambios'),
                        plan_desc=f"Plan de la propuesta {im['id']} con " + dict(conv='galpón convencional contratado', guad='estructura de caña guadua y trabajo de la Orden, caña comprada hasta 2030', mixto='galpón de guadua condicionado desde 2028')[met] + (', plan de la propuesta' if n == im['run'] else ', mismo plan')))
HIST = []                                                 # los controles de versiones anteriores no se publican (11/12/2026)

# ------------------------------------------------------------------ método constructivo aislado (13.8; versión 18: mismo plan de cada propuesta con el otro método)
def rr(n): r = runs[n]; return dict(id=n, ext=r['ext'], aporte=r['aporte'], caja=r['caja'], van=r['van'], a60=r['anio60'], madura=r['madura'], inv10=r['inv10'], mes_ext=r['mes_ext'], repo=None)
METISO = []
for im in IMPL:
    g = 'guad_' + im['id']; cv = 'convencional_' + im['id']
    if g not in runs or cv not in runs: continue
    c, m_, e = rr(cv), rr(im['run']), rr(g)
    METISO.append(dict(tope=im['tope'], impl=im['id'], pasos=[dict(paso='Todo convencional (presupuesto de referencia de la Orden)', **c), dict(paso='Galpón de guadua condicionado desde 2028 (propuesta)', **m_),
                                                              dict(paso='Todo de caña guadua, con caña comprada hasta 2030', **e)],
                       efectos=dict(obra=m_['ext'] - c['ext'], equipo=0.0, calendario=0.0, total=m_['ext'] - c['ext'], obra_van=m_['van'] - c['van'], equipo_van=0.0, calendario_van=0.0,
                                    guad_total=e['ext'] - c['ext'], guad_van=e['van'] - c['van'])))
REPO = {}
for n in (CFG['impl'][REC], 'guad_' + REC):
    if n in runs: REPO[n] = float(np.mean(runs[n]['R']['reposicion'][15:25]))

# ------------------------------------------------------------------ análisis causal
G2 = jl(V132 + 'grupos2.json'); GN = dict(pollos_y_ventas='Pollos', cerdos_y_chacinados='Cerdos y chacinados', lecheria='Lechería y queso', guadua='Guadua y preservado',
                                          tilapia='Tilapia', agua='Obras de agua', cultivos='Cultivos, café, cacao, miel y huerta')
def swaps(par, X, Y):
    rx, ry = runs[D[X]['run']], runs[D[Y]['run']]; ef = []
    for g in G2:
        rg = runs['Y_%s_%s' % (par, g)]
        if g == 'lecheria' and abs(rg['ext'] - rx['ext']) < 0.5 and abs(rg['aporte'] - rx['aporte']) < 0.5: continue   # ninguna propuesta tiene lechería
        ef.append(dict(grupo=g, nombre=GN[g], ext=rg['ext'] - rx['ext'], aporte=rg['aporte'] - rx['aporte'], van=rg['van'] - rx['van'], a60=rg['anio60'], madura=rg['madura'], mes_ext=rg['mes_ext'],
                       pruebas=rg.get('pruebas', []), decisiones=G2[g]))
    tot = ry['ext'] - rx['ext']; s = sum(e['ext'] for e in ef)
    return dict(base=X, destino=Y, ext_base=rx['ext'], ext_destino=ry['ext'], total=tot, suma_individual=s, interaccion=tot - s, efectos=ef)
CATN = dict(inversion_fija='Inversión fija', capital_trabajo='Capital de trabajo', reposicion='Reposiciones', costos='Costos operativos', mano_obra_estructura='Mano de obra contratada y estructura', ventas='Ventas cobradas')
GRN = dict(pollos='Pollos', cerdos='Cerdos', chacinados='Chacinados', lecheria='Lechería y queso', guadua='Guadua', tilapia='Tilapia', comercial='Sistema comercial', granjas='Sitio de granjas, camino, bodega y planta', agua='Obras de agua', cultivos='Cultivos y otros', otros='Otros')
def acum_cat(i, m):
    return {k: float(np.sum(D[i]['mensual'][k][:m])) for k in CATN}
def acum_grupo(i, m):
    """Caja acumulada hasta el mes m por grupo: inversión y capital de trabajo exactos por partida; ventas y costos con el perfil mensual de su categoría."""
    d = D[i]; out = {}; y_full, mm = m // 12, m % 12
    def frac(cat, y, mm):
        v = np.array(d['mensual'][cat][y*12:(y+1)*12]); t = v.sum(); return 1.0 if abs(t) < 1e-9 else float(v[:mm].sum()/t)
    for p in d['partidas']:
        g = p['grupo']; tot_inv = sum(p['v'][:y_full]) + (p['v'][y_full]*min(mm, 3)/3.0 if y_full < NH else 0)
        out.setdefault(g, 0.0); out[g] -= tot_inv
    for g, v in d['ventas_grupo'].items():
        out.setdefault(g, 0.0); out[g] += sum(v[:y_full]) + (v[y_full]*frac('ventas', y_full, mm) if y_full < NH else 0)
    for g, v in d['costos_grupo'].items():
        out.setdefault(g, 0.0); out[g] -= sum(v[:y_full]) + (v[y_full]*frac('costos', y_full, mm) if y_full < NH else 0)
    rest = float(np.sum(d['mensual']['total'][:m])) - sum(out.values()); out['estructura'] = rest      # mano de obra, estructura, reposición y diferencias de asignación
    return out
def contable(X, Y):
    mx, my = D[X]['resumen']['mes_ext'], D[Y]['resumen']['mes_ext']
    cx, cy = acum_cat(X, my), acum_cat(Y, my); gx, gy = acum_grupo(X, my), acum_grupo(Y, my)
    cumx_my = float(np.sum(D[X]['mensual']['total'][:my])); cumy_my = float(np.sum(D[Y]['mensual']['total'][:my])); cumx_mx = float(np.sum(D[X]['mensual']['total'][:mx]))
    return dict(X=X, Y=Y, mes_X=mx, mes_Y=my, mes_X_txt=mes_txt(mx), mes_Y_txt=mes_txt(my), ext_X=D[X]['resumen']['ext'], ext_Y=D[Y]['resumen']['ext'],
                diferencia_mes_Y=cumx_my - cumy_my, efecto_momento=cumx_mx - cumx_my,
                categorias=[dict(k=k, n=CATN[k], X=cx[k], Y=cy[k], dif=cx[k] - cy[k]) for k in CATN],
                grupos=[dict(k=k, n=GRN.get(k, 'Mano de obra, estructura y reposición' if k == 'estructura' else k), X=gx.get(k, 0.0), Y=gy.get(k, 0.0), dif=gx.get(k, 0.0) - gy.get(k, 0.0)) for k in sorted(set(gx) | set(gy))])
CAUSAL = dict(swaps=dict(CA=swaps('CA', 'C', 'A'), CB=swaps('CB', 'C', 'B')), contable=dict(CA=contable('C', 'A'), CB=contable('C', 'B')),
              nota_swaps='Cada fila toma el plan de la propuesta C y reemplaza solo las decisiones de ese grupo por las de la otra propuesta, con la estructura comercial de C salvo en la fila de pollos y ventas. La interacción es la parte de la diferencia que aparece únicamente cuando los grupos cambian juntos.',
              nota_contable='La diferencia de efectivo externo se separa en dos partes exactas: la diferencia de caja acumulada en el mes del máximo déficit de la otra propuesta y el efecto de que C tenga su propio máximo en otro mes.')

# ------------------------------------------------------------------ comparación incremental
def recupero(X, Y):
    ax, ay = np.array(D[X]['mensual']['acumulado']), np.array(D[Y]['mensual']['acumulado']); d = ax - ay
    neg = np.where(d < 0)[0]
    if len(neg) == 0: return None
    last = neg[-1] + 1
    return None if last >= len(d) else int(last + 1)
INC = []
for X, Y in (('A', 'C'), ('A', 'B'), ('B', 'C')):
    rx, ry = D[X]['resumen'], D[Y]['resumen']; fx, fy = D[X]['fisico'], D[Y]['fisico']; m = recupero(Y, X)
    INC.append(dict(de=X, a=Y, capital=ry['ext'] - rx['ext'], aporte=ry['aporte'] - rx['aporte'], ac10=ry['ac10'] - rx['ac10'], van=ry['van'] - rx['van'],
                    adelanto60=(rx['anio60'] or 0) - (ry['anio60'] or 0), adelanto_madura=(rx['madura'] or 0) - (ry['madura'] or 0), empleo=ry['emp'] - rx['emp'],
                    pollitos_27_30=sum(f['pollitos'] for f in fy[:4]) - sum(f['pollitos'] for f in fx[:4]), recupero_mes=m, recupero_txt=(mes_txt(m) if m else 'no se recupera dentro del horizonte de evaluación'),
                    ext_p90=runs['S_p90_' + Y]['ext'] - runs['S_p90_' + X]['ext']))

# ------------------------------------------------------------------ estrés y sensibilidad
EST = {i: [dict(id=e['id'], cambio=e['n'], tipo=e['tipo'], **DEF['robustez']['filas'][i][e['id']]) for e in DEF['robustez']['escenarios'] if e['id'] in DEF['robustez']['filas'][i]] for i in PUB}   # versión 30
GRID = {i: {n: dict(aporte=runs[f'S_{n}_{i}']['aporte'], ext=runs[f'S_{n}_{i}']['ext'], anio60=runs[f'S_{n}_{i}']['anio60'], **{k: DEF['grid'][i][n][k] for k in ('e20', 'treg', 'cobT', 'dentro')}) for n in ('p85', 'p90', 'p95', 'p105')} for i in PUB}
for i in PUB: GRID[i]['p100'] = dict(aporte=D[i]['resumen']['aporte'], ext=D[i]['resumen']['ext'], anio60=D[i]['resumen']['anio60'], **{k: DEF['grid'][i]['p100'][k] for k in ('e20', 'treg', 'cobT', 'dentro')})
# sensibilidad exacta con plan fijo: ingresos de régimen por producto y compra de maíz
UNI_P = {'kg': 'kg', 'lb': 'lb', 'L': 'litros', 'caña': 'cañas', 'cubeta': 'cubetas de 30 huevos', 'qq': 'quintales', 'cabeza': 'cabezas', 'USD': 'USD'}
_MZ = {f['p']: f for f in COM['matriz']}
PRODUCTOS = {p: dict(n=v['n'], u=v['u'], u_txt=UNI_P.get(v['u'], v['u']), precio_local=v['s1'], precio_otro=v['s2'], precio_compra=v['pa'],
                     precios_canal=(_MZ[p]['precios'] if p in _MZ else None)) for p, v in base['precios'].items()}
SENS = {}
for i in PUB:
    d = D[i]; vp = {p: float(np.mean(np.array(v)[15:25])) for p, v in d['ventas_producto'].items()}
    SENS[i] = dict(ventas_producto=vp, maiz_comp_t=float(np.mean(d['anual']['maiz_comp'][15:25]))/1000.0, p_maiz=base['G']['p_maiz_c'], jornal=base['G']['jornal'],
                   jor_orden=float(np.mean(np.array(d['anual']['jornales'][15:25]) - np.array(d['anual']['jor_contratados'][15:25]))))
    # auditoría de cierre: venta local, venta en otros destinos y consumo propio por producto (régimen 2042-2051, flujos físicos por precios)
    FLx = d['flujos']; rg = lambda arr: float(np.mean(np.array(arr)[15:25]))
    # 11/12/2026: facturación por canal neta de los costos proporcionales al precio (incobrables y tarjeta, con imprevistos)
    _pc = {}
    for _a in jl(V18B + 'web/%s.json' % d['run'])['comercial']['anios'][15:25]:
        for _k, _v in _a['x'].items():
            _p, _c, _l = _k.split('|'); _r = COM['param']['incobrable'][_c] + (0.003 if _c == 'LOC' else 0.0)
            _pc.setdefault(_p, [0.0, 0.0]); _pc[_p][0] += _v[1] / 5; _pc[_p][1] += _v[1] * _r / 5
    vl = {p: (v[0] - v[1] * (1 + base['G']['imprev'])) for p, v in _pc.items() if p in PRODUCTOS}
    vo = {}
    ah = {p: rg(f['auto'])*PRODUCTOS[p]['precio_compra'] for p, f in FLx.items() if p in PRODUCTOS}
    SENS[i].update(ventas_local={p: v for p, v in vl.items() if v > 0.5}, ventas_otros={p: v for p, v in vo.items() if v > 0.5}, ahorro_producto={p: v for p, v in ah.items() if v > 0.5})
    # el estrés del modelo baja el precio local de carnes, queso, tilapia y huevo y el precio de los chacinados, que también valúa su consumo propio
    s = sum(vl.get(p, 0) for p in ('pollo', 'cerdo', 'queso', 'tilapia', 'huevo')) + sum(vl.get(p, 0) + ah.get(p, 0) for p in ('chp', 'chl', 'chc'))
    s_tot = sum(vp.get(p, 0) for p in ('pollo', 'cerdo', 'queso', 'tilapia', 'huevo', 'chp', 'chl', 'chc'))
    SENS[i]['control_p95'] = dict(modelo=runs[f'S_p95_{i}']['aporte'] - d['resumen']['aporte'], lineal=-0.05*s, lineal_todo=-0.05*s_tot)
    _cp = SENS[i]['control_p95']
    if abs(_cp['modelo'] - _cp['lineal']) > 0.10 * abs(_cp['modelo']):   # alcance del cálculo lineal del navegador: se informa, no se amplía la tolerancia
        SENS[i]['aviso'] = (f"En la propuesta {i} el cálculo lineal se aparta más de 10 % de la simulación del modelo con precios 5 % más bajos: el modelo da {round(_cp['modelo']):,} y el cálculo lineal {round(_cp['lineal']):,} por año. ".replace(',', '.')
                            + "Con precios más bajos la red comercial cambia la mezcla de canales y conserva clientes con menos margen, y el navegador no reproduce ese ajuste. Para esta propuesta valen los escenarios adversos simulados con el modelo.")

# ------------------------------------------------------------------ actividades (31) con fichas de las cuatro implementaciones
GRUPO_ACT = dict(POC='Avicultura', POB='Avicultura', GAP='Avicultura', CEC='Porcicultura', CEK='Porcicultura', CEE='Porcicultura', CEB='Porcicultura', LEC='Porcicultura',
                 CHP='Agroindustria', CHL='Agroindustria', CHC='Agroindustria', QUE='Agroindustria', PRE='Agroindustria', MAN='Agroindustria',
                 VAB='Ganadería', VAK='Ganadería', VAS='Ganadería', VAKr='Ganadería', VASr='Ganadería', TIL='Acuicultura', GUR='Guadua', GUL='Guadua', GUB='Guadua',
                 PD='Comercialización', PD2='Comercialización', PV='Comercialización', CAF='Café y cacao', CAC='Café y cacao', MIE='Apicultura')
CLASE_N = dict(PL='Plano del núcleo', LAD='Ladera abierta', BAJ='Borde del bajo', SEC='Vegetación secundaria', BJD='Bajo', REC='Laderas fuertes', RIP='Riberas', BO2='Bosque de pendiente media', GRJ='Sitio de granjas sur-sudeste', GR2='Segundo sitio de granjas (a ubicar)')
POLI = dict(PL=['NUC', 'GRP'], LAD=['LAD'], BAJ=['GRB'], SEC=['SAF'], BJD=['BAJ'], REC=['REC'], RIP=['RIB'], GRJ=['BOS'], GR2=['BOS'])
acts = {}
for i in PUB:
    for fi in D[i]['fichas']:
        a = fi['a']; e = acts.setdefault(a, dict(a=a, n=fi['n'], u=fi['u'], grupo=GRUPO_ACT.get(a, 'Cultivos'), clase=fi['clase'], clase_n=CLASE_N.get(fi['clase'], 'Sin tierra propia'), poligonos=POLI.get(fi['clase'], []),
                                                 ubicacion=fi['ubicacion'], productos=list(fi['productos'].keys()), unidad=UNI.get(a, {}), por_impl={}))
        e['por_impl'][i] = dict({k: fi[k] for k in ('escala', 'superficie', 'facturacion', 'ahorro', 'costo', 'jornales', 'ganancia', 'inversion', 'capital_trabajo', 'agua_mes_seco', 'inicio', 'pleno', 'maiz_kg')},
                                productos=fi['productos'], Ly=D[i]['Ly'].get(a, [0.0]*NH))
for i in PUB:
    for a in D[i]['Ly']:
        if a not in acts and a in UNI:
            acts[a] = dict(a=a, n=UNI[a]['n'], u=UNI[a]['u'], grupo=GRUPO_ACT.get(a, 'Cultivos'), clase=UNI[a]['land'][0], clase_n=CLASE_N.get(UNI[a]['land'][0], 'Sin tierra propia'), poligonos=POLI.get(UNI[a]['land'][0], []), ubicacion='', productos=list(UNI[a]['out'].keys()), unidad=UNI[a], por_impl={})
# auditoría de cierre: economía por actividad con definiciones conciliadas (año por año y régimen 2042-2051)
for a, e in acts.items():
    for i in PUB:
        ea = D[i]['econ_act'].get(a)
        if not ea: e['por_impl'].pop(i, None); continue
        pi = e['por_impl'].setdefault(i, dict(productos={}, Ly=D[i]['Ly'].get(a, [0.0]*NH)))
        rg = ea['reg']
        pi.update(escala=max(ea['anual']['escala']), escala_reg=rg['escala'], unidad_fisica=ea['unidad_fisica'], produccion=ea['produccion'], produccion_reg=ea['produccion_reg'], inicio=ea['inicio'], pleno=ea['pleno'], anual=ea['anual'], reg=rg,
                  facturacion=rg['facturacion'], ahorro=rg['ahorro'], costo=rg['costo_directo'], margen=rg['margen'], aporte=rg['aporte'], jornales=rg['jornales'], superficie=rg['superficie'],
                  inversion=float(sum(ea['anual']['inversion'])), maiz_kg=rg['maiz_kg'], agua_mes_seco=rg['agua_mes_seco'])
        pi.pop('ganancia', None)
DESCARTADAS = dict(CEE='Engorde con lechón comprado: la Orden fijó cerdos en ciclo completo con vientres propios', CEB='Engorde con lechón y balanceado comprados: la Orden fijó cerdos en ciclo completo con vientres propios',
                   PD='Venta por pedidos individuales con entrega en puntos comunitarios: eliminada por la Orden el 11/12/2026', PD2='Venta por pedidos individuales en el segundo nivel de destinos: eliminada por la Orden el 11/12/2026',
                   PV='Punto de venta dimensionado por consumidores equivalentes: reemplazado por locales propios con costo completo (11/12/2026)', FLE='Camión por cada 1.000 consumidores: reemplazado por la logística del sistema comercial (11/12/2026)',
                   GUF='Guadua dentro del bosque de pendiente media: el bosque se preserva', VAF='Silvopastura dentro del bosque: el bosque se preserva', VAFr='Silvopastura dentro del bosque: el bosque se preserva')
CATALOGO = []
for a, u in UNI.items():
    if a in acts and any(acts[a]['por_impl'].values()): continue
    if a in DESCARTADAS: cl, mot = 'descartada', DESCARTADAS[a]
    elif a == 'POB': cl, mot = 'alternativa', 'Usaría techo de galpón que el sitio no tiene: los 3.240 m² los ocupa el módulo con alimento propio. Fuera del optimizador'
    elif (u.get('ub') or 0) <= 0: cl, mot = 'alternativa', 'Fuera del optimizador en la versión 13'
    else: cl, mot = 'alternativa', 'Estudiada por el optimizador y no elegida en ninguna implementación'
    CATALOGO.append(dict(a=a, n=u['n'], u=u.get('u', ''), clase=cl, motivo=mot, ub=u.get('ub')))
acts = {a: e for a, e in acts.items() if any(e['por_impl'].values())}
for e in acts.values():
    e['en_recomendada'] = REC in e['por_impl'] and (e['por_impl'][REC]['escala'] or 0) > 1e-6
    _en = [k for k in ('A', 'B', 'C') if k in e['por_impl'] and (e['por_impl'][k]['escala'] or 0) > 1e-6]; e['estado'] = ('incluida en ' + (', '.join(_en[:-1]) + ' y ' + _en[-1] if len(_en) > 1 else 'la propuesta ' + _en[0])) if _en else 'sin escala en las tres propuestas'
# clientes enteros (11/12/2026): el modelo trata la cantidad de clientes como continua; la plataforma la redondea hacia arriba
# por canal y localidad, igual que la tabla de la red comercial
_ent = lambda dct: int(sum(math.ceil(v - 0.05) for v in dct.values() if v > 0.05))
for im in IMPL:
    i = im['id']; wx_ = jl(V18B + 'web/%s.json' % im['run'])['comercial']['anios']
    for y, a in enumerate(wx_):
        D[i]['fisico'][y]['clientes'] = _ent(a['clientes'])
        COM['impl'][i]['serie'][y]['clientes'] = _ent(a['clientes'])
    COM['impl'][i]['clientes_red'] = int(sum(max(1, math.ceil(r['clientes'] - 0.05)) for r in COM['impl'][i]['red'] if r['canal'] not in ('LOC', 'ORI')))
# textos de la matriz de actividades de la versión 13
import importlib.util
spec = importlib.util.spec_from_file_location('c13', '/home/claude/v6/contenido13.py'); c13 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c13)
FMT = jl(V13 + 'datos13.json')['fmt']
_sc = COM['impl'][REC]['serie']; _rg = range(15, 25); _ad = {f['n']: f for f in COM['impl'][REC]['antes']}
_mil = lambda x: '{:,.0f}'.format(x).replace(',', '.')
FMT.update(com_red=f"Red de {COM['impl'][REC]['clientes_red']} clientes, {len(_sc[-1]['locales'])} locales propios y {_sc[-1]['camiones']} camión refrigerado",
           com_inv='USD ' + _mil(_ad['Inversión comercial de los primeros 10 años']['despues']) + ' en 10 años', com_dif=('Pérdida de USD ' if _ad['Aporte anual al seminario']['dif'] < 0 else 'Ganancia de USD ') + _mil(abs(_ad['Aporte anual al seminario']['dif'])) + ' por año frente al modelo comercial anterior')
def fm(s):
    try: return s.format(**FMT)
    except Exception: return re.sub(r'\{[^}]+\}', '(ver cifras de la versión 13.2)', s)
TXT = dict(matriz=[[fm(x) for x in row] for row in c13.MATRIZ], restr=[[fm(x) for x in row] for row in c13.RESTR], valid=[[fm(x) for x in row] for row in c13.VALID],
           protocolos=[[fm(x) for x in row] for row in c13.PROTOCOLOS], ejec=[[fm(x) for x in row] for row in c13.EJEC], mercado=[[fm(x) for x in row] for row in c13.MERCADO])

# ------------------------------------------------------------------ instalaciones
INST = []
for k, f in FIXD.items():
    anios = {i: D[i]['fix'].get(k) for i in PUB}
    INST.append(dict(k=k, n=f['n'], c=f['c'], vida=f.get('vida'), req=f['req'], tipo='instalacion', anios=anios, usada=any(v is not None for v in anios.values())))
for k, f in WATD.items():
    anios = {i: D[i]['wat'].get(k) for i in PUB}
    INST.append(dict(k=k, n=f['n'], c=f['c'], vida=f.get('vida'), m3mes=f.get('m3mes'), tipo='agua', anios=anios, usada=any(v is not None for v in anios.values())))
ESTADO_INST = dict(SIT='proyectada, condicionada a Agrocalidad', CAM='proyectada', BOD='proyectada', MOL2='proyectada, pendiente de cotización', SALm='proyectada, pendiente de cotización y habilitación',
                   SALA='proyectada, pendiente de habilitación sanitaria', LAC='proyectada, pendiente de habilitación sanitaria', PRES='proyectada', SIT2='condicionada: falta ubicar el sitio y la aprobación de Agrocalidad',
                   POZO2='condicionada a la licencia de agua', POZO3='condicionada a la licencia de agua', ALB='condicionada a estudio hidráulico y autorización',
                   RES1='proyectada', RES2='proyectada', TEC='proyectada con los techos de los galpones', PIL='proyectada', FRIO='proyectada, pendiente de cotización')
for e in INST: e['estado'] = ESTADO_INST.get(e['k'], 'proyectada')

# ------------------------------------------------------------------ cronograma (Gantt) derivado de los planes
GRP_G = {'Avicultura': 'Pollos', 'Porcicultura': 'Cerdos', 'Agroindustria': 'Agroindustria', 'Ganadería': 'Lechería', 'Acuicultura': 'Tilapia', 'Guadua': 'Guadua', 'Comercialización': 'Comercialización',
         'Café y cacao': 'Cultivos', 'Apicultura': 'Cultivos', 'Cultivos': 'Cultivos'}
def tareas(i):
    d = D[i]; T = []
    for a, ly in d['Ly'].items():
        ly = np.array(ly[:NH]); fin = ly.max()
        if fin < 1e-6: continue
        y0 = int(np.argmax(ly > 1e-6)); yp = int(np.argmax(ly >= 0.95*fin))
        inv = [p for p in d['partidas'] if p['k'] == a]; invv = inv[0]['v'] if inv else [0]*NH
        exp = [dict(anio=2027 + y, nivel=round(float(ly[y]), 2), inv=invv[y]) for y in range(1, NH) if ly[y] > ly[y-1] + 1e-6]
        nombre = acts[a]['n'] if a in acts else UNI.get(a, {}).get('n', a)
        T.append(dict(id=a, tipo='actividad', fila=GRP_G.get(GRUPO_ACT.get(a, 'Cultivos'), 'Cultivos'), n=nombre, inicio=2027 + y0, pleno=2027 + yp, fin=2051, unidad=UNI.get(a, {}).get('u', ''),
                      final=round(float(fin), 2), ampliaciones=exp, inversion=round(sum(invv)), trimestral=(y0 == 0), inicio_t=(trim27(a)[0] if y0 == 0 else 2027 + y0)))
    for k, y in list(d['fix'].items()) + list(d['wat'].items()):
        if y is None: continue
        f = FIXD.get(k) or WATD.get(k); inv = [p for p in d['partidas'] if p['k'] == k]
        # 2027 sigue el plan trimestral; desde 2028 cada obra se construye y se paga según el calendario constructivo
        # (sistema6.invreal): en general en la estación seca anterior al año en que entra en servicio
        if y == 2027: t0, t1 = (trim27(k) if k not in WATD else (2027.5, 2028.0))
        else:
            _ms = S6.CAL_REAL['jul_sep' if k.startswith('POZO') else 'jun_oct'] if k in WATD else S6.CAL_REAL[S6.CAL_TIPO.get(k, 'sep_nov')]
            t0, t1 = y + min(_ms) / 12.0, y + (max(_ms) + 1) / 12.0
        T.append(dict(id=k, tipo='obra', fila='Agua' if k in WATD else 'Obras e instalaciones', n=f['n'], inicio=y, pleno=y, fin=y, inicio_t=t0, fin_t=t1, servicio=y, inversion=round(f['c']), estado=ESTADO_INST.get(k, 'proyectada'), req=f.get('req', [])))
    ci_ = COM['impl'][i]; lcn_ = {l['id']: l['n'] for l in COM['localidades']}
    T.append(dict(id='COM_red', tipo='actividad', fila='Comercialización', n='Red comercial: comercios, instituciones y mayoristas', inicio=2027, pleno=2030, fin=2051, unidad='clientes',
                  final=round(ci_['serie'][-1]['clientes']), ampliaciones=[], inversion=0, trimestral=True, inicio_t=2027.58))
    for l_, y_ in sorted(ci_['apertura'].items(), key=lambda kv: kv[1]):
        T.append(dict(id='LOC_' + l_, tipo='obra', fila='Comercialización', n='Local propio en ' + lcn_[l_], inicio=y_, pleno=y_, fin=y_, inicio_t=y_ + min(S6.CAL_REAL['nov_dic']) / 12.0, fin_t=y_, servicio=y_,
                      inversion=round(COM['param']['local_inv']), estado='condicionada a la prueba comercial y al relevamiento de locales', req=['V1', 'V9']))
    for k_, y_ in enumerate(ci_['camiones_compra']):
        T.append(dict(id='CAMION_%d' % k_, tipo='obra', fila='Comercialización', n='Camión con furgón refrigerado' + (' adicional' if k_ else ''), inicio=y_, pleno=y_, fin=y_,
                      inicio_t=(2027.5 if y_ == 2027 else y_), fin_t=(2027.58 if y_ == 2027 else y_ + 0.25), inversion=round(COM['param']['camion']), estado='proyectada', req=[]))
    r = d['resumen']
    for k, n in (('mes_ext', 'Máximo déficit de caja'), ('primer_flujo', 'Primer flujo anual positivo'), ('primer_transferible', 'Primer excedente transferible'), ('anio60', '60 % del gasto del seminario'), ('madura', 'Plena producción')):
        v = r.get(k)
        if v: T.append(dict(id='H_' + k, tipo='hito', fila='Hitos financieros', n=n, inicio=(2027 + (v - 1)//12 if k == 'mes_ext' else v), mes=(v if k == 'mes_ext' else None), detalle=(mes_txt(v) if k == 'mes_ext' else str(v))))
    return T
GANTT = {i: tareas(i) for i in PUB}
_g95 = DEF['grid']
_pc = lambda v: ('%.1f' % (100 * v)).replace('.', ',') + ' %'
_fuera = [i for i in ('A', 'B', 'C') if not _g95[i]['p95']['dentro']]; _neg = [i for i in ('A', 'B', 'C') if _g95[i]['p95']['e20'] < 0]
_tr = [f"de {_pc(_g95[i]['p100']['cobT'])} a {_pc(_g95[i]['p95']['cobT'])} en {i}" for i in ('A', 'B', 'C')]
TXT_V1 = ('Con precios de venta 5 % más bajos la cobertura baja ' + ', '.join(_tr[:-1]) + ' y ' + _tr[-1]
          + ('. Las tres siguen dentro de su presupuesto con el plan fijo' if not _fuera else '. ' + ' y '.join(_fuera) + (' pasan' if len(_fuera) > 1 else ' pasa') + ' su presupuesto con el plan fijo')
          + ('' if not _neg else ('; ' + ' y '.join(_neg) + (' quedan' if len(_neg) > 1 else ' queda') + ' con VAN económico negativo')))
VALIDACIONES = [
    dict(id='V1', n='Pruebas comerciales con lotes propios en comercios e instituciones', que='Precio, volumen semanal, frecuencia, plazo de pago, requisitos de calidad, devoluciones y recompra de carnicerías, pollerías, tiendas, restaurantes, hoteles e instituciones de Pedro Pablo Gómez, Jipijapa, Paján y Puerto López',
         porque=TXT_V1 + '. La capacidad de cada canal es una hipótesis de participación alcanzable',
         como='Lotes propios ofrecidos a establecimientos reales con precio por escrito y una planilla por establecimiento: kg, precio, plazo, devoluciones y recompra. Ningún contacto en nombre de la Orden sin su autorización', quien='Responsable comercial designado por la Orden', cuando='relevamiento de precios en 2035 y 2036; pruebas con los primeros lotes de 2037', t0=2035.0, t1=2037.99,
         condiciona='Ampliación de pollos y cerdos, primer local propio en Jipijapa y ritmo de la red comercial', desfavorable='Se frena la ampliación de las carnes y la red queda en los clientes que compran'),
    dict(id='V2', n='Infiltración del bajo', que='Pérdida de agua de un pozo de prueba en el bajo durante una semana de seca', porque='Con más de 2,5 mm por día los estanques sin revestir no sostienen las 2 ha de tilapia',
         como='Pozo de prueba de 1 m, regla graduada y lectura diaria', quien='Encargado de granja', cuando='junio de 2027', t0=2027.42, t1=2027.5, condiciona='Estanques de tilapia', desfavorable='Revestimiento o menos superficie de estanques'),
    dict(id='V4', n='Respuesta de Agrocalidad', que='Consulta formal sobre distancias del sitio avícola y del segundo sitio porcino', porque='La Resolución 0286 pide 3 km a centros poblados y el seminario está a 583 m de los galpones',
         como='Oficio con croquis, coordenadas y programa de bioseguridad', quien='Padre administrador con veterinario autorizado', cuando='consulta preliminar en el primer semestre de 2027; trámite formal en 2035 y 2036', t0=2027.0, t1=2027.5, condiciona='Toda la obra avícola de 2037 y la granja porcina comercial', desfavorable='Traslado del diseño a otro sitio con los mismos módulos'),
    dict(id='V5', n='Presupuesto de galpones', que='Cotización de cubierta, malla, cortinas, equipo y estructura de caña', porque='El galpón de guadua depende de un presupuesto con precios supuestos', como='Tres cotizaciones en Jipijapa y Portoviejo por rubro',
         quien='Padre administrador', cuando='2035 y 2036, antes de la obra de 2037', t0=2035.5, t1=2036.5, condiciona='Elección entre construcción convencional y caña guadua para cada sección', desfavorable='Sección convencional solo si la caja la paga con un mes de reserva; si no, se atrasa'),
    dict(id='V6', n='Verificación territorial y térmica del diseño avícola', que='Levantamiento del sitio con nivel y GPS y registro de temperatura y humedad', porque='El relieve del bloque sur es estimado y la densidad por mes es un supuesto',
         como='Dos registradores de temperatura y humedad en el sitio y replanteo de las terrazas', quien='Encargado de granja con un topógrafo', cuando='enero de 2027 en adelante', t0=2027.0, t1=2028.0, condiciona='Replanteo de galpones y densidad de cada mes', desfavorable='Décima sección o menor densidad'),
    dict(id='V7', n='Autorización del desmonte', que='Permiso para el desmonte de hasta 0,7 ha de bosque en el sitio avícola y del camino', porque='El sitio sur-sudeste es bosque en 95 % según la clasificación de uso', como='Trámite ante el Ministerio de Ambiente con el plano del sitio',
         quien='Padre administrador', cuando='2036, antes de la obra del sitio y del camino', t0=2036.0, t1=2036.5, condiciona='Terrazas y camino del sitio avícola', desfavorable='Búsqueda de otro sitio sin bosque'),
    dict(id='V8', n='Inventario del guadual existente', que='Cañas maduras aprovechables del guadual cercano a Lepanto', porque='La plantación propia da caña recién en 2031 y las primeras cinco secciones necesitan 850 cañas', como='Conteo por matas con marca de edad', quien='Encargado de granja', cuando='enero de 2027', t0=2027.0, t1=2027.08,
         condiciona='Galpones de caña antes de 2031', desfavorable='Compra de caña o construcción convencional'),
    dict(id='V9', n='Locales propios y mayoristas', que='Alquiler, permisos y flujo de público de tres locales disponibles en Jipijapa y Paján antes del primer local; precio y volumen de dos mayoristas para el pollo de los años de crecimiento; compradores de legumbres y maní en cáscara',
         porque='El local propio es el canal de mayor margen y su capacidad es una hipótesis; el mayorista coloca lo que la red todavía no vende', como='Relevamiento de locales con contrato modelo y dos cotizaciones de mayoristas por escrito',
         quien='Responsable comercial', cuando='2036, antes del primer local', t0=2036.0, t1=2036.75,
         condiciona='Apertura de locales, ventas a mayoristas y ventas de legumbres y maní en cáscara', desfavorable='Sin local, la venta sigue a comercios e instituciones con menor margen; sin mayorista, menos lotes de pollo en los años de crecimiento'),
    dict(id='V10', n='Análisis del suero y prueba de consumo', que='Materia seca, proteína, lactosa, sodio y acidez del suero de la quesería propia, y consumo voluntario de los cerdos de 25 a 60 kg',
         porque='La composición del suero es la de referencia y la ración con suero supone hasta 25 % de su materia seca', como='Dos muestras de suero en laboratorio y dos semanas de registro de consumo, peso y diarrea en un corral',
         quien='Encargado de la planta láctea con el veterinario', cuando='solo si en el futuro se incorpora una quesería: ninguna propuesta definitiva la tiene', t0=2042.0, t1=2042.0,
         condiciona='Uso del suero en la ración', desfavorable='Se baja la inclusión o el suero va a la compostera; el modelo vuelve a la dieta aprobada'),
    dict(id='V11', n='Inventario de frutales existentes', que='Aguacates, naranjos y limoneros del predio: cantidad, edad, estado y ubicación',
         porque='Los archivos del proyecto no registran ese inventario; el plan los toma como plantas nuevas', como='Recorrida con GPS árbol por árbol y foto de cada uno',
         quien='Encargado de granja', cuando='enero de 2027', t0=2027.0, t1=2027.08,
         condiciona='Cantidad de plantas nuevas de cada especie y fecha de la primera cosecha', desfavorable='Sin efecto: el plan ya compra todas las plantas'),
    dict(id='V12', n='Comprador de caña', que='Carta de intención de un comprador profesional de caña curada: volumen anual, precio, calidad y lugar de entrega',
         porque='La caña sostiene las tres propuestas. Sin comprador ninguna es rentable y todas pasan su presupuesto. El comprador de hasta 17.000 cañas es potencial',
         como='Reunión con el comprador identificado por la Orden y carta firmada; contrato antes de construir la planta de preservado. Ningún contacto en nombre de la Orden sin su autorización', quien='Superior de la Orden con el padre administrador',
         cuando='antes de enero de 2028 la carta; antes de la planta el contrato', t0=2027.0, t1=2028.0, condiciona='Expansión de la guadua y planta de preservado', desfavorable='Se detiene la expansión de la guadua y la caña se vende rolliza o curada en origen; la explotación se reevalúa'),
    dict(id='V13', n='Prendimiento de la guadua', que='Matas vivas y vigorosas por hectárea plantada, a los 6 y a los 12 meses', porque='La cosecha y la caja de la planta dependen de la plantación lograda; el escenario de 20 % menos de caña muestra la sensibilidad',
         como='Conteo por parcelas marcadas en riberas, laderas fuertes y bajo', quien='Encargado de granja', cuando='julio de 2027 a diciembre de 2028', t0=2027.5, t1=2028.92,
         condiciona='Ritmo de la plantación de guadua y reposición de matas', desfavorable='Replante de lo perdido antes de ampliar; menos caña para la planta'),
    dict(id='V14', n='Personal para contratar por oficio', que='Jornaleros, permanentes y personal de transformación (faena, chacinados y preservado de caña) disponibles en Pedro Pablo Gómez y Jipijapa',
         porque='El plan contrata por etapas a USD 20 por jornal. B y C llegan a 486 y 536 jornales contratados en el mes de mayor trabajo',
         como='Registro de personas disponibles por oficio y por mes del año', quien='Padre administrador', cuando='primer semestre de 2027', t0=2027.0, t1=2027.5,
         condiciona='Calendario de contratación de cada etapa', desfavorable='Contratación en localidades vecinas o variante de la misma propuesta con contratación limitada'),
    dict(id='V15', n='Rendimientos observados', que='Caña por hectárea, supervivencia y conversión de los primeros lotes de pollos y cerdos, rinde de la huerta, frutales y tilapia',
         porque='Los rendimientos son supuestos documentados. Cada punto de supervivencia de pollos y cada 1 % de conversión cambian el VAN económico en miles de dólares',
         como='Registro productivo por lote, parcela y estanque contra el plan', quien='Encargado de granja con el responsable de cada actividad', cuando='desde 2027 en cada actividad', t0=2027.0, t1=2042.0,
         condiciona='Cada ampliación de la escala', desfavorable='La ampliación se posterga hasta alcanzar el rendimiento del plan')]
for i in PUB:
    for k_, n_ in (('prim', 'Primera transferencia al seminario'), ('prims', 'Transferencias todos los años desde'), ('madur', 'Maduración de las transferencias')):
        v_ = DEF['props'][i]['m'].get(k_)
        if v_: GANTT[i].append(dict(id='H_' + k_, tipo='hito', fila='Hitos financieros', n=n_, inicio=v_, mes=None, detalle=str(v_)))
for i in PUB:
    for v in VALIDACIONES: GANTT[i].append(dict(id=v['id'], tipo='validacion', fila='Validaciones y permisos', n=v['n'], inicio=v['t0'], fin=v['t1'], trimestral=True, condiciona=v['condiciona']))

# ------------------------------------------------------------------ plan de ejecución de 2027
Q1 = ('VAS', 'VAB', 'VAK', 'VASr', 'CAF', 'MIE', 'HUE', 'VIV', 'BEN', 'EXT', 'RIE', 'FRU', 'PLA', 'GUR', 'ARR', 'TOS', 'MZP', 'MZB', 'LEG', 'MNI', 'MAN')
Q2 = ('SIT', 'CAM', 'MOL2', 'BOD', 'SALm', 'CEC', 'GAP', 'PD', 'PIL')
DES27 = {}
for i in PUB:
    mi = -(np.array(D[i]['mensual']['inversion_fija'][:12]) + np.array(D[i]['mensual']['capital_trabajo'][:12]))   # versión 30: caja de 2027 con el calendario constructivo
    DES27[i] = dict(T1=round(float(mi[0:3].sum())), T2=round(float(mi[3:6].sum())), S2=round(float(mi[6:12].sum())), plan_2027=round(float(sum(p['v'][0] for p in D[i]['partidas']))))
EJEC27 = [   # versión 30: el plan de 2027 de las tres propuestas definitivas (cultivos, guadua en preparación, pruebas y trámites; las carnes empiezan en 2037)
    dict(t='T1', tipo='trámite', n='Consulta preliminar a Agrocalidad sobre el sitio avícola y el segundo sitio porcino, para las carnes de 2037', resp='Padre administrador con veterinario autorizado', estado='planificada', cond='V4'),
    dict(t='T1', tipo='relevamiento', n='Inventario del guadual existente cerca de Lepanto', resp='Encargado de granja', estado='planificada', cond='V8'),
    dict(t='T1', tipo='relevamiento', n='Inventario de aguacates, naranjos y limoneros existentes', resp='Encargado de granja', estado='planificada', cond='V11'),
    dict(t='T1', tipo='trámite', n='Registro de personas disponibles por oficio para el calendario de contratación', resp='Padre administrador', estado='planificada', cond='V14'),
    dict(t='T1', tipo='trámite', n='Trámite de agua para los pozos y el riego', resp='Padre administrador', estado='planificada'),
    dict(t='T1', tipo='siembra', n='Siembra de maíz, arroz, legumbres, plátano y huerta; 0,5 ha de café; primeros frutales', resp='Encargado de cultivos', estado='planificada'),
    dict(t='T1', tipo='animales', n='Compra de 20 vientres lecheros y 10 colmenas', resp='Encargado de granja', estado='planificada'),
    dict(t='T2', tipo='obra', n='Bodega, silos y planta de alimento', resp='Contratista con la cuadrilla', estado='planificada'),
    dict(t='T2', tipo='validación', n='Prueba de infiltración del bajo', resp='Encargado de granja', estado='planificada', cond='V2'),
    dict(t='T2', tipo='guadua', n='Chusquines de guadua en el vivero para la plantación de 2028', resp='Trabajadores de la Orden', estado='planificada'),
    dict(t='T3', tipo='comercial', n='Reunión con el comprador potencial de caña y gestión de la carta de intención', resp='Superior de la Orden con el padre administrador', estado='condiciona la expansión de la guadua', cond='V12'),
    dict(t='T3', tipo='guadua', n='Preparación de riberas, laderas fuertes y bajo para la plantación de guadua y parcelas de control de prendimiento', resp='Trabajadores de la Orden', estado='planificada', cond='V13'),
    dict(t='T4', tipo='comercial', n='Venta en origen de la primera producción', resp='Padre administrador', estado='planificada'),
    dict(t='T4', tipo='decisión', n='Revisión de la Orden en enero de 2028 antes de plantar la guadua y de cavar los estanques: carta de intención del comprador de caña y prueba de infiltración del bajo', resp='Superior con dos padres', estado='planificada')]
# auditoría de cierre: el texto de las tareas que dependen del plan sale del plan de 2027 de cada implementación
def _l0(i, a): return float(D[i]['Ly'].get(a, [0.0])[0] or 0.0)
def _nf(x, d=2):
    s = ('%.' + str(d) + 'f') % x; s = s.rstrip('0').rstrip('.') if '.' in s else s; return s.replace('.', ',')
def _lista(xs):
    xs = [x for x in xs if x]; return '' if not xs else (xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' y ' + xs[-1])
def _siembra(i):
    c = [('maíz', _l0(i, 'MZP') + _l0(i, 'MZB')), ('arroz', _l0(i, 'ARR')), ('legumbres', _l0(i, 'LEG')), ('plátano', _l0(i, 'PLA')), ('huerta', _l0(i, 'HUE')), ('café', _l0(i, 'CAF')), ('frutales', _l0(i, 'FRU')), ('maní de invierno', _l0(i, 'MNI'))]
    return 'Siembra de ' + _lista([f'{_nf(v)} ha de {n}' for n, v in c if v > 1e-6])
def _animales(i):
    vacas = round(10*sum(_l0(i, a) for a in ('VAK', 'VAS', 'VAB'))); prop = round(10*sum(_l0(i, a) for a in ('VAKr', 'VASr'))); col = round(10*_l0(i, 'MIE')); gal = round(100*_l0(i, 'GAP'))
    x = _lista([f'{vacas} vientres lecheros' if vacas else '', f'{col} colmenas' if col else '', f'{gal} gallinas para el gallinero existente' if gal else ''])
    y = (f'{prop} vaquillona{"s" if prop > 1 else ""} preñada{"s" if prop > 1 else ""} de la Orden al rodeo') if prop else ''
    return (('Compra de ' + x) if x else '') + ('. Incorporación de ' + y if (x and y) else ('Incorporación de ' + y if y else '')) or None
def _galpon(i):
    return None if _l0(i, 'POC') <= 0 else 'Primera sección de galpón de 12 × 30 m' + (' y corral de traspatio de hasta 10 madres' if _l0(i, 'CEC') > 0 else '') + ', entre el segundo y el tercer trimestre'
_FIX27N = dict(BOD='bodega y silos', MOL='molino de martillos y mezcladora chicos', BEN='despulpadora y marquesina de secado de café', EXT='extractor apícola', VIV='vivero bajo sombra', RIE='conducción y cabezal de riego')
def _obras27(i):
    x = [n for k, n in _FIX27N.items() if D[i]['fix'].get(k) == 2027]; return ('Obras de 2027: ' + _lista(x)) if x else None
_PV27 = dict(huevo='huevos', miel='miel', manic='maní en cáscara', maiz='maíz', cafe='café', legum='legumbres', tomate='hortalizas')
def _venta27(i):
    x = [n for p, n in _PV27.items() if sum(D[i]['ventas_producto'].get(p, [0])[:1]) > 0.5]; return ('Venta en origen de ' + _lista(x)) if x else None
def _plantas(i):
    x = _lista([n for k, n in (('LAC', 'planta láctea'), ('SALA', 'sala de chacinados'), ('TOS', 'tostadora de maní'), ('PRES', 'planta de preservado de caña')) if D[i]['fix'].get(k) == 2027])
    return ('Obra de ' + x) if x else None
_dinam = {'Siembra de maíz, arroz, legumbres, plátano y huerta; 0,5 ha de café; primeros frutales': _siembra, 'Compra de 20 vientres lecheros y 10 colmenas': _animales,
          'Bodega, silos y planta de alimento': _obras27, 'Venta en origen de la primera producción': _venta27,
          'Plantación de 3 ha de guadua en riberas con chusquines del predio': lambda i: (f"Plantación de {_nf(_l0(i, 'GUR') + _l0(i, 'GUL') + _l0(i, 'GUB'))} ha de guadua en riberas con chusquines del predio" if _l0(i, 'GUR') + _l0(i, 'GUL') + _l0(i, 'GUB') > 0 else None)}
for e in EJEC27:
    f = _dinam.get(e['n'])
    if f: e['por_impl'] = {i: f(i) for i in PUB}; e['n'] = e['por_impl'][REC] or e['n']
    if e['n'].startswith('Primera sección de galpón'): e['hasta'] = 'T3'

# ------------------------------------------------------------------ territorio
TERR = dict(total_ha=106.98, clases={i: D[i]['tierra'] for i in PUB}, clase_n=CLASE_N, poligonos_clase=POLI,
            disponible_produccion=sum(v['disponible'] for k, v in D[REC]['tierra'].items() if k not in ('GRJ', 'GR2', 'BO2')),
            usada_produccion={i: sum(v['usada'] for k, v in D[i]['tierra'].items() if k not in ('GRJ', 'GR2', 'BO2')) for i in PUB},
            distancias=dict(seminario=583, lepanto_olor=723, lepanto_obra=902, casa_parroquial=3930, entrada=1044),
            bosque_sitio_ha=0.68, nota_bosque='El sitio avícola sur-sudeste está dentro del bosque del bloque sur. El relevamiento midió 0,68 ha de bosque y 0,49 ha de vegetación secundaria en el sitio y unos 0,3 ha de franja del camino. El desmonte necesita autorización.')

# ------------------------------------------------------------------ avícola
A = AV; P = A['pres']; CJ = A['conj']; m2l = A['mod']['m2_lote']
AVI = dict(base=A['base'], clima=A['clima'], dens=A['dens'], minimo=A['minimo'], conf=A['conf'], pres=P, conj=CJ, mo=A['mo'], mod=A['mod'], extra_edificio=A['extra_edificio'],
           terr=dict(az=A['terr']['3x90']['az'], galpones=[{k: g[k] for k in ('cx', 'cy', 'L', 'f25', 'f20', 'cota', 'desnivel', 'corte_m3')} for g in A['terr']['3x90']['galpones']],
                     corte=A['terr']['3x90']['corte_m3'], este_oeste=A['terr']['3x90']['este_oeste'], variante=dict(corte=A['terr']['72_99_99']['corte_m3'], f25=A['terr']['72_99_99']['f25_min']),
                     sep24=dict(f25=A['terr']['3x90_sep24']['f25_min'], corte=A['terr']['3x90_sep24']['corte_m3']), ampliaciones=[{k: a.get(k) for k in ('galpon', 'lado', 'cabe', 'f25', 'motivo')} for a in A['terr']['ampliaciones']],
                     sitio=A['terr']['sitio'], distancias=A['terr']['distancias']),
           ross=dict(abierto=[20, 25], abierto_calor=[16, 18], controlado=30, ancho=[9, 12], alero_min=2.5, fuente='F_ROSS'),
           objetivo_usuario=dict(d_calor=7.5, d_normal=10.4, ciclos_calor=2, ciclos_normal=4, m2=3240, total=3240*(2*7.5 + 4*10.4)),
           fcr=dict(alimento_lote=434, kg_ave=4.34, kg_ave_faenada=4.34/0.95, fcr_vivo=4.34/0.95/2.4, ross_42d=dict(peso=2968, fcr=1.51, fuente='F_ROSS_PO')))
comp = dict(
    v13=dict(galpones='sin forma definida', m2=3631, cubierta=None, plataforma=None, sim_media=20890, sim_max=None, ciclos=None, pollitos=181550, faenados=172473, carne=310450,
             obra=3631*70.0, plataforma_usd=3631*5.1, equipo=3631*30.0, ct=66182, alimento=788, agua=round(1815.5*0.1*12), energia=None, jor_obra=round(1815.5*3), jor_oper=5446, costo_oper=699331, ganancia=457322,
             sitio=8000, bodega=1800),
    conv=dict(galpones='3 de 12 × 90 m en 9 secciones', m2=3240, cubierta=P['techo_m2']*3, plataforma=3*16*90, sim_media=A['conf']['medio'][1]['aves_sim_media'], sim_max=A['conf']['medio'][1]['aves_sim_max'],
              ciclos=round(365/60, 2), pollitos=181550, faenados=172473, carne=310450, obra=3240*70.0, plataforma_usd=3240*5.1, equipo=3240*30.0, ct=66182, alimento=788, agua=CJ['agua']['total'], energia=CJ['energia']['total'],
              jor_obra=round(3240*1.5), jor_oper=5446, costo_oper=699331, ganancia=457322, sitio=12000, bodega=6200),
    guad=dict(galpones='3 de 12 × 90 m en 9 secciones', m2=3240, cubierta=P['techo_m2']*3, plataforma=3*16*90, sim_media=A['conf']['medio'][1]['aves_sim_media'], sim_max=A['conf']['medio'][1]['aves_sim_max'],
              ciclos=round(365/60, 2), pollitos=181550, faenados=172473, carne=310450, obra=3*P['obra'], plataforma_usd=3240*5.1, equipo=3*P['equipo_total'], ct=66182, alimento=788, agua=CJ['agua']['total'], energia=CJ['energia']['total'],
              jor_obra=3*P['jornales_total'], jor_oper=5446, costo_oper=699331, ganancia=457322, sitio=12000, bodega=6200))
for k in comp: comp[k]['inv_total'] = comp[k]['obra'] + comp[k]['plataforma_usd'] + comp[k]['equipo'] + comp[k]['ct']
comp.pop('v13', None); AVI['comparacion'] = comp            # sin la columna de la versión 13 (11/12/2026)
AVI['consulta'] = open('/home/claude/v13/avi/doc_avi.md').read().split('## Consulta formal a Agrocalidad')[1].split('## Diseño vigente')[0].strip()
NORMA = dict(
    r0286=[dict(n='13.1.1', t='3 km en línea recta a centros poblados; más de 200 m de vías troncales, más de 50 m de caminos vecinales secundarios y 30 m de caminos de tercer orden.', exc='Sin excepción escrita'),
           dict(n='13.1.2', t='3 km a otros predios avícolas, del mismo o de distinto propietario.', exc='Sin excepción'),
           dict(n='13.1.3', t='3 km a criaderos de aves de exhibición, centros de concentración de aves vivas, faenamiento o derivados avícolas, plantas de abono avícola y granjas porcinas comerciales e industriales.',
                exc='Exentas las plantas de incubación, los centros de derivados avícolas y las granjas porcícolas de la misma empresa o propietario, con bioseguridad y operación independiente'),
           dict(n='13.1.4', t='3 km a basureros, rellenos sanitarios, humedales y lagunas con aves silvestres o migratorias.', exc='Sin excepción escrita'),
           dict(n='13.2.3 j', t='20 m entre galpón y galpón.', exc=''), dict(n='13.2.3 k', t='Casos especiales a una comisión técnica jurídica.', exc=''),
           dict(n='14.3 d', t='En una repotenciación, el galpón nuevo queda a dos veces su ancho de los demás.', exc='')],
    r0287=[dict(n='6.1.1', t='3 km en línea recta, sin barreras, a otras granjas porcinas, granjas avícolas, centros poblados urbanos, plantas de alimento, camales, concentraciones de animales y rellenos.', exc=''),
           dict(n='6.1.2', t='Con menos de 3 km se analizan barreras naturales, zona, fuentes de agua, vías y bioseguridad.', exc=''),
           dict(n='6.1.3', t='Exentas las granjas de ciclo completo con faenamiento o procesamiento propios y las granjas avícolas comerciales o industriales de la misma empresa o propietario.', exc='Con bioseguridad y sin contaminación cruzada. No nombra otras granjas porcinas del mismo propietario'),
           dict(n='6.1.4', t='La ampliación en el mismo sitio autorizado se comunica por escrito a la Agencia.', exc='')],
    categorias_aves=[['Autoconsumo', '1 a 100'], ['Traspatio comercial', '101 a 1.000'], ['Comercial pequeña', '1.001 a 10.000'], ['Comercial mediana', '10.001 a 22.500'], ['Comercial grande', '22.501 a 150.000'], ['Industrial', 'más de 150.000']],
    categorias_cerdos=[['Traspatio comercial', '2 a 10 madres, 11 a 110 cerdos'], ['Comercial pequeño', '11 a 15 madres, 111 a 160 cerdos'], ['Comercial', '16 a 300 madres, 161 a 3.300 cerdos'], ['Industrial', 'más de 300 madres']],
    aplicacion=[['Galpones de pollos y granja porcina comercial propia', '700 m o más dentro del predio', 'Exenta por 13.1.3 de la 0286 y 6.1.3 de la 0287', 'A confirmar por escrito'],
                ['Galpones de pollos y sala propia de chacinados', 'Mismo predio', 'Exenta por 13.1.3 como centro de derivados del mismo propietario', 'A confirmar por escrito'],
                ['Galpones de pollos y faena avícola propia', 'Mismo sitio', 'El 13.1.3 nombra el faenamiento en la regla y no en la lista de exentos', 'Consulta'],
                ['Galpones de pollos y centros poblados', 'Seminario a 583 m; Lepanto entre 723 y 902 m; casa parroquial a 3.930 m', 'Sin excepción escrita', 'Consulta. Decide el sitio'],
                ['Galpones y gallinero de 300 ponedoras del seminario', 'Unos 580 m', 'El 13.1.2 no exime predios avícolas del mismo propietario', 'Consulta'],
                ['Galpones y estanques de tilapia', 'Unos 790 m', 'El 13.1.4 habla de humedales y lagunas con aves silvestres', 'Consulta'],
                ['Galpones y granjas avícolas de terceros', 'No relevado', '3 km sin excepción', 'Relevar con Agrocalidad'],
                ['Granja porcina comercial y cerdos de traspatio propios', 'Sitios distintos del predio', 'El 6.1.3 no nombra otras granjas porcinas del mismo propietario', 'Consulta'],
                ['Granja porcina y planta de alimento propia', 'Mismo predio', 'El 6.1.1 incluye las plantas de alimento', 'Consulta']],
    efecto_territorial='Las exenciones resuelven la convivencia de pollos, cerdos y procesamiento del mismo propietario dentro del predio. No acortan la distancia a centros poblados ni a granjas de terceros. Mientras Agrocalidad no responda, ningún camino, plataforma ni inversión cambia: el diseño queda igual y condicionado.')

# ------------------------------------------------------------------ agua
# ------------------------------------------------------------------ demografía del seminario (corrección del 11/12/2026)
def _demo_bloque(demo):
    pm = S6.poblacion_mensual(demo, ny=25); mv = demo['mes_vacaciones'] - 1
    meses = [m for m in range(12) if m != mv]
    anual = dict(seminaristas=[], padres=[], ingresos=[], egresos=[], residentes=[], gasto=[])
    for y in range(25):
        sl = slice(12*y, 12*y + 12); res = pm['residentes'][sl]; sem = pm['seminaristas'][sl]
        anual['seminaristas'].append(round(float(sem[meses].mean()), 4)); anual['padres'].append(float(demo['padres']))
        anual['ingresos'].append(float(pm['ingresos'][sl].sum())); anual['egresos'].append(float(pm['egresos'][sl].sum()))
        anual['residentes'].append(round(float(res[meses].mean()), 4))
        anual['gasto'].append(round(float(sum(res[m]*S6.G['gpp'] for m in meses)), 2))
    gm = [round(float(pm['presentes'][k]*S6.G['gpp']), 2) for k in range(12*25)]
    coh = [dict(ingreso=int(k), personas=float(v), egreso=int(k + demo['duracion'])) for k, v in sorted(pm['cohortes'].items()) if v > 0]
    return dict(anual=anual, mensual=dict(residentes=[float(x) for x in pm['residentes']], presentes=[float(x) for x in pm['presentes']], gasto=gm,
                                          seminaristas=[float(x) for x in pm['seminaristas']], ingresos=[float(x) for x in pm['ingresos']], egresos=[float(x) for x in pm['egresos']]),
                cohortes=coh, hipotesis=demo['hipotesis'])
DEMOG = dict(param=dict(seminaristas0=16, padres=4, ingreso=8, duracion=9, gasto_mes=S6.G['gpp'], meses=11, gasto_persona=S6.G['gpp']*11, tope=100,
                        mes_ingreso=S6.DEMO_CENTRAL['mes_ingreso'], mes_vacaciones=S6.DEMO_CENTRAL['mes_vacaciones'], gasto_actual=20*S6.G['gpp']*11, gasto_max=GASTO_MAX, gasto_reg=GASTO),
             central=_demo_bloque(S6.DEMO_CENTRAL), alternativa=_demo_bloque(S6.DEMO_UNIFORME),
             supuestos=['Población actual de 20 personas: 16 seminaristas y 4 padres. Dato de la Orden.',
                        'Ingreso de 8 seminaristas por año y formación de 9 años. Dato de la Orden.',
                        'Gasto de USD 450 por persona y por mes durante 11 meses: USD 4.950 por año. Dato de la Orden.',
                        'Un mes de vacaciones con la casa vacía: diciembre, según la definición de la Orden. No es un egreso.',
                        'Cuatro padres residentes durante todo el horizonte. Hipótesis central de la Orden.',
                        'Ingresos y egresos en mayo de cada año: supuesto provisional, sin fecha informada por la Orden.',
                        'Los 16 seminaristas actuales son dos cohortes de 8 que ingresaron en 2025 y 2026: supuesto provisional, sin antigüedad informada por la Orden. La alternativa los reparte en los nueve años.',
                        'Los egresados no se quedan como padres residentes.'])
# cálculo A: flujos publicados antes de la corrección con el gasto nuevo; antes: indicadores publicados
_ANT = jl('/home/claude/demo/proyecto_antes_demografia.json')
_gser = DEMOG['central']['anual']['gasto']
for im in IMPL:
    i = im['id']; r = runs[im['run']]
    D[i]['antes_demo'] = OLD['impl'][i]['antes_demo']; D[i]['calculo_a'] = OLD['impl'][i]['calculo_a']   # corrección demográfica del 11/12/2026: valores publicados
    fb = D[i]['fuentes']['anual']; apn, cjn = r['ap'], r['cj']
    D[i]['cobertura_anual'] = dict(gasto=_gser[:NH], economica=[apn[k]/_gser[k] for k in range(NH)], monetaria=[cjn[k]/_gser[k] for k in range(NH)],
                                   restante=[max(0.0, _gser[k] - apn[k]) for k in range(NH)], retiro=fb['retiro'][:NH], evitado=[round(float(x), 2) for x in r['evitado_serie'][:NH]])
    D[i]['resumen']['retiros_10'] = float(sum(fb['retiro'][:10])); D[i]['resumen']['retiros_20'] = float(sum(fb['retiro'][:NH]))
    D[i]['resumen']['primer_retiro'] = next((2027 + k for k, v in enumerate(fb['retiro']) if v > 0.5), None)

# ------------------------------------------------------------------ destino de toda la producción (11/12/2026)
import v13 as _V13
_ANT2 = jl('/home/claude/dest/proyecto_antes_destino.json')
_NOMP = dict(pollo='Pollo en canal', leche='Leche', legum='Legumbres secas', chp='Chorizo artesanal parrillero', chl='Longaniza manaba', mani='Maní procesado', manic='Maní en cáscara')
_DEST = dict(
    leche='Queso adicional en la planta láctea hasta 10 % sobre su volumen nominal del año. La leche de 2027 anterior a la planta y la que excede esa holgura queda para la cría de los terneros.',
    legum='Venta a comercios a USD 1,20 el kg, en local propio a USD 1,72 y a acopio a USD 1,02, con su merma por canal. Proyección condicionada a validar la demanda.',
    pollo='Venta por la red comercial: locales propios, comercios, instituciones y mayoristas, con precio neto por canal y localidad. Lo que la red todavía no coloca en los años de crecimiento va a mayoristas a USD 1,08 la libra. Proyección condicionada.',
    chp='La sala elabora solo el chorizo que tiene destino. La carne que no se transforma se vende como cerdo en canal.',
    chl='La sala elabora solo la longaniza que tiene destino. La carne que no se transforma se vende como cerdo en canal.',
    mani='La tostadora procesa solo el maní que tiene destino. El resto se vende en cáscara.',
    manic='Venta en cáscara a acopiadores de Manabí a USD 70 el quintal. Proyección condicionada.')
DEST_INC = []
for p_ in ('leche', 'legum', 'pollo', 'chp', 'chl', 'mani', 'manic'):
    filas = []
    for im in IMPL:
        i = im['id']; f = _ANT2['impl'][i]['flujos'].get(p_)
        if f is None and p_ in ('mani', 'manic'):
            w0 = jl(V132 + 'web_antes_destino/%s.json' % im['run_prev']); f = w0['flujos'].get(p_)
        if not f: continue
        dsp = [float(x) for x in f['desp'][:NH]]
        if max(dsp) > 0.5:
            yrs = [2027 + k for k, v in enumerate(dsp) if v > 0.5]
            filas.append(dict(impl=i, anios=len(yrs), desde=yrs[0], hasta=yrs[-1], maximo=round(max(dsp)), regimen=round(float(np.mean(f['desp'][15:25])) if len(f['desp']) >= 20 else 0.0), total=round(sum(dsp))))
    if filas: DEST_INC.append(dict(p=p_, n=_NOMP[p_], u=PRODUCTOS[p_]['u_txt'] if p_ in PRODUCTOS else 'lb', por_impl=filas, destino=_DEST[p_]))
COND = {}
for im in IMPL:
    i = im['id']; fl = D[i]['matriz']['fis']; pp = PRODUCTOS
    ca_ = COM['impl'][i]['serie']; wx_ = jl(V18B + 'web/%s.json' % im['run'])['comercial']['anios']
    sx_ = lambda pref, canal=None: [round(sum(v[1] for k, v in a['x'].items() if k.startswith(pref) and (canal is None or k.split('|')[1] == canal))) for a in wx_]
    c = dict(pollo_mayorista=sx_('pollo|', 'MAY'), legumbres=sx_('legum|'), mani_cascara=sx_('manic|'))
    COND[i] = dict(anual=c, reg={k: round(float(np.mean(v[15:25]))) for k, v in c.items()}, total={k: round(sum(v)) for k, v in c.items()})
for im in IMPL:
    i = im['id']; w1 = jl(V18B + 'web/%s.json' % im['run'])
    rg5 = lambda v: round(float(np.mean(np.array(v, float)[15:25])))
    D[i]['antes_destino'] = OLD['impl'][i]['antes_destino']           # cambio del destino de la producción (11/12/2026): valores publicados
    D[i]['resumen']['costos_reg'] = rg5(w1['R25']['costos']); D[i]['resumen']['jornales_reg'] = rg5(w1['R25']['jornales']); D[i]['resumen']['mo_reg'] = rg5(w1['R25']['mo_contratada'])
    D[i]['condicionado'] = COND[i]
DESTINOS = dict(
    fecha=FECHA, incons=DEST_INC,
    param=[
           dict(k='pollo_mayor_lb', n='Pollo faenado a mayoristas', v=1.08, u='USD por libra', clase='Precio publicado',
                f='Expreso, agosto de 2026: negocios por mayor de Guayaquil a USD 1,08 la libra; en mercados USD 1,40'),
           dict(k='mani_cascara_lb', n='Maní en cáscara a acopiadores', v=_V13.P14['mani_cascara_lb'], u='USD por libra', clase='Precio publicado',
                f='El Diario, 28/5/2025: el quintal en Manabí bajó de USD 120 a 70'),
           dict(k='legum_kg', n='Fréjol de palo seco al comercio', v=_V13.P14['legum_kg'], u='USD por kg', clase='Referencia comparable',
                f='Piso del fréjol panamito seco mayorista del Ministerio de Agricultura, USD 1,21 a 1,76 el kg (Expreso, 10/2/2026)'),
           dict(k='legum_q', n='Consumo de legumbres secas por persona para dimensionar el mercado', v=_V13.P14['legum_q'] / 1000.0, u='kg por persona y por año', clase='Hipótesis sin demanda validada', f='Supuesto del proyecto'),
           dict(k='merma', n='Merma comercial', v=None, u='de lo que sale a la venta', clase='Hipótesis con referencia',
                f='Hortalizas y fruta 10 %, plátano y yuca 5 %, legumbres secas 2 %. FAO estima 11,6 % de pérdida promedio de la poscosecha al comercio en América Latina'),
           dict(k='acond', n='Acondicionamiento para la venta', v=None, u='USD por kg enviado', clase='Estimación sin cotización',
                f='Hortalizas y fruta USD 0,03, plátano y yuca USD 0,02, legumbres USD 0,05: bolsa, lavado y clasificación')],
    reglas=['Ningún producto queda sin destino identificado. Mermas, usos internos y ventas condicionadas son destinos válidos cuando están justificados.',
            'La casa consume primero, según la población de cada año. El autoconsumo nunca supera la necesidad del seminario.',
            'Las plantas transforman solo lo que tiene destino: la materia prima que sobra vuelve a su producto y se vende como tal.',
            'El transporte, el personal de venta, los locales, los incobrables, la merma y el crédito a clientes tienen su costo en el sistema comercial, por canal y localidad.',
            'El acondicionamiento suma materiales por kilo de lo que sale a la venta.',
            'Las existencias no pasan de un año al otro: los perecederos se consumen o venden en el año y el grano se guarda dentro del año.',
            'Lo que no tiene canal de venta en un año se registra como sobrante sin valor económico: va a compost, al alimento de los animales, a donación o queda en la mata, en el caso de la caña.'],
    pendientes=['Mayoristas para el pollo que la red todavía no coloca en los años de crecimiento.', 'Compradores de legumbres secas en comercios y acopio.',
                'Acopiadores de maní en cáscara.', 'Comprador de caña curada con contrato de volumen, precio y calidad.'])

import agro16 as _AG0
AGUA = dict(param=dict(base['agua_param'], agua_mes=dict(HUE=[round(float(x), 4) for x in _AG0.huerta()['agua_mes']], FRU=[round(float(x), 4) for x in _AG0.frutales()['agua_mes']]), residentes=round(float(np.mean(DEMOG['central']['anual']['residentes'][15:25])), 4), mes_vacaciones=S6.DEMO_CENTRAL['mes_vacaciones']), por_impl={i: D[i]['agua'] for i in PUB}, estanque=dict(ha=2.0, prof=1.8, volumen=36000, cuenca_ha=6.3, escorrentia=0.25, infiltracion_mm=2.0, reposicion_m3_ha_mes=base['agua_param']['til_reposicion']),
            tabla_infiltracion=[[1, 1.2, 0], [2, 0.98, 100], [3, 0.54, 800], [4, None, 1700], [5, None, 2700]])

# ------------------------------------------------------------------ mercado
_LC = {l['id']: l for l in COM['localidades']}
MERC = dict(tabla=[[l['n'], '{:,}'.format(l['pob']).replace(',', '.'), '{:,}'.format(l['area']).replace(',', '.'), str(l['km']),
                    ', '.join(COM_CN[c] for c in l['impl'][REC]['canales']) or 'No se atiende', l['impl'][REC]['razon']] for l in COM['localidades']],
            cols=['Localidad', 'Población del censo de 2022', 'Área de compra', 'km por camino desde la finca', 'Canales en régimen (propuesta ' + REC + ')', 'Decisión'],
            lugares=[dict(n=l['n'], lat=l['lat'], lon=l['lon'], pob=l['pob'], cert=('relevado' if l['id'] == 'PPG' else 'referencia')) for l in COM['localidades']],
            consumidor_equivalente='El consumo por persona (28,21 kg de pollo por año según CONAVE 2025, por ejemplo) multiplicado por la población del área de compra da el mercado potencial de cada localidad. Es una herramienta estadística para dimensionar canales: no representa clientes, pedidos ni compradores identificados.')

# ------------------------------------------------------------------ fuentes, inventario, cambios e inconsistencias
FUENTES = [
    dict(id='F_MOD', t='Modelo de simulación del proyecto (Python): producción, trabajo, agua, comercialización y caja mensual de 2027 a 2051', tipo='modelo', archivo='Código del modelo, en la biblioteca', fecha=FECHA),
    dict(id='F_XLS', t='SSEE modelo financiero v13_2.xlsx', tipo='planilla', archivo='descargas/SSEE modelo financiero v13_2.xlsx', fecha=FECHA),
    dict(id='F_ROSS', t='Aviagen, Ross Broiler Management Handbook 2025', url='https://aviagen.com/assets/Tech_Center/Ross_Broiler/Aviagen-ROSS-Broiler-Handbook-EN.pdf', tipo='referencia técnica', fecha='2025'),
    dict(id='F_ROSS_PO', t='Aviagen, Ross 308 Broiler Performance Objectives 2022', url='https://aa-na.aviagen.com/assets/Tech_Center/Ross_Broiler/RossxRoss308-BroilerPerformanceObjectives2022-EN.pdf', tipo='referencia técnica', fecha='2022'),
    dict(id='F_0286', t='Agrocalidad, Resolución 0286: instructivo de registro y certificación zoosanitaria de predios avícolas', url='https://www.agrocalidad.gob.ec/wp-content/uploads/2025/04/Resolucion-0286-Instructivo-para-el-Registro-y-Certificacion-Zoosanitaria-de-Predios.pdf', tipo='fuente oficial', fecha='2024-11-12'),
    dict(id='F_0287', t='Agrocalidad, Resolución 0287: instructivo para granjas porcinas', url='https://www.agrocalidad.gob.ec/wp-content/uploads/2025/04/Resolucion-0287-Instructivo-para-el-Registro-Autorizacion-y-Emision-del-Certificado-Zoosanitario-de-Produccion-y-Movilidad-para-el-Funcionamiento-de-Granjas-Porcinas.pdf', tipo='fuente oficial', fecha='2024-11-13'),
    dict(id='F_ERA5', t='Open-Meteo, reanálisis ERA5, datos diarios 2021-2025 para la celda del predio', url='https://open-meteo.com/en/docs/historical-weather-api', tipo='referencia', fecha='2026-12-11'),
    dict(id='F_CEM', t='OneEstimate, lista de precios de materiales de construcción en Ecuador, agosto de 2026 (cemento)', url='https://oneestimate.ai/blog/lista-precios-materiales-construccion-ecuador-2026', tipo='precio publicado', fecha='2026-08-19'),
    dict(id='F_OSE', t='Planilla OSE Precios relevada por la Orden', tipo='relevado', fecha='2026-12-10'),
    dict(id='F_CENSO', t='INEC, Censo de Población y Vivienda 2022', url='https://www.censoecuador.gob.ec/', tipo='fuente oficial', fecha='2022'),
    dict(id='F_TOPO', t='Levantamiento topográfico del bloque norte (2025) y relieve del bloque sur leído en FinnApp Agro', tipo='medido y estimado', fecha='2025-2026'),
    dict(id='F_SAT', t='Sentinel-2 procesado en FinnApp Agro: color real, NDVI, NDMI y NDWI', tipo='medido', fecha='2024-2026'),
    dict(id='F_FOTOS', t='Fotos de campo de la Orden del 7 y del 9 de diciembre de 2026', tipo='relevado', fecha='2026-12-07')]
CERT = dict(medido='Medido en el predio o por sensores', relevado='Relevado por la Orden', cotizado='Cotizado por un proveedor', oficial='Fuente oficial', referencia='Referencia técnica publicada',
            proyectado='Resultado del modelo', hipotesis='Hipótesis o supuesto a validar', condicionado='Condicionado a un permiso o una prueba', pendiente='Pendiente de relevamiento')
IND = dict(
    ventas=dict(v=D[REC]['resumen']['ventas'], u='USD por año', cert='proyectado', src='F_MOD', det='Facturación promedio de 2042 a 2051, propuesta A', hoja='Propuestas'),
    caja=dict(v=D[REC]['resumen']['caja'], u='USD por año', cert='proyectado', src='F_MOD', det='Flujo monetario: ventas menos costos, mano de obra, estructura, inversión y reposición, promedio de 2042 a 2051', hoja='Propuestas'),
    evitado=dict(v=D[REC]['resumen']['evitado'], u='USD por año', cert='proyectado', src='F_MOD', det='Comida propia que la casa deja de comprar, valuada a precio de compra. No es dinero disponible', hoja='Propuestas'),
    aporte=dict(v=D[REC]['resumen']['aporte'], u='USD por año', cert='proyectado', src='F_MOD', det='Flujo monetario más ahorro alimentario', hoja='Propuestas'),
    ext=dict(v=D[REC]['resumen']['ext'], u='USD', cert='proyectado', src='F_MOD', det='Aportes de la Orden que cubren el déficit de la caja mensual acumulada, con capital de trabajo y un mes de reserva de egresos operativos', hoja='Mensual'),
    treg=dict(v=D[REC]['resumen']['treg'], u='USD por año', cert='proyectado', src='F_MOD', det='Transferencia anual al seminario en régimen, después de la reserva de un mes, el fondo de reposición y los déficits que todavía vengan', hoja='Transferencias'),
    evit=dict(v=D[REC]['resumen']['evit'], u='USD por año', cert='proyectado', src='F_MOD', det='Autoconsumo: comida propia que la casa deja de comprar, valuada a precio de compra. No es dinero disponible', hoja='Transferencias'),
    cob_inst=dict(v=D[REC]['resumen']['cobT'], u='fracción', cert='proyectado', src='F_MOD', det='Cobertura institucional: transferencia más autoconsumo dividido por el gasto de USD 376.200', hoja='Transferencias'),
    e20=dict(v=D[REC]['resumen']['e20'], u='USD', cert='proyectado', src='F_MOD', det='VAN económico a 10 % de 2027 a 2051: flujo monetario más autoconsumo, menos el trabajo de las siete personas de la Orden valuado a USD 20 por jornal', hoja='Transferencias'),
    emp=dict(v=D[REC]['resumen']['emp'], u='puestos', cert='proyectado', src='F_MOD', det='Jornales contratados del régimen divididos por 250 jornales por puesto, con el personal comercial', hoja='Trabajo'),
    gasto=dict(v=GASTO, u='USD por año', cert='relevado', src='F_OSE', det='Gasto de régimen: 76 residentes (72 seminaristas y 4 padres) a USD 450 por mes durante 11 meses', hoja='Demografía'))
INVENTARIO = [
    dict(arch='SSEE modelo financiero v30.xlsx', ver='30', fecha=FECHA, estado='vigente', vig='Todo', desact='', dep='proyecto.json'),
    dict(arch='SSEE plan maestro v30 consolidado (docx y md)', ver='30', fecha=FECHA, estado='vigente', vig='Todo', desact='', dep='proyecto.json'),
    dict(arch='SSEE modelo python v30.zip y modelo/laboratorio', ver='30', fecha=FECHA, estado='vigente', vig='Motor, medición, pruebas de regresión y archivo del laboratorio', desact='', dep=''),
    dict(arch='Planillas, documentos y código de las versiones anteriores', ver='18 y 19', fecha='2026-12-12', estado='historial', vig='Consulta de versiones anteriores', desact='Cifras de propuestas reemplazadas por el proyecto definitivo', dep=''),
    dict(arch='Planilla en línea «Inversión por etapas · Versión 7»', ver='7 a 13.2', fecha='2026-12-11', estado='vigente en la hoja Versión 13.2', vig='Hojas Versión 13.2 y Gantt avícola', desact='El título dice versión 7; las hojas de versiones anteriores son históricas', dep='Modelo'),
    dict(arch='Presentación «Plan Maestro Agroproductivo»', ver='30', fecha=FECHA, estado='vigente', vig='Láminas del proyecto definitivo', desact='Anexo de la primera versión', dep='proyecto.json'),
    dict(arch='Mapa de la finca (artefacto)', ver='anterior', fecha='2026-12-11', estado='vigente en geometría', vig='Capas de galpones, sitio y búsqueda', desact='Capa de uso v5.1 con textos de la versión 5.1', dep='capas.json'),
    dict(arch='Fotos de campo (Fotos2.zip, Fotos3.zip e imágenes del 7/12)', ver='', fecha='2026-12-07 a 09', estado='vigente', vig='Evidencia del bajo, Lepanto y el núcleo', desact='', dep=''),
    dict(arch='relevamiento_gps_2026-12-07.csv', ver='', fecha='2026-12-07', estado='vigente', vig='Puntos P1 a P9 del bajo', desact='', dep=''),
    dict(arch='TOPOGRAFIA_GREGORIO.dwg, TOPOGRAFIA_XAVERIANUM.dwg, curvas.dwg, imagen.dwg', ver='2025', fecha='2026-12-06', estado='vigente', vig='Lindero y curvas del bloque norte', desact='', dep=''),
    dict(arch='SSEE.kml', ver='', fecha='2026-12-06', estado='vigente', vig='Lindero', desact='', dep=''),
    dict(arch='Planilla OSE Precios', ver='', fecha='2026-12-10', estado='vigente', vig='Precios locales relevados', desact='', dep=''),
    dict(arch='Hoja topográfica del IGM (imagen)', ver='', fecha='', estado='no se publica', vig='Contexto', desact='Material de terceros sin derechos de publicación', dep='')]
# ------------------------------------------------------------------ huerta, frutales y suero (11/12/2026)
import agro16 as _AG, suero16 as _SU
_ANT3 = jl('/home/claude/dest/proyecto_antes_agro.json')
_h = _AG.huerta(); _fr = _AG.frutales()
_cal = {}
for s_ in _AG.SECT:
    for c_ in s_['ciclos']:
        if c_['e'] == 'caupi': continue
        _cal.setdefault(c_['e'], []).append(dict(sector=s_['id'], m2=s_['m2'], campo=c_['campo'], cosecha=sorted(int(k) for k in c_['cos']), siembra=c_.get('siembra'), trasplante=c_.get('trasplante'),
                                                 kg=round(c_['rend'] * s_['m2']), riego=c_.get('riego', True), tareas=_AG.tareas(c_), marco=_AG.DENS[c_['e']][0], dens=_AG.DENS[c_['e']][1]))
AGRO = dict(
    fecha=FECHA,
    huerta=dict(m2=_h['m2'], sembrada_m2=_h['sembrada_m2'], kg=round(sum(_h['kg'].values())), jornales=round(_h['jornales']), insumos=round(_h['insumos']), agua_mes=[round(float(x)) for x in _h['agua_m3']],
                jor_ha=round(_h['jor'], 4), costo_ha=round(_h['cost'], 4), kg_ha=round(sum(_h['out'].values()), 2), agua_ha=round(_h['agua'], 2),
                jor_mes=[round(float(x), 1) for x in _h['mes'] * _h['jornales']],
                sectores=[dict(id=s['id'], n=s['n'], m2=s['m2'], ciclos=[dict(e=c['e'], n=('Caupí como abono verde' if c['e'] == 'caupi' else _AG.ESP[c['e']]['n']), campo=c['campo'], cosecha=sorted(int(k) for k in c['cos']),
                                                                         rend=c['rend'], kg=round(c['rend'] * s['m2']), riego=c.get('riego', True), siembra=c.get('siembra'), trasplante=c.get('trasplante'),
                                                                         tareas=_AG.tareas(c), marco=_AG.DENS[c['e']][0], dens=_AG.DENS[c['e']][1]) for c in s['ciclos']],
                               fijo=s.get('jor_fijo')) for s in _AG.SECT],
                no_elegidas=[dict(n=n, por=w) for n, w in _AG.NO_ELEGIDAS]),
    frutales=dict(especies=[dict(e=f['especie'], n=_AG.ESP[f['especie']]['n'], share=f['share'], marco=f['marco'], dens=f['dens'], plantas_ha=round(f['plantas_ha'], 1), kg_ha=round(f['kg_ha']), kg_ha_mezcla=round(f['kg_ha_mezcla']),
                                  curva=[round(x, 3) for x in f['curva']], costo=f['costo'], jor=f['jor'], agua=f['agua'], edad_prod=f['edad_prod'], vida=f['vida'], kg_arbol=f['kg_arbol'], pico=f['pico'], sub=f['sub'],
                                  planta=_AG.FRU[f['especie']]['planta'], cosecha=sorted(int(k) for k in _AG.FRU[f['especie']]['cos']), tareas=_AG.tareas_fru(f['especie'])) for f in _fr['filas']],
                  inv_ha=round(_fr['inv']), invj_ha=round(_fr['invj'], 1), costo_ha=round(_fr['cost']), jor_ha=round(_fr['jor'], 1), agua_ha=round(_fr['agua']), kg_ha=round(sum(_fr['out'].values())),
                  no_elegidas=[dict(n=n, por=w) for n, w in _AG.NO_ELEGIDAS_F],
                  inventario=dict(especies=_AG.INVENTARIO, nota='Los archivos del proyecto no registran conteo ni ubicación de aguacates, naranjos ni limoneros existentes. El único registro es el punto P13 de la recorrida del 7/12/2026: plantones perennes de especie sin identificar dentro del bajo H1b. El plan compra todas las plantas; cada árbol que se confirme reemplaza una planta nueva de la misma especie y adelanta su cosecha.')),
    especies={e: dict(n=v['n'], g=v['g'], dem=v['dem'], pa=v['pa'], pv=v['pv'], pprod=v['pprod'], merma=v['merma'], acond=v['acond'], q=v['q'], alm=v['alm'], f=v['f'], clase=v['clase'], estac=v['estac'],
                      kg_diseno=round(_h['kg'][e]) if e in _h['kg'] else None, cosecha_mes=[round(float(x), 4) for x in (_h['cosecha'][e] if v['g'] == 'huerta' else _fr['cosecha'][e])],
                      ciclos=_cal.get(e, [])) for e, v in _AG.ESP.items()},
    antes=dict(hort=dict(kg_ha=30000, precio=0.60, pa=0.90, dem=70, jor_ha=1000, costo_ha=4000, agua=1000), fruta=dict(kg_ha=8000, precio=0.50, pa=0.80, dem=70, jor_ha=30, costo_ha=250, agua=100, inv_ha=1400, ramp=[0, .15, .4, .7, 1])))
for im in IMPL:
    i = im['id']; w = jl(V18B + 'web/%s.json' % im['run']); fl = D[i]['matriz']['fis']; ec = D[i]['matriz']['eco']
    rg = lambda v: round(float(np.mean(np.array(v, float)[15:25])), 1)
    esp = {}
    for e in _AG.ESP:
        if e not in fl: continue
        esp[e] = dict(prod=rg(fl[e]['produccion']), casa=rg(fl[e]['autoconsumo']), venta=rg(fl[e]['venta']), merma=rg(fl[e]['merma']), fact=rg(ec[e]['facturacion']), ahorro=rg(ec[e]['ahorro']),
                      costos=rg(ec[e]['costos']), margen=rg(ec[e]['margen']), aporte=rg(ec[e]['aporte']), **w['agro16']['especies'].get(e, {}))
    D[i]['agro'] = dict(especies=esp, fru_ha=w['agro16']['fru_ha'], fru_nuevas=w['agro16']['fru_nuevas'], hue_ha=w['agro16']['hue_ha'], antes=OLD['impl'][i]['agro']['antes'])
    D[i]['antes_agro'] = OLD['impl'][i]['antes_agro']                 # cierre de la parametrización agrícola (11/12/2026): valores publicados
    D[i]['suero'] = w['suero16']
SUERO = dict(fecha=FECHA, comp=[dict(n=a, v=b, f=c) for a, b, c in _SU.COMP_FUENTE], comp_valores=_SU.COMP,
             cat=[dict(k=k, n=c['n'], apto=c['apto'], motivo=c['motivo'], lmax=c['lmax'], smax=c['smax'], dias=round(c['dias'], 4), dia=round(c['dia'], 4), kg=round(c['kg'], 1),
                       req=(dict(zip(('em', 'pb', 'lys', 'ca'), [round(x * c['dia'], 4) for x in _V13.v12.REQ[c['dieta']][1:5]])) if c['dieta'] else None)) for k, c in _SU.CAT.items()],
             log=dict(_SU.LOG, inv_total=sum(_SU.LOG['inv'].values())), leche_mes=[float(x) for x in _SU.LECHE_MES], dm_ing=_SU.DM_ING,
             fuentes=[dict(n='Iowa State University, Pork Information Gateway PIG 07-06-01: By-product Feed Ingredients for Use in Swine Diets', u='https://www.porkgateway.iastate.edu/resource/product-feed-ingredients-use-swine-diets'),
                      dict(n='Feedipedia (INRAE, CIRAD, AFZ y FAO): Whey', u='https://feedipedia.review.fao.org/node/730'),
                      dict(n='Bauza y otros (2011): Aporte nutritivo del suero de queso en la alimentación de cerdos en engorde. Revista Computadorizada de Producción Porcina 18(4)', u='https://agris.fao.org/search/es/records/6473693e08fd68d54606208a'),
                      dict(n='Agrocalidad, Acuerdo 0033 de 2019: regulación de la movilización del suero de leche líquido', u='https://faolex.fao.org/docs/pdf/ecu196145.pdf')],
             manejo=['El suero sale de la quesería del núcleo y se lleva en el día al sitio de granjas en tanques plásticos de grado alimentario con tapa.',
                     'Se da dentro de las 24 horas. Lo que sobra al final del día va a la compostera del sitio de granjas y no se guarda.',
                     'Tanques, mangueras y canoas se lavan todos los días. El suero ácido corroe el hormigón: canoas plásticas sobre piso con pendiente al drenaje.',
                     'El suero se tiñe con colorante de identificación, como pide el Acuerdo 0033 de Agrocalidad para el suero líquido destinado a animales.',
                     'Adaptación de dos semanas: el suero entra de a poco hasta la cantidad de la ración.',
                     'Más líquido en la dieta sube el volumen de purines: va al sistema de efluentes previsto en el sitio de granjas. El agua de bebida baja en la misma medida.',
                     'Sin sal en la tina: la sal se agrega a la cuajada después de desuerar. Si la quesería sala en la tina, el sodio limita el suero y hay que volver a formular.'],
             no_aptas='Cerdas lactantes, lechones destetados y recría por debajo de unos 23 kg no reciben suero líquido.')
DEF_INCONS = [
    dict(n='Agua tratada como pendiente de verificación', donde='Validación del caudal de los pozos, protocolos de prueba de bombeo y aforo del arroyo, decisiones condicionadas, plan de 2027 y láminas',
         corr='La Orden tiene el agua comprobada: la bomba de 2 HP llena 10.000 litros en unas 3 horas, un arroyo casi permanente cruza el predio y se pueden hacer más perforaciones. Se retiraron la prueba de bombeo y el aforo del arroyo. Los pozos nuevos dependen solo de la licencia de agua. El balance conserva como margen el 70 % del caudal en la seca y el arroyo en cero. Las cifras de las propuestas no cambian', estado='corregida'),
    dict(n='Escenario de pozos al 80 % contado como resistido', donde='Informe de la iteración 30 del laboratorio: B30 cobertura, cobertura máxima y B29 cobertura alta', corr='Con pozos al 80 % el plan fijo tiene déficit de agua en la seca de 2038. Ya no se cuenta como resistido: B resiste 2 de 11 escenarios simples, C 2 y B29 cobertura alta 3. A y las alternativas C29 no cambian', estado='corregida'),
    dict(n='Exportación mensual sin calendario constructivo ni disponibilidad de la Orden', donde='exporta_impl.py: repartía la inversión de cada año de enero a marzo y valuaba los jornales con la disponibilidad nominal de la Orden', corr='exporta30.py reparte la inversión con el calendario constructivo del modelo y descuenta los siete trabajadores de la Orden y la transformación contratada; la caja mensual reproduce la del modelo con menos de USD 1 por mes', estado='corregida'),
    dict(n='Horizonte de decisión de 14 años en los módulos derivados', donde='Módulos de flujos físicos y de fichas por actividad con planes de 19 años de decisión', corr='Los módulos derivados usan los 19 años de decisión de los planes y recortan los niveles al horizonte de evaluación de 25 años', estado='corregida'),
    dict(n='Sobrantes sin canal de venta', donde='Planes definitivos: plátano, legumbres y la primera tilapia antes de la red comercial de 2037; caña que excede los miles enteros de la planta de preservado; unos 48 kg de chorizo por año en A', corr='Se publican como sobrante con destino explícito (compost, alimento de los animales, donación o caña que queda en la mata) y sin valor económico. Las configuraciones aprobadas no cambian y el resultado no los cuenta como ingreso', estado='documentada'),
    dict(n='Cascada del régimen sin el crédito a clientes', donde='Cascada de la facturación al aporte de las versiones anteriores', corr='Con la red comercial desde 2037 el crédito a clientes crece en 2042. La cascada lo descuenta y coincide con el flujo de caja del modelo', estado='corregida'),
    dict(n='Fuentes y usos sin la reserva operativa', donde='Fuentes y usos de las versiones anteriores: aportes justo a tiempo para que la caja no sea negativa', corr='Los aportes mantienen un mes de egresos operativos como reserva y las transferencias salen cada diciembre según la política aprobada. La suma de aportes es el efectivo externo', estado='corregida'),
    dict(n='Desembolsos de 2027 por partida y no por caja', donde='Plan de ejecución 2027 de las versiones anteriores', corr='Los desembolsos por trimestre salen de la caja mensual con el calendario constructivo. Incluyen el pago en la seca de 2027 de la albarrada de 2028', estado='corregida'),
    dict(n='Descuento de la guadua en otro trimestre que la obra', donde='Caja mensual del modelo con el calendario constructivo', corr='Cada sección del galpón se paga a costo convencional en la seca anterior y el descuento de la guadua entra en el primer trimestre de su año. En 2039 la inversión por caja queda negativa en algunos meses. El efecto adelanta pagos y sube el efectivo externo: es prudente. El total de los 20 años coincide con el plan', estado='documentada'),
    dict(n='Efectivo externo sin reserva operativa', donde='Versiones anteriores a la 30: máximo déficit de la caja mensual acumulada', corr='Desde la versión 30 el efectivo externo incluye un mes de reserva de egresos operativos y sigue la política de transferencias aprobada. La diferencia con el déficit simple se informa en cada propuesta', estado='cambio de método documentado')]
INCONS = [
    dict(n='Huerta y frutales con un rinde y un precio promedio', donde='Modelo v13.2: «hortalizas» a 30 t/ha y USD 0,60 y «fruta» a 8 t/ha y USD 0,50 sin composición', corr='Once hortalizas en sectores rotados dentro de las 0,23 ha y siete frutales con marco, curva y cosecha por especie, cada una con precio, merma y destino propios', estado='corregida con hipótesis'),
    dict(n='Consumo de la casa sin estacionalidad', donde='Modelo v13.2: la casa consumía en el año lo que se cosechaba en cualquier mes', corr='Consumo mes a mes con la casa vacía en diciembre y conservación limitada por especie; lo que no se consume en el mes se vende', estado='corregida'),
    dict(n='Suero de la quesería sin efecto en la dieta porcina', donde='Modelo v13.2: el suero iba a los cerdos y la dieta no lo descontaba', corr='Ración de mínimo costo con suero en las categorías aptas, asignación mensual limitada por el suero producido y costos de manejo', estado='corregida con hipótesis'),
    dict(n='Inventario de frutales existentes', donde='Pedido de la Orden: aguacates, naranjos y limoneros identificados', corr='No hay conteo ni ubicación en los archivos del proyecto; el plan los toma como plantas nuevas hasta el inventario de la validación V11', estado='pendiente de la Orden'),
    dict(n='Producción sin destino', donde='Modelo v13.2: leche, legumbres, pollo, chacinados y maní quedaban como sobrante sin valor en algunos años de las cuatro implementaciones', corr='Cada producto tiene destino: queso adicional, cría de terneros, venta por pedidos, venta mayorista condicionada o transformación ajustada al destino', estado='corregida'),
    dict(n='Legumbres y maní en cáscara sin parámetros comerciales', donde='Modelo v13.2: sin precio ni capacidad de venta', corr='Precio de referencia publicado o comparable y venta condicionada; desde el 11/12/2026 la capacidad sale de la red comercial por canal y localidad', estado='corregida con hipótesis'),
    dict(n='Hortalizas, fruta y plátano sin merma ni acondicionamiento', donde='Modelo v13.2: toda la producción vendida llegaba al cliente sin costo de preparación', corr='Merma comercial y costo de acondicionamiento por kilo', estado='corregida con hipótesis'),
    dict(n='Ahorro de la guadua cargado como confirmado', donde='Presentación, planilla en línea, documento y Excel de la versión 13.1', corr='Las cuatro implementaciones usan el presupuesto de referencia y la guadua queda como implementación B condicionada', estado='corregida'),
    dict(n='Agua avícola sin la faena', donde='Modelo v13: 0,10 m³ por lote y mes', corr='0,185 m³ por lote y mes con bebida, lavado, faena y personal', estado='corregida'),
    dict(n='Techo avícola de 3.710 m² tomado como necesidad', donde='Documento v13, mapa y modelo', corr='3.240 m² dimensionados por densidad, ciclo y mortalidad; los 3.710 m² quedan como capacidad del sitio', estado='corregida'),
    dict(n='Topes nominales presentados como efectivo usado', donde='Presentación v13: «tope de USD 100.000» con USD 134.781 medidos', corr='Las implementaciones se nombran por su efectivo externo medido', estado='corregida'),
    dict(n='Dos puntos distintos para Lepanto', donde='Distancia por olor (550225 E, 9817210 N) y punto «Lepanto» del levantamiento (550169 E, 9817403 N)', corr='Se informan las dos distancias: 723 m y 902 m', estado='sin resolver: confirmar con la Orden qué punto es Lepanto'),
    dict(n='Sitio avícola dentro del bosque', donde='Principio de preservar el bosque (v5.1) y sitio sur-sudeste (v8 en adelante)', corr='Se muestra como condición: autorización del desmonte de unas 0,7 ha y del camino', estado='condicionada'),
    dict(n='Textos de uso de la capa v5.1', donde='Mapa: el bajo figura «sin intervención» y la versión 13 pone estanques de tilapia', corr='La plataforma muestra el uso de la versión 13.2 por clase de tierra sobre los mismos polígonos', estado='corregida en la plataforma'),
    dict(n='Título de la planilla en línea', donde='«Inversión por etapas · Versión 7» contiene hojas de las versiones 12, 13 y 13.2', corr='Se documenta; el título no se cambió para no romper enlaces', estado='documentada'),
    dict(n='Caña propia contada como material de obra y como venta', donde='Corridas con galpones de guadua (implementación B y variantes) de la versión 13.2 inicial', corr='Desde 2031 la caña de cada sección nueva y de cada reposición sale de la cosecha propia y se descuenta de la venta, primero la rolliza y después la preservada; el faltante se compra a USD 3,50. Se volvieron a correr las 16 corridas con guadua', estado='corregida'),
    dict(n='Inversión de cada año cargada en el primer trimestre', donde='Caja mensual del modelo', corr='Se informa en la plataforma; el efectivo externo real puede ser algo menor si la obra se escalona dentro del año', estado='documentada'),
    next(x for x in OLD['inconsistencias'] if x['n'] == 'Implementación mínima por encima de su tope'),
    dict(n='Clientes abandonados al abrir un local', donde='Reoptimización del 12/12/2026, primeras corridas: la simulación dejaba de vender a comercios e instituciones de Jipijapa el año en que abría el local', corr='La venta anualizada a comercios e instituciones de cada localidad no baja de un año al siguiente, en el optimizador y en la simulación', estado='corregida'),
    dict(n='Optimizador más optimista que la caja mensual', donde='Reoptimización del 12/12/2026: la capacidad de comercios e instituciones y la huerta contaban la rampa de clientes desde 2027 y no desde la entrada a cada localidad', corr='La rampa se cuenta desde el año de entrada a cada localidad. La diferencia que queda se cubre con la iteración del tope interno y con la búsqueda local sobre la caja mensual', estado='corregida'),
]
_RF = [dict(x) for x in REFIN['inconsistencias_publicar']]
for _x in _RF:   # la Orden fijó el jornal contratado en USD 20 en la versión 30
    if _x['n'] == 'Jornal contratado por debajo del costo formal':
        _x['donde'] = 'Modelo de la versión 19: jornal pagado de USD 25'
        _x['corr'] = 'La Orden fijó el jornal contratado en USD 20 por día. Desde la versión 30 el modelo paga USD 20 y valúa el trabajo de la Orden al mismo valor. El costo formal de USD 27 a 33 se publica como sensibilidad'
        _x['estado'] = 'resuelta en la versión 30'
HALL30 = [dict(x) for x in HALL.H]
for _h in HALL30:   # hallazgo del jornal resuelto por la Orden en la versión 30
    if _h['id'] == 'H21':
        _h['corr'] = 'La Orden fijó el jornal contratado en USD 20. Desde la versión 30 el modelo paga USD 20.'
        _h['estado'] = 'Resuelto en la versión 30'
INCONS = INCONS + _RF + DEF_INCONS   # versión 19: auditoría heredada; versión 30: hallazgos de la consolidación
CAMBIOS = [
    dict(v='30', fecha='2026-12-14', t='Proyecto definitivo', d='Cierre del laboratorio. Tres propuestas definitivas con siete trabajadores de la Orden, transformación contratada, jornal de USD 20 y un mes de reserva: A30 con USD 100.000, B30 cobertura con USD 200.000 y cobertura máxima con USD 300.000. La cobertura institucional suma transferencias y autoconsumo. Se reconstruyeron la plataforma, el modelo, las planillas, el documento, la presentación y el cronograma.'),
    REFIN['cambio'],
    dict(v='18', fecha=FECHA, t='Reoptimización con topes de efectivo externo', d='Producción, infraestructura, transformación, mercado y financiamiento se optimizan juntos. Tres propuestas con un tope estricto de efectivo externo de USD 200.000, USD 300.000 y USD 400.000 medido sobre la caja mensual. La red comercial entra en cada localidad el año en que su venta paga el flete, el personal y la rampa de clientes. Las versiones anteriores quedan como historial.'),
    dict(v='13.3', fecha='2026-12-11', t='Sistema comercial profesional', d='Sale la venta por pedidos individuales y el punto de venta dimensionado por consumidores equivalentes. La producción propia se vende a comercios minoristas independientes, instituciones y gastronomía, mayoristas, locales propios y compradores que retiran en la finca, con precio neto por canal y localidad, camión refrigerado, personal comercial, locales con costo completo, crédito a clientes, incobrables y merma. Las escalas productivas no cambian. ' + f"La facturación de régimen de C pasa de USD {_mil(_ad['Facturación anual de régimen']['antes'])} a {_mil(_ad['Facturación anual de régimen']['despues'])}, su aporte de USD {_mil(_ad['Aporte anual al seminario']['antes'])} a {_mil(_ad['Aporte anual al seminario']['despues'])} por año y el efectivo externo de USD {_mil(_ad['Efectivo externo máximo']['antes'])} a {_mil(_ad['Efectivo externo máximo']['despues'])}. " + 'La implementación A conserva su nombre aprobado, que describe el criterio con que se diseñó su plan productivo; con este sistema comercial es la que más efectivo externo pide.'),
    dict(v='13.2', fecha='2026-12-11', t='Huerta, frutales y suero', d='La huerta de 0,23 ha pasa a once especies en sectores rotados con siembras escalonadas y los frutales a siete especies con marco, curva de producción y cosecha propias. Cada especie tiene precio, merma, acondicionamiento y consumo de la casa mes a mes. El suero de la quesería entra en la ración de los cerdos de 25 a 60 kg por formulación de mínimo costo, limitado por el suero de cada mes. Las superficies, escalas, obras y calendarios no cambian.'),
    dict(v='13.2', fecha='2026-12-11', t='Destino de toda la producción', d='Ningún producto queda sin destino. La leche que sobra va a queso adicional en la planta láctea o a la cría de los terneros; las legumbres se venden por pedidos; el pollo que excede los pedidos en los años de crecimiento va a tiendas y mayoristas; chacinados y maní se elaboran según su destino; hortalizas, fruta y plátano llevan merma y acondicionamiento. Matriz física y económica por producto, año e implementación. Las escalas, superficies, obras y calendarios no cambian.'),
    dict(v='13.2', fecha='2026-12-11', t='Corrección demográfica del seminario', d='El gasto deja de ser un valor fijo de USD 495.000. La población crece desde 20 personas con 8 ingresos por año y 9 años de formación hasta 76 residentes en 2034, con un gasto de USD 376.200 por año. La cobertura y el año del 60 % usan el gasto de cada año. Cambian el consumo de la casa, los excedentes vendidos y el agua doméstica. Las decisiones productivas de las cuatro implementaciones no cambian.'),
    dict(v='13.2', fecha='2026-12-11', t='Auditoría de cierre', d='Cerdos en ciclo completo sin lechones comprados; rezago biológico de cerdos y tilapia; caja de 2027 por trimestre; galpón pagado por secciones enteras; redondeo acotado al diseño; queso de medio año en 2027; fuentes y usos del dinero; economía por actividad conciliada; flujos físicos por producto; actividades vigentes separadas de alternativas y descartadas; textos calculados con los datos. Las cuatro implementaciones se volvieron a optimizar y valuar.'),
    dict(v='13.2', fecha='2026-12-11', t='Corrección de la caña de obra', d='La caña propia que va a la obra de los galpones de guadua deja de contarse como venta. Cambian la implementación B, sus variantes y el aislamiento del efecto de la guadua; A, C y D no cambian.'),
    dict(v='13.2', fecha='2026-12-11', t='Consolidación', d='Unidad avícola de 3.240 m² con presupuesto convencional de referencia; guadua como implementación B condicionada; corridas de las cuatro implementaciones, variantes, estrés y análisis causal; base única de datos y plataforma web.'),
    dict(v='13.1', fecha='2026-12-11', t='Unidad avícola optimizada', d='Tres galpones de 12 × 90 m en nueve secciones, densidad por mes, presupuesto desagregado, servicios, encaje en el sitio y consulta a Agrocalidad.'),
    dict(v='13', fecha='2026-12-11', t='Proyecto de cierre', d='Producción 100 % propia, recuperación de la tilapia, los cerdos y el mercado regional; cuatro implementaciones y estrés.'),
    dict(v='12', fecha='2026-12-11', t='Dietas, agua mensual y mercado', d='Dietas que cumplen requerimientos, balance hídrico mensual y venta por pedidos.'),
    dict(v='11', fecha='2026-12-10', t='Bloque de granjas en módulos', d='Capital de trabajo dentro de la inversión y frontera de efectivo externo.'),
    dict(v='10', fecha='2026-12-10', t='Auditoría y doble contabilidad', d='Caja monetaria y económica separadas; trabajo humano como objetivo.'),
    dict(v='9', fecha='2026-12-10', t='Reevaluación del sistema', d='Base de parámetros con clases de certidumbre.'),
    dict(v='8', fecha='2026-12-10', t='Sitio sur-sudeste', d='Precios relevados, sitio de granjas lejos de Lepanto y del seminario y crecimiento con material propio.'),
    dict(v='7', fecha='2026-12-09', t='Máxima explotación de las 107 ha', d='Lechería, guadua, tilapia y nuevas clases de tierra.'),
    dict(v='6', fecha='2026-12-09', t='Agroindustria y venta directa', d='Módulos comerciales de cerdos, pollos y chacinados.'),
    dict(v='5.1', fecha='2026-12-09', t='Definiciones de la Orden', d='Personal, crecimiento de la comunidad y gasto por persona.'),
    dict(v='1 a 5', fecha='2026-12-06 a 08', t='Primeras versiones', d='Zonificación, relevamiento y modelo inicial.')]

for im in IMPL:
    D[im['id']]['antes_comercial'] = COM['impl'][im['id']]['antes']
    _wx0 = jl(V18B + 'web/%s.json' % im['run'])['comercial']['anios']
    # corrección comercial del 11/12/2026: las series de pedidos retirados quedan con los valores publicados; el crédito a clientes es el de la propuesta
    D[im['id']]['ajuste_comercial'] = dict(OLD['impl'][im['id']]['ajuste_comercial'], ctc=[a_['ctc'] for a_ in _wx0],
                                           inv_comercial=[round(sum(p['v'][y] for p in D[im['id']]['partidas'] if p['k'] in ('COMV', 'COML', 'COMN')), 2) for y in range(NH)],
                                           jor_comercial=[round(COM['impl'][im['id']]['serie'][y]['fte'] * 250.0 * (5.0 / 12.0 if y == 0 else 1.0), 2) for y in range(NH)])
    D[im['id']]['hist'] = dict(nombre=OLD['impl'][im['id']]['nombre'], corto=OLD['impl'][im['id']]['corto'], run=im['run_prev'], resumen=OLD['impl'][im['id']]['resumen'], agro_especies=OLD['impl'][im['id']]['agro']['especies'])
    _wx = jl(V18B + 'web/%s.json' % im['run'])['comercial']['anios']; _pc = {}
    for _y, _a in enumerate(_wx):
        for _k, _v in _a['x'].items():
            _p, _c, _l = _k.split('|'); _pc.setdefault(_p, {}).setdefault(_c, [0.0] * len(_wx))[_y] += _v[1]
    COM['impl'][im['id']]['prod_canal_anual'] = {p: {c: [round(x) for x in a] for c, a in v.items()} for p, v in _pc.items()}
# ------------------------------------------------------------------ flujos del sistema (régimen, implementación recomendada)
fC = {f['a']: f for f in D[REC]['fichas']}; prodC = D[REC]['prod']
SIS = dict(maiz=dict(propio=float(np.mean(D[REC]['anual']['maiz_prod'][15:25])), comprado=float(np.mean(D[REC]['anual']['maiz_comp'][15:25])), vendido=float(np.mean(D[REC]['anual']['maiz_vend'][15:25])),
                     uso={a: f['maiz_kg'] for a, f in fC.items() if f['maiz_kg'] > 1}),
           productos={p: {k: v.get(k, 0.0) for k in ('n', 'u', 'producido', 'proceso', 'uso_interno', 'merma', 'sin_destino', 'auto', 'venta1', 'venta2', 'fact', 'ahorro', 'precio1', 'precio_auto')} for p, v in prodC.items() if v['producido'] > 0.5},
           procesos=[dict(de='cerdo', a='chacinados', act=['CHP', 'CHL', 'CHC']), dict(de='leche', a='queso', act=['QUE']), dict(de='cana', a='canap', act=['PRE']), dict(de='manic', a='mani', act=['MAN'])],
           no_modelado=['Gallinaza y cama de los galpones a compost (previsto en el diseño avícola, sin valor en el modelo)', 'Efluentes de faena a biodigestor y humedal (previsto, sin valor en el modelo)'],
           subproductos={k: dict(n=v['n'], u=v['u'], reg=round(float(np.mean(v['cantidad'][15:25]))), destino=v['destino'], nota=v['nota']) for k, v in D[REC]['matriz']['sub'].items()})

REOPT = jl('/home/claude/v19b/web/reopt_datos.json')         # propuestas de la versión 19 (historial)
# ---------------------------------------------------------------- diccionario de indicadores (definición única de cada concepto)
for _i in PUB:
    _r = D[_i]['resumen']; _c = D[_i]['cascada']; _m = DEF['props'][_i]['m']
    _r['excedente'] = float(_c['ventas'] - _c['costos'] - _c['mano_obra'] - _c['estructura'])
    _r['beneficio'] = float(_m['vaT'] + _m['vaev'] - _m['vainj'])
    _r['ext_sin_reserva'] = float(_m['ext_sin_reserva'])
_RG = 'Promedio anual 2042-2051'
DICC = [
    dict(k='ventas', n='Facturación', d='Ingresos por ventas de la producción propia y de sus transformados.', f='Suma de cantidades vendidas por su precio neto en cada canal', u='USD por año', per=_RG, campo='impl.resumen.ventas', uso='Tamaño comercial de la explotación. No es dinero disponible.'),
    dict(k='margen', n='Margen directo', d='Facturación de una actividad menos sus costos directos: insumos, alimento, imprevistos y maíz comprado asignado por uso.', f='Facturación − costos directos de la actividad', u='USD por año', per=_RG, campo='impl.econ_act.<actividad>', uso='Comparar actividades entre sí.'),
    dict(k='excedente', n='Excedente operativo', d='Resultado monetario después de los costos directos, la mano de obra contratada y los costos de estructura y coordinación.', f='Facturación − costos − mano de obra contratada − estructura', u='USD por año', per=_RG, campo='impl.resumen.excedente', uso='Capacidad de la explotación de pagar sus inversiones y reposiciones.'),
    dict(k='caja', n='Flujo monetario de explotación', d='Excedente operativo después de inversiones, reposiciones y crédito a clientes de cada año.', f='Excedente operativo − inversión − reposición − crédito a clientes', u='USD por año', per=_RG, campo='impl.resumen.caja', uso='Dinero que genera la explotación. Parte queda como reserva y fondo de reposición.'),
    dict(k='treg', n='Transferencia efectiva', d='Dinero que recibe el seminario según la política de transferencias: cada diciembre se transfiere lo que excede la reserva de un mes, el fondo de reposición y los déficits que vienen.', f='Caja de diciembre − reserva − fondo de reposición − déficits futuros, si es positiva', u='USD por año', per=_RG, campo='definitivo.props.<propuesta>.m.treg', uso='Dinero disponible para el gasto del seminario.'),
    dict(k='evit', n='Autoconsumo', d='Gasto que la casa evita con alimentos propios consumidos, valuados a precio de compra.', f='Cantidad consumida por la casa × precio de compra', u='USD por año', per=_RG, campo='definitivo.props.<propuesta>.m.evit', uso='Ahorro alimentario. No es dinero disponible.'),
    dict(k='apT', n='Contribución institucional', d='Transferencias efectivas más autoconsumo.', f='Transferencia efectiva + autoconsumo', u='USD por año', per=_RG, campo='definitivo.props.<propuesta>.m.apT', uso='Lo que la explotación aporta al seminario.'),
    dict(k='cobM', n='Cobertura monetaria', d='Transferencias divididas por el gasto del seminario.', f='Transferencia efectiva ÷ gasto anual', u='%', per=_RG, campo='definitivo.props.<propuesta>.m.cobM', uso='Parte del gasto que se paga con dinero de la explotación.'),
    dict(k='cobT', n='Cobertura institucional', d='Transferencias más autoconsumo divididas por el gasto del seminario.', f='(Transferencia efectiva + autoconsumo) ÷ gasto anual', u='%', per=_RG, campo='definitivo.props.<propuesta>.m.cobT', uso='Indicador principal de cobertura. El piso de referencia es 60 %.'),
    dict(k='vancj', n='VAN monetario', d='Valor actual neto del flujo monetario de explotación, inversiones incluidas.', f='Σ flujo monetario del año ÷ 1,10^(año − 2026)', u='USD', per='2027-2051, tasa 10 %', campo='definitivo.props.<propuesta>.m.vancj', uso='Rentabilidad en dinero. No descuenta el trabajo de la Orden.'),
    dict(k='e20', n='VAN económico', d='Valor actual neto del flujo monetario más el autoconsumo, menos el trabajo de las siete personas de la Orden valuado a USD 20 por jornal.', f='Σ (flujo monetario + autoconsumo − jornales de la Orden × USD 20) ÷ 1,10^(año − 2026)', u='USD', per='2027-2051, tasa 10 %', campo='definitivo.props.<propuesta>.m.e20', uso='Rentabilidad con todo el trabajo valuado. Criterio de eficiencia económica.'),
    dict(k='beneficio', n='Beneficio institucional neto descontado', d='Valor actual de las transferencias y del autoconsumo menos el valor actual de los aportes de la Orden.', f='VA transferencias + VA autoconsumo − VA aportes', u='USD', per='2027-2051, tasa 10 %', campo='impl.resumen.beneficio', uso='Lo que gana el seminario en valor presente después de financiar la explotación.'),
    dict(k='ext', n='Efectivo externo requerido', d='Suma de los aportes de la Orden: cubren el déficit de la caja mensual acumulada y un mes de egresos operativos como reserva.', f='Σ aportes mensuales', u='USD', per='2027-2051', campo='definitivo.props.<propuesta>.m.ext', uso='Se compara con el presupuesto máximo autorizado.'),
    dict(k='ext_sin_reserva', n='Déficit acumulado máximo', d='Mayor saldo negativo de la caja mensual acumulada, sin reserva.', f='−mínimo de la caja mensual acumulada', u='USD', per='2027-2051', campo='impl.resumen.ext_sin_reserva', uso='Necesidad de financiación sin reserva. Es menor que el efectivo externo.'),
    dict(k='aporte', n='Aporte de explotación con autoconsumo', d='Flujo monetario de explotación más autoconsumo, antes de la reserva y de la política de transferencias.', f='Flujo monetario + autoconsumo', u='USD por año', per=_RG, campo='impl.resumen.aporte', uso='Base del VAN económico. No es lo que recibe el seminario cada año.'),
    dict(k='van', n='Valor actual del aporte de explotación', d='Valor actual del aporte de explotación con autoconsumo, sin descontar el trabajo de la Orden.', f='Σ aporte del año ÷ 1,10^(año − 2026)', u='USD', per='2027-2051, tasa 10 %', campo='impl.resumen.van', uso='Paso intermedio del VAN económico. No reemplaza al VAN económico.'),
    dict(k='emp', n='Empleo remunerado', d='Puestos equivalentes de tiempo completo pagados: producción, transformación especializada, comercialización y administración.', f='Jornales pagados del año ÷ 250', u='puestos', per=_RG, campo='definitivo.props.<propuesta>.m.emp', uso='Trabajo generado. No incluye a las siete personas de la Orden.'),
]
for _x in DICC:
    _x['valores'] = {}
    for _i in PUB:
        _m = DEF['props'][_i]['m']; _r = D[_i]['resumen']
        _x['valores'][_i] = _m.get(_x['k'], _r.get(_x['k'])) if _x['k'] != 'margen' else None
# decisiones condicionadas: fecha límite según la primera erogación de la obra, responsable, validaciones previas y capital que habilita
_MES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
def _mes_t(t):
    a_ = int(math.floor(t + 1e-6)); return '%s de %d' % (_MES[int(round((t - a_) * 12)) % 12], a_)
_DEC = {
    'Obra avícola y granja porcina comercial': (['SIT', 'CAM', 'SIT2'], 'Padre administrador con veterinario autorizado', ['V4', 'V7', 'V6'], None),
    'Pozos 2 y 3 y superficie regada': (['POZO2', 'POZO3'], 'Padre administrador', [], ['POZO2', 'POZO3']),
    'Estanques de tilapia (2 ha)': (['TIL'], 'Encargado de granja', ['V2'], None),
    'Expansión de la guadua': (['GUR', 'GUL', 'GUB'], 'Superior de la Orden con el padre administrador', ['V13', 'V12', 'V8'], None),
    'Planta de preservado de caña': (['PRES', 'PRE'], 'Superior de la Orden con el padre administrador', ['V12'], ['PRES']),
    'Método constructivo del galpón': ([], 'Padre administrador', ['V5', 'V6'], None),
    'Pollos de engorde': (['POC', 'MOL2', 'SALm', 'PIL'], 'Responsable comercial con el padre administrador', ['V1', 'V9'], ['SIT', 'SALm', 'MOL2']),
    'Cerdas madres y chacinados': (['CEC', 'CEK', 'CHP', 'CHL', 'CHC', 'SALA'], 'Padre administrador', ['V1', 'V14'], ['SALA']),
    'Contratación': ([], 'Padre administrador', ['V14'], None),
    'Transferencias al seminario': ([], 'Superior de la Orden', [], None),
    'Aportes de la Orden': ([], 'Superior de la Orden', [], None)}
_VN = {v['id']: v['n'] for v in VALIDACIONES}
for _i in PUB:
    _part = {p_['k']: sum(p_['v']) + sum(p_.get('ct') or [0]) for p_ in D[_i]['partidas']}
    for _d in DEF['planes'][_i]['decisiones']:
        _k, _r, _dep, _pk = _DEC.get(_d['decision'], ([], '', [], None))
        _d['resp'] = _r; _d['depende'] = [_VN[v] for v in _dep if v in _VN] + (['Licencia de uso del agua'] if _d['decision'].startswith('Pozos') else [])
        _d['capital'] = round(sum(_part.get(k, 0) for k in _k)) if _k else None
        if _pk:
            _ts = [g['inicio_t'] for g in GANTT[_i] if g.get('id') in _pk and g.get('inicio_t')]
            if _ts: _d['cuando'] = 'Antes de ' + _mes_t(min(_ts))
DATA = dict(indicadores_def=DICC, meta=dict(version='30', fecha=FECHA, recomendada=None, base=REC, titulo='Plan Maestro Agroproductivo', lugar='Seminario de Pedro Pablo Gómez · Orden de San Elías · Manabí, Ecuador', gasto=GASTO, gasto_max=GASTO_MAX, gasto_actual=DEMOG['param']['gasto_actual'], gasto_serie=_gser[:NH], regimen='promedio de 2042 a 2051',
                      anios=list(range(2027, 2027 + NH)), descuento=0.10, nota='Las cifras son proyecciones del modelo del proyecto, no resultados obtenidos.'),
            auditoria=dict(fecha=FECHA, hallazgos=HALL30), demografia=DEMOG, destinos=DESTINOS, agro=AGRO, suero=SUERO, impl={i: D[i] for i in PUB}, orden=list(PUB), variantes=VAR, historico=HIST, metiso=METISO, causal=CAUSAL, incremental=INC, estres=EST, grid=GRID, sens=SENS,
            productos=PRODUCTOS, catalogo=CATALOGO, actividades=sorted(acts.values(), key=lambda e: -(e['por_impl'].get(REC, {}).get('facturacion', 0) or 0)), instalaciones=INST, gantt=GANTT, validaciones=VALIDACIONES, ejecucion=EJEC27, desembolsos27=DES27,
            territorio=TERR, avicola=AVI, norma=NORMA, agua=AGUA, mercado=MERC, comercial=COM, sistema=SIS, textos=TXT, fuentes=FUENTES, certidumbre=CERT, indicadores=IND, inventario=INVENTARIO, inconsistencias=INCONS, cambios=CAMBIOS,
            grupos_n=GRN, categorias_n=CATN, metodos=METODO, reopt=REOPT, refin=REFIN, definitivo=DEF)
PUBLICA = [  # (texto publicado, reemplazo): la implementación sin tope y las comparaciones con la versión 13 no se muestran (11/12/2026)
    ('y la implementación D compraba lechones', 'y una implementación compraba lechones'),
    ('El escenario de la versión 13 heredó de la versión 12 las actividades de engorde sin tope cero.', 'El escenario heredó de una versión anterior las actividades de engorde habilitadas.'),
    ('Plan conv_A publicado antes de la auditoría:', 'Plan publicado antes de la auditoría:'),
    ('La implementación D se volvió a optimizar y las cuatro se volvieron a valuar.', 'Las implementaciones se volvieron a optimizar y a valuar.'),
    ('llevaba cuatro planes a 1.816 lotes', 'llevaba los planes a 1.816 lotes'), ('Redondeo sin tope en sistema6.redondear.', 'Redondeo no acotado en sistema6.redondear.'),
    ('de B, C y D', 'de B y C'), ('en B, C y D', 'en B y C'), ('«D suma un 2 %», ', ''),
    ('la versión 13 dejaba elegir al optimizador y D ya no lo usaba.', 'el modelo dejaba elegir al optimizador.'),
    ('En D la diferencia llegaba a USD 404 por año', 'La diferencia llegaba a USD 404 por año'),
    ('(diseño avícola v13.1)', '(diseño avícola)'), ('Fuera del optimizador en la versión 13', 'Fuera del optimizador'),
    ('Protocolo de la versión 13: ', 'Protocolo: '), ('Contratación sin tope cuando deja excedente', 'Contratación libre cuando deja excedente'),
    ('Presentación, planilla en línea, documento y Excel de la versión 13.1', 'Presentación, planilla en línea, documento y Excel anteriores a la consolidación'),
    ('Las cuatro implementaciones usan el presupuesto de referencia', 'A y C usan el presupuesto de referencia'),
    ('Modelo v13: ', 'Modelo anterior: '), ('Documento v13, mapa y modelo', 'Documento anterior, mapa y modelo'), ('Presentación v13: ', 'Presentación anterior: '),
    ('y la versión 13 pone estanques de tilapia', 'y el plan pone estanques de tilapia'), ('; A, C y D no cambian.', '; A y C no cambian.'),
    ('las cuatro implementaciones', 'las implementaciones'), ('Las cuatro implementaciones', 'Las implementaciones'), ('cuatro implementaciones', 'implementaciones'),
    ('Las cuatro mantienen', 'Las tres mantienen')]
def publica(o):
    if isinstance(o, str):
        for a_, b_ in PUBLICA: o = o.replace(a_, b_)
        return o
    if isinstance(o, dict): return {k: publica(v) for k, v in o.items()}
    if isinstance(o, list): return [publica(v) for v in o]
    return o
DATA = publica(DATA)
def limpia(o):
    if isinstance(o, float): return None if (math.isnan(o) or math.isinf(o)) else round(o, 4)
    if isinstance(o, dict): return {str(k): limpia(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [limpia(v) for v in o]
    if isinstance(o, (np.floating,)): return limpia(float(o))
    if isinstance(o, (np.integer,)): return int(o)
    return o
# ---------------------------------------------------------------- separación del archivo histórico
# La plataforma pública lleva solo el proyecto vigente, sus datos técnicos, las alternativas actuales y los anexos.
# El historial de desarrollo (auditorías, cambios, versiones anteriores y comparaciones antes y después) va al archivo
# de investigación del repositorio, fuera de los archivos publicados.
ARCH_TOP = ('textos', 'metiso', 'auditoria', 'historico', 'refin', 'reopt', 'cambios', 'inconsistencias', 'inventario', 'estres', 'categorias_n', 'grupos_n', 'catalogo')
ARCH_IMPL = ('hist', 'antes', 'antes_demo', 'antes_destino', 'antes_agro', 'antes_comercial', 'calculo_a', 'run_prev', 'run', 'agua_cambios', 'ajuste_comercial', 'fichas', 'dietas', 'ap', 'cj')
ARCHIVO = {k: DATA.pop(k) for k in ARCH_TOP if k in DATA}
ARCHIVO['validacion_suero'] = [v for v in DATA['validaciones'] if v['id'] == 'V10']; DATA['validaciones'] = [v for v in DATA['validaciones'] if v['id'] != 'V10']   # ninguna propuesta tiene quesería
for _i in DATA['gantt']: DATA['gantt'][_i] = [t for t in DATA['gantt'][_i] if t.get('id') != 'V10']
# los textos de trabajo (matriz, restricciones, ejecución, validaciones y mercado) quedan enteros en ARCHIVO['textos']
ARCHIVO['destinos_incons'] = DATA['destinos'].pop('incons', None)
for _i in DATA['impl']:
    if 'ajuste_comercial' in DATA['impl'][_i]: DATA['impl'][_i]['anual']['ctc'] = DATA['impl'][_i]['ajuste_comercial']['ctc']   # crédito a clientes: dato vigente
ARCHIVO['impl'] = {i: {k: DATA['impl'][i].pop(k) for k in ARCH_IMPL if k in DATA['impl'][i]} for i in DATA['impl']}
if isinstance(DATA.get('agro'), dict) and 'antes' in DATA['agro']: ARCHIVO['agro_antes'] = DATA['agro'].pop('antes')
for _i in DATA['impl']:
    _ag = DATA['impl'][_i].get('agro')
    if isinstance(_ag, dict) and 'antes' in _ag: ARCHIVO['impl'][_i]['agro_antes'] = _ag.pop('antes')
ARCH_OUT = os.path.join(os.path.dirname(os.path.dirname(OUT)), '..', 'modelo', 'archivo', 'proyecto_historico.json')
os.makedirs(os.path.dirname(ARCH_OUT), exist_ok=True)
json.dump(limpia(ARCHIVO), open(ARCH_OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(limpia(DATA), open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok', os.path.getsize(OUT)//1024, 'KB', {i: (round(D[i]['resumen']['ext']), round(D[i]['resumen']['aporte'])) for i in PUB})
print('causal CA', {k: round(v) if isinstance(v, float) else v for k, v in CAUSAL['contable']['CA'].items() if k in ('diferencia_mes_Y', 'efecto_momento', 'ext_X', 'ext_Y', 'mes_X', 'mes_Y')})
print('sens control', {i: SENS[i]['control_p95'] for i in PUB})
print('inc', [(x['de'], x['a'], round(x['capital']), round(x['van']), x['recupero_txt']) for x in INC])
print('metiso', [m['efectos'] for m in METISO]); print('terr', TERR['disponible_produccion'], TERR['usada_produccion'])
