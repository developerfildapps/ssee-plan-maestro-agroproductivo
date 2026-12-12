# -*- coding: utf-8 -*-
"""Bloque de las propuestas vigentes para la plataforma (versión 19, copia de reopt_datos.py de la versión 18).
Versión 18: bloque de la reoptimización (12/12/2026).
Lee las tres propuestas con tope de efectivo externo, sus métricas, el estrés, las corridas auxiliares, la auditoría de la versión
comercial y la matriz de decisiones. Escribe <base>/web/reopt_datos.json (base: /home/claude/v19b). Ninguna cifra se escribe a mano."""
import json, os, glob, sys, importlib.util
import numpy as np
V18B = os.environ.get('SSEE_BASE', '/home/claude/v19b/'); V132 = '/home/claude/v132/'; V18P = '/home/claude/v18b/'   # V18B: base vigente (nombre heredado); V18P: versión 18 publicada
jl = lambda p: json.load(open(p))
CFG = jl(V18B + 'config.json'); REC = CFG['rec']; IDS = ('A', 'B', 'C'); TOPE = dict(A=200000, B=300000, C=400000)
RUN = CFG['impl']
runs = {os.path.basename(f)[:-5]: jl(f) for f in glob.glob(V18B + 'r/*.json')}
MET = {i: jl(V18B + 'met/%s.json' % RUN[i]) for i in IDS}
W = {i: jl(V18B + 'web/%s.json' % RUN[i]) for i in IDS}
COM = jl(V18B + 'web/comercial_datos.json')
OLDW = jl(V18P + 'web/%s.json' % json.load(open(V18P + 'config.json'))['impl'][REC])   # versión 18: misma propuesta (mismo tope)
OLD = jl('/home/claude/dest/bak/proyecto_antes_reopt.json')
AUD = jl('/home/claude/v18/datos/auditoria_comercial.json')     # auditoría de la versión comercial (se conserva como historial)
MET18 = {i: jl('/home/claude/v19/m18/%s.json' % RUN[i]) for i in IDS}   # versión 18 medida con metricas19
spec = importlib.util.spec_from_file_location('d18', '/home/claude/v19/decisiones19.py'); d18 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d18)
r0 = lambda x: None if x is None else round(float(x))
r2 = lambda x: None if x is None else round(float(x), 2)
reg = lambda v, a=15, b=25: float(np.mean(np.array(v, float)[a:b]))

# ------------------------------------------------------------------ indicadores de cada propuesta
IND = [('ext', 'Efectivo externo máximo', 'usd'), ('mes_txt', 'Mes del máximo déficit', 'txt'), ('aportes_externos', 'Inyecciones externas con la política de transferencias', 'usd'),
       ('inv10', 'Inversión acumulada de 2027 a 2036, con reposiciones', 'usd'), ('ct_max', 'Capital de trabajo comercial máximo', 'usd'), ('ventas', 'Facturación de régimen', 'usd'),
       ('caja', 'Ganancia monetaria de régimen', 'usd'), ('evitado', 'Ahorro alimentario de régimen', 'usd'), ('aporte', 'Aporte económico total de régimen', 'usd'),
       ('transferible', 'Efectivo transferible al seminario por año (régimen)', 'usd'), ('cobertura', 'Cobertura del gasto con el aporte total', 'pct'),
       ('cobertura_monetaria', 'Cobertura del gasto con la ganancia monetaria', 'pct'), ('cobertura_min', 'Cobertura mínima de un año del régimen', 'pct'),
       ('primer_aporte', 'Primer año con transferencia al seminario', 'anio'), ('anio60', 'Año en que el aporte cubre el 60 % del gasto', 'anio'),
       ('anio100', 'Año en que el aporte cubre el 100 % del gasto', 'anio'), ('van_explotacion', 'VAN de la explotación a 10 %', 'usd'), ('tir', 'TIR de la explotación', 'pct'),
       ('van_transf', 'Valor actual de las transferencias al seminario, sin restar las inyecciones externas', 'usd'), ('van_aporte', 'Valor actual del aporte total (con ahorro alimentario)', 'usd'),
       ('van_economico', 'Valor actual económico con el trabajo de la Orden a USD 25 el jornal', 'usd'), ('recupero', 'Año de recupero del capital', 'anio'),
       ('emp', 'Empleo pagado de régimen (puestos)', 'n1'), ('jor_orden', 'Jornales de la Orden por año (régimen)', 'n0'), ('madura', 'Año de maduración', 'anio'),
       ('maiz_comprado', 'Maíz comprado por año (kg, régimen)', 'n0'), ('locales_n', 'Locales propios', 'n0'), ('camiones_n', 'Camiones propios', 'n0')]
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
def mes_txt(m): m = int(m) - 1; return f'{MESES[m % 12]} de {2027 + m // 12}'
for i in IDS:
    m = MET[i]; m['mes_txt'] = mes_txt(m['mes_ext']); m['locales_n'] = len(m['apertura']); m['camiones_n'] = len(m['camiones'])
COMP = [dict(k=k, n=n, t=t, v={i: MET[i].get(k) for i in IDS}) for k, n, t in IND]

# ------------------------------------------------------------------ cumplimiento del tope (caja mensual, 240 meses)
CUMPLE = {}
for i in IDS:
    m = MET[i]; ac = m['serie']['acum_mes']
    CUMPLE[i] = dict(tope=TOPE[i], ext=r0(m['ext']), mes=m['mes_ext'], mes_txt=m['mes_txt'], holgura=r0(TOPE[i] - m['ext']), aportes_externos=r0(m['aportes_externos']),
                     cumple=bool(m['ext'] <= TOPE[i] and m['aportes_externos'] <= TOPE[i] + 1.0), acum_mes=ac[:144],
                     transf=m['transf'][:20], inv_serie=m['inv_serie'][:20])

# ------------------------------------------------------------------ crecimiento: animales, plantaciones, galpón, red comercial
def serie_L(w, a): v = w['Ly'].get(a); return [round(float(v[min(y, len(v)-1)]), 3) for y in range(20)] if v else [0.0]*20
CREC = {}
for i in IDS:
    w = W[i]; f = w['fisico']; pl = runs[RUN[i]]['plan']; com = pl.get('com', {})
    vb = [10*(a + b) for a, b in zip(serie_L(w, 'VAB'), serie_L(w, 'VAS'))]; vr = [10*(a + b) for a, b in zip(serie_L(w, 'VABr'), serie_L(w, 'VASr'))]
    madres = [0.5*sum(x) for x in zip(serie_L(w, 'CEC'), serie_L(w, 'CEK'), serie_L(w, 'LEC'))]
    cb = list(np.cumsum(com.get('cerdas_compradas', [0.0]*20)))[:20] + [0.0]*20
    CREC[i] = dict(
        anios=list(range(2027, 2047)),
        vacas_fundacion=[round(x, 1) for x in vb], vacas_propias=[round(x, 1) for x in vr], vacas=[x['vacas'] for x in f[:20]],
        madres=[round(x, 1) for x in madres], madres_compradas=[round(float(min(x, y)), 1) for x, y in zip(cb[:20], madres)],
        madres_propias=[round(float(max(0.0, y - x)), 1) for x, y in zip(cb[:20], madres)], cerdos=[x['cerdos'] for x in f[:20]],
        pollitos=[x['pollitos'] for x in f[:20]], galpon_m2=[x['galpon_construido_m2'] for x in f[:20]], secciones=[x['secciones'] for x in f[:20]],
        tilapia_ha=[x['tilapia_ha'] for x in f[:20]], guadua_ha=[x['guadua_ha'] for x in f[:20]], canas=[x['canas_preservadas'] for x in f[:20]],
        cafe_ha=[x['cafe_ha'] for x in f[:20]], cacao_ha=[x['cacao_ha'] for x in f[:20]], colmenas=[x['colmenas'] for x in f[:20]],
        frutales_ha=serie_L(w, 'FRU'), huerta_ha=serie_L(w, 'HUE'), queso_lotes=[x['queso_lotes'] for x in f[:20]], chacinados_t=[x['chacinados_t'] for x in f[:20]],
        locales=[x['locales'] for x in f[:20]], camiones=[x['camiones'] for x in f[:20]], clientes=[x['clientes'] for x in f[:20]], personal_comercial=[x['personal_comercial'] for x in f[:20]],
        maiz_prod=[r0(x) for x in w['R25']['maiz_prod'][:20]], maiz_comp=[r0(x) for x in w['R25']['maiz_comp'][:20]],
        srv=com.get('srv_fijo') or {}, apertura=com.get('locales') or {}, compras_cerdas=r2(sum(com.get('cerdas_compradas', []))),
        cerdas_compradas_anual=[r2(x) for x in (list(com.get('cerdas_compradas', [])) + [0.0] * 20)[:20]])

# ------------------------------------------------------------------ aporte por actividad (régimen 2042-2051) con el costo comercial asignado
GR = dict(POC='Pollos', CEC='Cerdos y chacinados', CEK='Cerdos y chacinados', LEC='Cerdos y chacinados', CHP='Cerdos y chacinados', CHL='Cerdos y chacinados', CHC='Cerdos y chacinados', VAB='Lechería y queso', VAS='Lechería y queso', VAK='Lechería y queso',
          VABr='Lechería y queso', VASr='Lechería y queso', VAKr='Lechería y queso', QUE='Lechería y queso', TIL='Tilapia', GUR='Guadua', GUL='Guadua', GUB='Guadua', PRE='Guadua',
          HUE='Huerta', FRU='Frutales', CAF='Café', CAC='Cacao', MIE='Miel', MAN='Maní', MNI='Maní', GAP='Gallinas', MZP='Maíz', MZL='Maíz', MZB='Maíz', ARR='Arroz', PLA='Plátano', LEG='Legumbres')
DEP = dict(Pollos='Pollitos BB, vacunas, maíz y concentrado proteico comprados', **{'Cerdos y chacinados': 'Núcleo de cachorras comprado una vez; maíz y concentrado comprados; tripas, sal y condimentos comprados'}, Tilapia='Alevines y balanceado comprados', **{'Lechería y queso': 'Pasto propio; sal mineral y cuajo comprados'},
           Guadua='Chusquines del banco propio', Huerta='Semillas compradas', Frutales='Plantones del vivero propio y compras iniciales', Café='Plantas del vivero propio', Cacao='Plantas del vivero propio',
           Miel='Colmenas y cera iniciales compradas', Maní='Semilla propia después del primer año', Gallinas='Pollitas compradas', Maíz='Semilla comprada', Arroz='Semilla comprada', Plátano='Hijuelos propios', Legumbres='Semilla propia')
ACT = {}
for i in IDS:
    w = W[i]; ci = COM['impl'][i]; tasa = {c: (e['costo']/e['ing'] if e['ing'] > 0 else 0.0) for c, e in ci['canal_reg'].items()}
    pca = {}
    for y in range(15, 20):
        for k, (q, v, pr) in w['comercial']['anios'][y]['x'].items():
            p, c, l = k.split('|'); pca.setdefault(p, {}).setdefault(c, 0.0); pca[p][c] += v / 5
    ctp = {}
    for p_ in w['partidas']: ctp[p_['k']] = ctp.get(p_['k'], 0.0) + float(sum(p_['ct'][:20]))
    filas = {}
    for a, e in w['econ_act'].items():
        if max(e['escala']) <= 1e-9: continue
        g = GR.get(a, 'Otros'); x = filas.setdefault(g, dict(g=g, acts=[], inversion=0.0, ct=0.0, facturacion=0.0, ahorro=0.0, costo=0.0, comercial=0.0, margen=0.0, aporte=0.0,
                                                               jornales=0.0, superficie=0.0, agua=0.0, inicio=None, pleno=None, may=0.0, nuevos=0.0))
        x['acts'].append(a); rg = lambda k: reg(e[k]) if k in e else 0.0
        x['inversion'] += float(sum(e['inversion'][:20])); x['ct'] += ctp.get(a, 0.0)
        x['facturacion'] += rg('facturacion'); x['ahorro'] += rg('ahorro'); x['costo'] += rg('costo_directo'); x['margen'] += rg('margen'); x['aporte'] += rg('aporte')
        x['jornales'] += rg('jornales'); x['superficie'] += rg('superficie'); x['agua'] += rg('agua_mes_seco')
        y0 = next((2027 + y for y in range(20) if e['escala'][y] > 1e-6), None); y1 = next((2027 + y for y in range(25) if e['escala'][y] >= 0.98*max(e['escala'])), None)
        x['inicio'] = y0 if x['inicio'] is None else min(x['inicio'], y0 or 9999); x['pleno'] = y1 if x['pleno'] is None else max(x['pleno'], y1 or 0)
        for p in e['produccion']:
            for c, v in pca.get(p, {}).items():
                x['comercial'] += v * tasa.get(c, 0.0)
                if c == 'MAY': x['may'] += v
                if c in ('MIN', 'INS', 'LOC'): x['nuevos'] += v
    out = []
    for g, x in filas.items():
        neto = x['aporte'] - x['comercial']
        out.append(dict(g=g, acts=x['acts'], inversion=r0(x['inversion']), capital_trabajo=r0(x['ct']), facturacion=r0(x['facturacion']), ahorro=r0(x['ahorro']), costo_directo=r0(x['costo']),
                        costo_comercial=r0(x['comercial']), margen=r0(x['margen']), aporte=r0(neto), inicio=x['inicio'], pleno=x['pleno'],
                        recupero=(round(x['inversion'] / neto, 1) if neto > 0 and x['inversion'] > 0 else None), agua_m3_mes_seco=r0(x['agua']), jornales=r0(x['jornales']), ha=r2(x['superficie']),
                        dependencia=DEP.get(g, '') + ('; suero propio en la ración' if (g == 'Cerdos y chacinados' and sum(w.get('suero16', {}).get('usado', [0])) > 1) else ''), riesgo=('alto' if x['facturacion'] > 0 and x['nuevos'] / max(1.0, x['facturacion']) > 0.6 else ('medio' if x['facturacion'] > 0 and x['nuevos'] / max(1.0, x['facturacion']) > 0.25 else 'bajo'))))
    ACT[i] = sorted(out, key=lambda z: -(z['aporte'] or 0))

# ------------------------------------------------------------------ valor marginal de cada tramo de capital
def grupos_inv(i):
    acc = {}
    for p in W[i]['partidas']:
        acc[p['grupo']] = acc.get(p['grupo'], 0.0) + sum(p['v'][:10])
    return acc
MARG = []
for X, Y in (('A', 'B'), ('B', 'C'), ('A', 'C')):
    mx, my = MET[X], MET[Y]; gx, gy = grupos_inv(X), grupos_inv(Y)
    dif_inv = {g: r0(gy.get(g, 0.0) - gx.get(g, 0.0)) for g in sorted(set(gx) | set(gy)) if abs(gy.get(g, 0.0) - gx.get(g, 0.0)) > 500}
    cx, cy = CREC[X], CREC[Y]
    MARG.append(dict(de=X, a=Y, capital=r0(my['ext'] - mx['ext']), tope=TOPE[Y] - TOPE[X], aporte=r0(my['aporte'] - mx['aporte']), caja=r0(my['caja'] - mx['caja']),
                     van_explotacion=r0(my['van_explotacion'] - mx['van_explotacion']), van_transf=r0(my['van_transf'] - mx['van_transf']), van_aporte=r0(my['van_aporte'] - mx['van_aporte']),
                     a60=(mx['anio60'], my['anio60']), emp=round(my['emp'] - mx['emp'], 1),
                     van_por_dolar=(round((my['van_aporte'] - mx['van_aporte']) / (my['ext'] - mx['ext']), 2) if my['ext'] - mx['ext'] > 1000 else None),
                     inversion_10_por_grupo=dif_inv,
                     fisico=dict(pollitos_2030=(cx['pollitos'][3], cy['pollitos'][3]), galpon_2030=(cx['galpon_m2'][3], cy['galpon_m2'][3]), madres_2032=(cx['madres'][5], cy['madres'][5]),
                                 locales_2030=(cx['locales'][3], cy['locales'][3]), clientes_2030=(cx['clientes'][3], cy['clientes'][3]))))

# ------------------------------------------------------------------ robustez (estrés con plan fijo, métricas completas)
EST_N = dict(base='Hipótesis central', sin_guadua='La guadua no cumple sus condiciones: todo el galpón convencional', p95='Precios de venta 5 % más bajos', p90='Precios de venta 10 % más bajos', p85='Precios de venta 15 % más bajos',
             p105='Precios de venta 5 % más altos', p110='Precios de venta 10 % más altos', costo115='Alimento, insumos y costos de granja 15 % más altos',
             obra120='Obra y equipo 20 % más caros', rinde90='Rendimientos productivos 10 % más bajos', orden70='Trabajo de la Orden 30 % menor (se contrata la diferencia)',
             orden50='Trabajo de la Orden a la mitad (se contrata la diferencia)', rampa='Clientes que llegan más lento y locales un año más tarde',
             part75='Participación de mercado alcanzable 25 % más baja', incob3='Incobrables tres veces más altos',
             regulatoria='Permisos un año más tarde: segundo sitio de cerdos, sala de chacinados y planta láctea', sincana='Sin comprador de caña guadua',
             agua80='Caudal de pozos y albarrada 20 % más bajo', ref='Precios de referencia de carnicería de ciudad',
             combinado='Precios 10 % más bajos, costos 15 % más altos y obra 20 % más cara a la vez')
ROB = {}; EQ = {}
for i in IDS:
    filas = []
    for n, t in EST_N.items():
        f = V18B + 'est/%s_%s.json' % (i, n)
        if not os.path.exists(f): continue
        m = jl(f)
        fila = dict(id=n, n=t, ext=r0(m['ext']), aportes_externos=r0(m['aportes_externos']), aporte=r0(m['aporte']), caja=r0(m['caja']), van_explotacion=r0(m['van_explotacion']),
                    van_transf=r0(m['van_transf']), tir=m['tir'], anio60=m['anio60'], cobertura=round(m['cobertura'], 4), cumple_tope=bool(m['ext'] <= TOPE[i]), primer_aporte=m['primer_aporte'],
                    van_econ_25=r0(m.get('van_econ_25')), sost60_f=m.get('sost60_f'), cobf_min_reg=(round(m['cobf_min_reg'], 4) if m.get('cobf_min_reg') is not None else None), emp=round(m['emp'], 1))
        fa = V18B + 'est/%s_%s_adapt.json' % (i, n); fp = V18B + 'est/%s_%s_adapt_plan.json' % (i, n)
        if os.path.exists(fa) and os.path.exists(fp):
            ma = jl(fa); pa = jl(fp).get('adapt', {})
            fila['adapt'] = dict(ext=r0(ma['ext']), cumple_tope=bool(ma['ext'] <= TOPE[i]), aporte=r0(ma['aporte']), cobertura=round(ma['cobertura'], 4), van_explotacion=r0(ma['van_explotacion']),
                                 van_econ_25=r0(ma.get('van_econ_25')), anio60=ma['anio60'], sost60_f=ma.get('sost60_f'), cobf_min_reg=round(ma['cobf_min_reg'], 4), emp=round(ma['emp'], 1),
                                 congelamientos=[p_['anio'] for p_ in pa.get('pasos', [])], pasos=pa.get('pasos', []))
        filas.append(fila)
    ROB[i] = filas
    pts = sorted([(dict(p85=0.85, p90=0.9, p95=0.95, base=1.0, p105=1.05, p110=1.10)[f['id']], f) for f in filas if f['id'] in ('p85', 'p90', 'p95', 'base', 'p105', 'p110')])
    def corte(key, umbral):
        for (x0, a), (x1, b) in zip(pts, pts[1:]):
            va, vb = a[key], b[key]
            if va is None or vb is None: continue
            if (va - umbral) * (vb - umbral) <= 0 and va != vb: return round(x0 + (umbral - va) * (x1 - x0) / (vb - va), 3)
        return None
    g = MET[i]['gasto']
    EQ[i] = dict(precio_tope=corte('ext', TOPE[i]), precio_van0=corte('van_explotacion', 0.0), precio_caja0=corte('caja', 0.0), precio_60=corte('aporte', 0.6 * g), precio_econ0=corte('van_econ_25', 0.0),
                 margen_tope=r0(TOPE[i] - MET[i]['ext']), margen_tope_pct=round((TOPE[i] - MET[i]['ext']) / TOPE[i], 4))

# ------------------------------------------------------------------ recomendación (texto armado con las cifras)
def _m(x): return 'USD ' + '{:,.0f}'.format(round(x)).replace(',', '.')
def _p90(i): return next((f for f in ROB[i] if f['id'] == 'p90'), None)
mg = {(x['de'], x['a']): x for x in MARG}
_t = []
ab, bc = mg[('A', 'B')], mg[('B', 'C')]
_t.append(f"De A a B: {_m(ab['capital'])} más de efectivo externo suman {_m(ab['van_explotacion'])} de VAN de la explotación y el 60 % del gasto llega en {ab['a60'][1]} en lugar de {ab['a60'][0]}.")
_t.append(f"De B a C: {_m(bc['capital'])} más suman {_m(bc['van_explotacion'])} de VAN, {_m(bc['aporte'])} de aporte por año y el 60 % llega en {bc['a60'][1]} en lugar de {bc['a60'][0]}.")
pb, pc_ = _p90(REC), _p90('C')
if pb and pc_:
    _t.append(f"Con precios de venta 10 % más bajos y el mismo plan, {REC} necesita {_m(pb['ext'])} y C necesita {_m(pc_['ext'])}.")
_t.append(f"Se recomienda la propuesta {REC}. Si la Orden dispone de USD 400.000, {REC} deja {_m(400000 - MET[REC]['ext'])} sin comprometer como reserva frente a una baja de precios." if (pb and pb['ext'] <= 400000) else f"Se recomienda la propuesta {REC}.")
if REC != 'C' and MET['C']['van_explotacion'] > MET[REC]['van_explotacion']:
    _t.append("C rinde más con los precios previstos. La elección puede revisarse con los resultados de las pruebas comerciales de 2027 y 2028.")
RECO = dict(id=REC, puntos=_t)
if os.path.exists(V18B + 'web/refin19.json'): RECO = dict(id=REC, puntos=jl(V18B + 'web/refin19.json')['seleccion']['puntos'])   # versión 19: selección integral

# ------------------------------------------------------------------ comparación con la versión comercial y conciliación de la mejora
def r25(w, k): return reg(w['R25'][k]) if k in w['R25'] else 0.0
wn = W[REC]; mo = AUD['C']['met_despues']
KREC = (('ventas', 'Facturación'), ('costos', 'Costos de producción'), ('com_costo', 'Costos comerciales en efectivo (flete, locales, incobrables, merma)'),
        ('com_personal', 'Personal comercial'), ('mo_contratada', 'Mano de obra contratada total (incluye la comercial)'), ('estructura', 'Estructura'), ('coord', 'Coordinación'),
        ('inversion', 'Inversión de régimen'), ('reposicion', 'Reposiciones'), ('evitado', 'Ahorro alimentario'))
conc = [dict(k=k, n=n, antes=r0(r25(OLDW, k)), despues=r0(r25(wn, k)), dif=r0(r25(wn, k) - r25(OLDW, k))) for k, n in KREC]
conc = [c for c in conc if (c['antes'] or c['despues'])]
# efecto de cada término sobre el aporte (los costos restan)
signo = dict(ventas=1, evitado=1); efecto = [dict(n=c['n'], efecto=r0(signo.get(c['k'], -1) * c['dif'])) for c in conc if c['k'] not in ('com_personal', 'com_costo')]
grupos_v = sorted(set(OLDW['ventas_grupo']) | set(wn['ventas_grupo']))
vg = [dict(g=g, antes=r0(reg(OLDW['ventas_grupo'].get(g, [0]*25), 15, 20)), despues=r0(reg(wn['ventas_grupo'].get(g, [0]*25), 15, 20))) for g in grupos_v]
for x in vg: x['dif'] = x['despues'] - x['antes']
# parámetros: precios, costos unitarios y salarios iguales en las dos versiones
par_ok = []
for p, v in OLDW['precios'].items():
    n_ = wn['precios'].get(p)
    if n_ is not None: par_ok.append(abs((n_.get('s1') or 0) - (v.get('s1') or 0)) < 1e-9 and abs((n_.get('pa') or 0) - (v.get('pa') or 0)) < 1e-9)
uni_ok = []
for a, u in OLDW['unidades'].items():
    n_ = wn['unidades'].get(a)
    if n_ is not None and 'cost' in u: uni_ok.append(abs(n_['cost'] - u['cost']) < 1e-6 and abs(n_.get('jor', 0) - u.get('jor', 0)) < 1e-9)
g_ok = [abs(wn['G'][k] - OLDW['G'][k]) < 1e-9 for k in ('jornal', 'imprev', 'p_maiz_c', 'estructura') if k in wn['G'] and k in OLDW['G']]
mc = COM['matriz']; mo_ = OLD['comercial']['matriz']
pz_ok = all(json.dumps(a['precios'], sort_keys=True) == json.dumps(b['precios'], sort_keys=True) for a, b in zip(mc, mo_))
CONC = dict(antes=dict(corrida='conv_B_250', aporte=mo['aporte'], caja=mo['caja'], ext=mo['ext'], van=mo['van'], ventas=mo['ventas'], anio60=mo['anio60'], emp=mo['emp']),
            despues=dict(corrida=RUN[REC], aporte=r0(MET[REC]['aporte']), caja=r0(MET[REC]['caja']), ext=r0(MET[REC]['ext']), van=r0(MET[REC]['van_aporte']), ventas=r0(MET[REC]['ventas']),
                         anio60=MET[REC]['anio60'], emp=round(MET[REC]['emp'], 1)),
            terminos=conc, efecto=efecto, ventas_grupo=vg,
            parametros=dict(precios_iguales=all(par_ok), n_precios=len(par_ok), unidades_iguales=all(uni_ok), n_unidades=len(uni_ok), generales_iguales=all(g_ok), matriz_canales_igual=pz_ok),
            nota='Precios por producto y canal, costos unitarios, jornales, salarios, rampas de clientes, participación de mercado y tasas son los mismos de la versión comercial. La mejora sale de decidir juntos la escala, el calendario, la red comercial y la inversión.')

# ------------------------------------------------------------------ historial de la optimización (iteraciones del tope)
OPT = {}
for i in IDS:
    r = runs[RUN[i]]
    OPT[i] = dict(iteraciones=r.get('hist', []), brecha=(r['plan'].get('milp') or {}).get('brecha'), spec={k: v for k, v in r.get('spec', {}).items() if k in ('tope', 'margen', 'tl', 'iter', 'lam', 'p18', 'avi')})

datos = dict(fecha='2026-12-12', version='19', recomendada=REC, met18={i: {k: v for k, v in MET18[i].items() if k not in ('serie', 'L', 'stress', 'jor_mes_act', 'cob_serie', 'cobm_serie', 'cobf_serie')} for i in IDS}, recomendacion=RECO, tope=TOPE, corridas=RUN, comparacion=COMP, cumplimiento=CUMPLE, crecimiento=CREC, actividades=ACT, marginal=MARG,
             robustez=ROB, equilibrio=EQ, conciliacion=CONC, auditoria=AUD, decisiones=d18.MATRIZ, optimizacion=OPT,
             metricas={i: {k: v for k, v in MET[i].items() if k not in ('serie', 'L', 'stress')} for i in IDS},
             series={i: dict(MET[i]['serie'], acum_mes=MET[i]['serie']['acum_mes'][:144]) for i in IDS})
json.dump(datos, open(V18B + 'web/reopt_datos.json', 'w'), ensure_ascii=False, default=float)
print('reopt_datos', {i: (r0(MET[i]['ext']), r0(MET[i]['aporte']), r0(MET[i]['van_explotacion'])) for i in IDS})
