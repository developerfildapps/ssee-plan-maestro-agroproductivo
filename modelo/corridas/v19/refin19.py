# -*- coding: utf-8 -*-
"""Bloque del refinamiento económico (versión 19, 12/12/2026) para la plataforma y los documentos.
Lee las propuestas finales (/home/claude/v19b), la versión 18 medida con las mismas métricas (/home/claude/v19/m18), el estrés con plan fijo y
con política adaptativa, la frontera estructural, las corridas del optimizador con precio sombra del jornal, las variantes constructivas,
el rodeo fundador, el maíz y el presupuesto de la guadua. Escribe /home/claude/v19b/web/refin19.json. Ninguna cifra se escribe a mano."""
import json, os, glob, sys
import numpy as np
VB = os.environ.get('SSEE_BASE', '/home/claude/v19b/'); V19 = '/home/claude/v19/'; V18B = '/home/claude/v18b/'
jl = lambda p: json.load(open(p))
CFG = jl(VB + 'config.json'); REC = CFG['rec']; IDS = ('A', 'B', 'C'); RUN = CFG['impl']; TOPE = dict(A=200000, B=300000, C=400000)
MET = {i: jl(VB + 'met/%s.json' % RUN[i]) for i in IDS}
M18 = {i: jl(V19 + 'm18/%s.json' % RUN[i]) for i in IDS}
W = {i: jl(VB + 'web/%s.json' % RUN[i]) for i in IDS}
RUNS = {i: jl(VB + 'r/%s.json' % RUN[i]) for i in IDS}
def est(i, n, base=VB + 'est/'):
    f = base + '%s_%s.json' % (i, n); return jl(f) if os.path.exists(f) else None
r0 = lambda x: None if x is None else round(float(x))
r1 = lambda x: None if x is None else round(float(x), 1)
r3 = lambda x: None if x is None else round(float(x), 3)
r4 = lambda x: None if x is None else round(float(x), 4)
def usd(x): return 'USD ' + '{:,.0f}'.format(round(x)).replace(',', '.')
def num(x, d=0): s = '{:,.{d}f}'.format(x, d=d); return s.replace(',', 'X').replace('.', ',').replace('X', '.')
def pct(x, d=1): return num(100 * x, d) + ' %'
def sgn(x): return ('+' if x >= 0 else '−') + usd(abs(x))
GASTO = 376200.0
df = 1 / 1.1 ** np.arange(1, 26)

# ------------------------------------------------------------------ 1. auditoría del VAN monetario y del VAN económico
def aud(m):
    s = m['serie']; ap = np.array(s['ap'], float); cj = np.array(s['cj'], float); ev = np.array(s['ev'], float)
    jh = np.array(m['jor_orden_serie'], float); inv = np.array(m['inv_serie'], float)
    e25 = ap - 25 * jh
    oper = cj + inv                                          # resultado de operación del año: caja antes de inversiones y reposiciones
    return dict(van_explotacion=r0(m['van_explotacion']), tir=r3(m['tir']), van_aporte=r0(m['van_aporte']), va_evitado=r0(m['va_evitado']), va_jor_orden=r0(m['va_jor_orden']),
                van_econ_25=r0(m['van_econ_25']), van_econ_20=r0(m['van_econ_20']), residual_25=r0(m['residual_econ_25']), residual_20=r0(m['residual_econ_20']),
                van_econ_25_res=r0(m['van_econ_25'] + m['residual_econ_25']), van_econ_20_res=r0(m['van_econ_20'] + m['residual_econ_20']), residual_expl=r0(m['residual_expl']),
                jornal_equilibrio=r1(m['jornal_equilibrio']), flujo_econ_reg_25=r0(m['flujo_econ_reg_25']), flujo_econ_reg_20=r0(m['flujo_econ_reg_20']),
                va_econ_inversion=r0((e25[:8] * df[:8]).sum()), va_econ_regimen=r0((e25[8:] * df[8:]).sum()),
                primer_oper_pos=next((2027 + y for y in range(25) if oper[y] > 0 and (oper[y:] > 0).all()), None), primer_econ_pos=next((2027 + y for y in range(25) if e25[y] > 0 and (e25[y:] > 0).all()), None),
                serie=dict(econ25=[r0(x) for x in e25], econ20=[r0(x) for x in ap - 20 * jh], caja=[r0(x) for x in cj], operacion=[r0(x) for x in oper], inversion=[r0(x) for x in inv],
                           jor_orden=[r0(x) for x in jh], evitado=[r0(x) for x in ev]))
AUDV = {i: dict(v19=aud(MET[i]), v18=aud(M18[i])) for i in IDS}
VERIF = []
for i in IDS:
    w = W[i]; R = w['R25']; jt = np.array(R['jornales'][:25], float); jc = np.array(R['jor_contratados'][:25], float); jh = np.array(MET[i]['jor_orden_serie'], float)
    ap = np.array(R['aporte'][:25], float); cj = np.array(R['caja_unidad'][:25], float); ev = np.array(R['evitado'][:25], float)
    VERIF.append(dict(id=i, jornales_suma=bool(np.allclose(jh + jc, jt, atol=1.0)), aporte_suma=bool(np.allclose(cj + ev, ap, atol=2.0)),
                      econ_recalculado=bool(abs(((ap - 25 * jh) * df).sum() - MET[i]['van_econ_25']) < 5.0)))
CHEQUEOS = [
    'Cada jornal del año se cuenta una sola vez: jornales de la Orden más jornales pagos igualan el total de jornales del modelo en los 25 años de las tres propuestas.' if all(v['jornales_suma'] for v in VERIF) else 'Revisar: jornales de la Orden más jornales pagos no igualan el total.',
    'El aporte de cada año es la caja de la explotación más el ahorro alimentario. La caja ya resta la mano de obra pagada, la estructura, las inversiones y las reposiciones.' if all(v['aporte_suma'] for v in VERIF) else 'Revisar: el aporte no es caja más ahorro.',
    'El VAN económico se recalculó desde las series anuales: aporte menos los jornales de la Orden a USD 25, descontado al 10 % en 25 años. Coincide con el del modelo.' if all(v['econ_recalculado'] for v in VERIF) else 'Revisar: el VAN económico recalculado no coincide.',
    'La inversión en efectivo de las obras no incluye mano de obra. Los jornales de obra de la Orden entran en el valor económico y los contratados en la caja.',
    'El ahorro alimentario suma en el valor económico y en la cobertura. No suma en el VAN monetario ni en el efectivo transferible.',
    'Las transferencias al seminario reparten la caja. No se suman al VAN de la explotación.',
    'El efectivo externo entra como flujo negativo de los años de inversión. No se descuenta dos veces.',
    'Horizonte de 25 años (2027 a 2051) al 10 %, sin valor residual en la cifra principal. El valor residual se informa aparte como perpetuidad del flujo de régimen.',
    'La tierra y el agua propias no tienen precio de mercado informado y no se valoran. Ese costo de oportunidad queda fuera de las dos medidas.',
]

# ------------------------------------------------------------------ 2. frontera: estructura, optimizador con precio sombra, propuestas
FR = []
for i in IDS:
    f = V19 + 'fr/%s_conv.json' % i
    if not os.path.exists(f): continue
    for x in jl(f)['combos']:
        if 'error' in x: continue
        FR.append(dict(cap=i, tipo='estructura', quitados=x['quitados'], cob=r4(x['cob']), van_econ_25=r0(x['van_econ_25']), van_econ_20=r0(x['van_econ_20']), van_expl=r0(x['van_expl']),
                       ext=r0(x['ext']), emp=r1(x['emp']), jor_orden=r0(x['jor_orden']), sost60_f=x['sost60_f'], maiz=r0(x['maiz_comp'])))
NOMBRE_MILP = dict(B_e25='Optimizador con el jornal de la Orden a USD 25', B_e20='Optimizador con el jornal de la Orden a USD 20', B_m='Optimizador monetario con la búsqueda ampliada')
MILP = []
for n, t in NOMBRE_MILP.items():
    f = V19 + 'mf/%s.json' % n
    if not os.path.exists(f): continue
    m = jl(f); r = jl(V19 + 'r1/%s.json' % n); mi = r['plan'].get('milp') or {}
    MILP.append(dict(id=n, n=t, cap='B', cob=r4(m['cobertura']), van_econ_25=r0(m['van_econ_25']), van_econ_20=r0(m['van_econ_20']), van_expl=r0(m['van_explotacion']), ext=r0(m['ext']),
                     emp=r1(m['emp']), jor_orden=r0(m['jor_orden']), brecha=r3(mi.get('brecha')), sost60_f=m.get('sost60_f'), maiz=r0(m['maiz_comprado'])))
def eficientes(pts, k):
    return [p for p in pts if not any((q['cob'] >= p['cob'] and q[k] >= p[k]) and (q['cob'] > p['cob'] or q[k] > p[k]) for q in pts if q['cap'] == p['cap'])]
for p in FR + MILP: p['ef25'] = False; p['ef20'] = False
PROP = []
for i in IDS:
    for ver, m in (('v18', M18[i]), ('v19', MET[i])):
        PROP.append(dict(cap=i, tipo='propuesta', id=f'{ver}_{i}', n=f'Propuesta {i}, versión {ver[1:]}', cob=r4(m['cobertura']), van_econ_25=r0(m['van_econ_25']), van_econ_20=r0(m['van_econ_20']),
                         van_expl=r0(m['van_explotacion']), ext=r0(m['ext']), emp=r1(m['emp']), jor_orden=r0(m['jor_orden']), sost60_f=m.get('sost60_f'), maiz=r0(m['maiz_comprado'])))
for p in PROP: p['ef25'] = False; p['ef20'] = False
for k, fl in (('van_econ_25', 'ef25'), ('van_econ_20', 'ef20')):
    for p in eficientes(FR + MILP + PROP, k): p[fl] = True
FRONTERA = dict(estructura=FR, optimizador=MILP, propuestas=PROP,
                nota='Cada punto de estructura es una propuesta de la versión 18 sin uno o más grupos (pollos, cerdos, chacinados, lechería, venta de caña, local), con el mismo calendario para lo que queda. Los puntos del optimizador salen del modelo entero con el jornal de la Orden valuado como costo. Eficiente: ningún otro punto del mismo tope tiene más cobertura y más valor económico a la vez.')

# ------------------------------------------------------------------ 3. trabajo
SBU = {2026: 482.0, 2027: 500.0}
def costo_formal(s): return (15.338 * s + s) / 250.0       # 12 sueldos, décimos, aporte patronal, fondo de reserva (comercial17.costo_anual) por jornada de 250 días
ACTN = dict(POC='Pollos', CEC='Cerdos de traspatio', CEK='Granja porcina', LEC='Lechones', CHP='Chorizo parrillero', CHL='Longaniza', CHC='Chorizo fresco', VAB='Vacas del bajo', VAS='Vacas en vegetación secundaria',
            VAK='Vacas en ladera', VABr='Vaquillonas retenidas (bajo)', VASr='Vaquillonas retenidas (secundaria)', VAKr='Vaquillonas retenidas (ladera)', QUE='Quesería', TIL='Tilapia', GUR='Guadua ribereña',
            GUL='Guadua en recuperación', GUB='Guadua del bajo', PRE='Preservado de caña', HUE='Huerta', FRU='Frutales', CAF='Café', CAC='Cacao', MIE='Miel', MAN='Maní tostado', MNI='Maní',
            GAP='Gallinas', MZP='Maíz en plano', MZL='Maíz en ladera', MZB='Maíz en el borde del bajo', ARR='Arroz', PLA='Plátano y yuca', LEG='Legumbres')
TRAB = {}
for i in IDS:
    m = MET[i]; w = W[i]; ea = w['econ_act']
    filas = []
    for a, jp in sorted(m['jor_act'].items(), key=lambda x: -x[1]):
        e = ea.get(a)
        apr = float(np.mean(e['aporte'][15:25])) if e else 0.0
        filas.append(dict(a=a, n=ACTN.get(a, a), jor=r0(jp), jor_obra=r0(m['jor_obra_act'].get(a, 0.0)), aporte=r0(apr), por_jornal=(r1(apr / jp) if jp > 1 else None),
                          econ25=r0(apr - 25 * jp), econ20=r0(apr - 20 * jp), mes=m['jor_mes_act'].get(a)))
    gasto = m['gasto']; holg = m['aporte'] - 0.6 * gasto
    o70 = est(i, 'orden70'); o50 = est(i, 'orden50')
    esc = []
    for n_, t_, mm in (('base', 'Los 25 puestos de la Orden disponibles', m), ('orden70', 'La Orden aporta el 70 % de los jornales', o70), ('orden50', 'La Orden aporta la mitad de los jornales', o50)):
        if mm is None: continue
        ad = est(i, n_ + '_adapt') if n_ != 'base' else None
        esc.append(dict(id=n_, n=t_, jor_orden=r0(mm['jor_orden']), emp=r1(mm['emp']), emp_campo=r1(mm['emp_campo']), aporte=r0(mm['aporte']), cobertura=r4(mm['cobertura']),
                        van_expl=r0(mm['van_explotacion']), van_econ_25=r0(mm['van_econ_25']), ext=r0(mm['ext']), cumple=bool(mm['ext'] <= TOPE[i]),
                        adapt=(dict(ext=r0(ad['ext']), aporte=r0(ad['aporte']), cobertura=r4(ad['cobertura']), emp=r1(ad['emp'])) if ad else None)))
    jc_campo = m['emp_campo'] * 250.0
    TRAB[i] = dict(jor_orden=r0(m['jor_orden']), jornales=r0(m['jornales']), emp=r1(m['emp']), emp_com=r1(m['emp_com']), emp_campo=r1(m['emp_campo']), puestos=r1(m['puestos_totales']),
                   cap_orden_anual=r0(m['cap_orden_mes'] * 12), cap_orden_mes=m['cap_orden_mes'], mes_total=m['jor_mes_total'], mes_contratado=m['jor_contr_mes'], actividades=filas,
                   jor_obra_total=r0(m['jor_obra_total']), escenarios=esc, holgura_60=r0(holg), puestos_extra_60=r1(max(0.0, holg) / (25.0 * 250.0)),
                   costo_formal={str(k): r1(costo_formal(v)) for k, v in SBU.items()}, efecto_formal=r0(jc_campo * (costo_formal(SBU[2027]) - 25.0)),
                   seminaristas=0)
TRAB_NOTA = ('Los jornales de la Orden son los de sus 25 trabajadores: 7 de parquización a tiempo completo y 18 de obra. El modelo no usa trabajo de seminaristas: su formación académica y '
             'religiosa no se toca. Los puestos pagos son jornales contratados a USD 25 y el personal comercial con sueldo formal.')

# ------------------------------------------------------------------ 4. maíz, rodeo, material vegetal, construcción
MAIZ = jl(V19 + 'datos/maiz19.json')
MAIZ['propuestas'] = {i: dict(comprado=r0(MET[i]['maiz_comprado']), propio=r0(MET[i]['maiz_propio']), parte=r3(MET[i]['maiz_propio'] / max(1.0, MET[i]['maiz_propio'] + MET[i]['maiz_comprado'])),
                              v18_comprado=r0(M18[i]['maiz_comprado']), v18_propio=r0(M18[i]['maiz_propio'])) for i in IDS}
ROD = {}
for i in IDS:
    f = V19 + 'datos/rodeo_%s.json' % i
    if os.path.exists(f):
        d = jl(f); ROD[i] = dict(base=d['vacas_compradas_base'], casos=[dict(caso=c['caso'], vacas=c.get('vacas_compradas'), ext=r0(c['ext']), aporte=r0(c['aporte']), van_expl=r0(c['van_expl']),
                                                                             van_econ_25=r0(c['van_econ_25']), van_econ_20=r0(c['van_econ_20']), regla=c.get('regla_biologica')) for c in d['casos']])
ANIM = {i: dict(vacas_compradas=r1(MET[i]['vacas_compradas']), vacas_propias_final=r1(MET[i]['vacas_propias_final']), vacas_final=r1(MET[i]['vacas_final']),
                cerdas_compradas=r1(MET[i]['cerdas_compradas']), madres_final=r1(MET[i]['madres_final']),
                v18=dict(vacas_compradas=r1(M18[i]['vacas_compradas']), cerdas_compradas=r1(M18[i]['cerdas_compradas']), vacas_final=r1(M18[i]['vacas_final']))) for i in IDS}
sys.path.insert(0, '/home/claude/v6'); import agro16 as AG
pl_ha = sum(f['share'] * f['dens'] for f in AG.FRU.values()); usd_ha = sum(f['share'] * f['dens'] * f['planta'] for f in AG.FRU.values())
reno_ha = sum(f['share'] * f['dens'] for e, f in AG.FRU.items() if f.get('vida', 99) <= 3)
VEG = dict(plantas_ha=r0(pl_ha), costo_plantas_ha=r0(usd_ha), renovacion_ha_3anios=r0(reno_ha),
           propuestas={i: dict(frutales_ha=r3(RUNS[i]['L'].get('FRU', 0.0)), plantas=r0(RUNS[i]['L'].get('FRU', 0.0) * pl_ha), costo=r0(RUNS[i]['L'].get('FRU', 0.0) * usd_ha),
                               guadua_ha=r3(sum(RUNS[i]['L'].get(a, 0.0) for a in ('GUR', 'GUL', 'GUB'))), cafe_ha=r3(RUNS[i]['L'].get('CAF', 0.0)), cacao_ha=r3(RUNS[i]['L'].get('CAC', 0.0)),
                               platano_ha=r3(RUNS[i]['L'].get('PLA', 0.0))) for i in IDS},
           especies=[dict(e=e, curva=f.get('curva') or f.get('sub'), edad_prod=f['edad_prod'], vida=f['vida'], planta=f['planta']) for e, f in AG.FRU.items()],
           origen=[('Guadua', 'Chusquines sacados de las matas del lugar y banco de propagación propio'), ('Café', 'Plantas del vivero propio'), ('Cacao', 'Plantas del vivero propio'),
                   ('Plátano y yuca', 'Hijuelos y estacas propios'), ('Maní y legumbres', 'Semilla propia desde el segundo año'),
                   ('Frutales', 'Plantas compradas en la primera plantación; papaya y maracuyá se renuevan cada tres años y pueden salir de semilla propia en el vivero'),
                   ('Frutales existentes', 'Sin inventario en los archivos del proyecto. Cada árbol confirmado reemplaza una planta nueva de la misma especie y adelanta su cosecha según la edad')])
GUAD = jl(V19 + 'datos/guadua19.json')
CONS = {}
for i in IDS:
    fil = []
    for n_, t_ in (('convencional_' + i, 'Todo convencional'), (RUN[i], 'Guadua condicionada desde 2028 (propuesta)'), ('guad_' + i, 'Todo de guadua, caña comprada hasta 2030')):
        f = VB + 'r/%s.json' % n_
        if not os.path.exists(f): continue
        r = jl(f); fil.append(dict(id=n_, n=t_, ext=r0(r['ext']), van=r0(r['van']), van_econ=r0(r.get('van_econ')), aporte=r0(r['aporte']), anio60=r.get('anio60')))
    CONS[i] = fil
POC_ANIOS = {i: [r0(x) for x in RUNS[i]['plan']['b'].get('POC', [])] for i in IDS}

# ------------------------------------------------------------------ 5. adaptación y estrés
ADAPT_N = dict(sin_guadua='La guadua no cumple sus condiciones: todo el galpón convencional', p95='Precios 5 % más bajos', p90='Precios 10 % más bajos', p85='Precios 15 % más bajos', costo115='Insumos y alimento 15 % más caros', obra120='Obra y equipo 20 % más caros',
               rinde90='Rendimientos 10 % más bajos', orden70='Trabajo de la Orden 30 % menor', orden50='Trabajo de la Orden a la mitad', rampa='Clientes más lentos y locales un año después',
               part75='Participación de mercado 25 % menor', regulatoria='Permisos un año más tarde', sincana='Sin comprador de caña', combinado='Precios −10 %, insumos +15 % y obra +20 %')
ADAP = {}
for i in IDS:
    fil = []; base = MET[i]
    for n_, t_ in ADAPT_N.items():
        fx = est(i, n_)
        if fx is None: continue
        ad = est(i, n_ + '_adapt'); pa = est(i, n_ + '_adapt_plan')
        x = dict(id=n_, n=t_, fijo=dict(ext=r0(fx['ext']), cumple=bool(fx['ext'] <= TOPE[i]), aporte=r0(fx['aporte']), cobertura=r4(fx['cobertura']), van_expl=r0(fx['van_explotacion']),
                                     van_econ_25=r0(fx['van_econ_25']), anio60=fx['anio60'], sost60_f=fx.get('sost60_f'), cobf_min_reg=r4(fx['cobf_min_reg']), emp=r1(fx['emp'])))
        if ad and pa:
            x['adapt'] = dict(ext=r0(ad['ext']), cumple=bool(ad['ext'] <= TOPE[i]), aporte=r0(ad['aporte']), cobertura=r4(ad['cobertura']), van_expl=r0(ad['van_explotacion']),
                              van_econ_25=r0(ad['van_econ_25']), anio60=ad['anio60'], sost60_f=ad.get('sost60_f'), cobf_min_reg=r4(ad['cobf_min_reg']), emp=r1(ad['emp']),
                              congelados=[p['anio'] for p in pa['adapt']['pasos']])
            x['efecto'] = dict(ext=r0(ad['ext'] - fx['ext']), aporte=r0(ad['aporte'] - fx['aporte']), van_expl=r0(ad['van_explotacion'] - fx['van_explotacion']),
                               van_econ_25=r0(ad['van_econ_25'] - fx['van_econ_25']), emp=r1(ad['emp'] - fx['emp']))
        fil.append(x)
    det = [x['n'] for x in fil if (x.get('adapt') or x['fijo'])['cumple'] and (x.get('adapt') or x['fijo'])['cobertura'] < 0.5]
    nocumple = [x['n'] for x in fil if not (x.get('adapt') or x['fijo'])['cumple']]
    ADAP[i] = dict(escenarios=fil, revisar=det, no_cumple=nocumple)
GATES = [
    dict(inversion='Cada sección nueva del galpón', condicion='Lotes anteriores vendidos y cobrados en los plazos previstos, margen por lote observado igual o mayor al del plan y caja con la reserva de dos meses de egresos después de pagar la obra.'),
    dict(inversion='Sección de guadua', condicion='Cálculo estructural según NEC-SE-GUADÚA firmado, cotización de la caña, prueba de preservado aprobada. Si falta una condición, la sección se hace convencional.'),
    dict(inversion='Segundo sitio de cerdos y ampliación del plantel', condicion='Permiso de Agrocalidad, plantel propio con el número de cerdas del plan y venta de cerdo y chacinados al ritmo previsto.'),
    dict(inversion='Planta de preservado de caña', condicion='Comprador profesional con compromiso escrito de volumen, precio y calidad, y plantación con cañas maduras para el volumen comprometido.'),
    dict(inversion='Local propio', condicion='Venta mensual a comercios e instituciones de la localidad que justifique el local y personal disponible.'),
    dict(inversion='Planta láctea y quesería', condicion='Vacas en ordeño del plan y permiso sanitario.'),
    dict(inversion='Cualquier ampliación', condicion='Si el efectivo externo proyectado con los precios observados supera el tope de la propuesta, la ampliación se congela un año. No hay aportes adicionales ni préstamos.'),
]

# ------------------------------------------------------------------ 6. caña
CANA = {}
for i in IDS:
    s0 = est(i, 'sincana'); sa = est(i, 'sincana_adapt'); w = W[i]
    vg = w['ventas_grupo'].get('guadua', [0] * 25); vcana = float(np.mean(vg[15:20])) if vg else 0.0
    CANA[i] = dict(venta_caña=r0(vcana), parte_aporte=r3(vcana / MET[i]['aporte']) if MET[i]['aporte'] else None, planta=RUNS[i]['plan']['fix'].get('PRES'),
                   sin_comprador=(dict(aporte=r0(s0['aporte']), cobertura=r4(s0['cobertura']), ext=r0(s0['ext']), van_expl=r0(s0['van_explotacion']), van_econ_25=r0(s0['van_econ_25'])) if s0 else None),
                   sin_comprador_adapt=(dict(aporte=r0(sa['aporte']), cobertura=r4(sa['cobertura']), ext=r0(sa['ext'])) if sa else None))
for i in IDS:
    if CANA[i]['planta'] is not None: CANA[i]['planta'] = 2027 + int(CANA[i]['planta'])
CANA_NOTA = ('No hay comprador confirmado de caña. La planilla de precios de la Orden registra la caña curada a USD 7,00; el modelo vende la preservada a USD 5,00 y la rolliza a USD 2,00. '
             'La plantación sigue: da la caña de las obras y la venta solo se compromete con un comprador profesional que firme volumen, precio y calidad.')

# ------------------------------------------------------------------ 7. aporte institucional
INST = {}
for i in IDS:
    def fila(m):
        return dict(gasto=r0(m['gasto']), aporte=r0(m['aporte']), caja=r0(m['caja']), evitado=r0(m['evitado']), transferible=r0(m['transferible']), cobertura=r4(m['cobertura']),
                    cobertura_monetaria=r4(m['cobertura_monetaria']), cobertura_transf=r4(m['cob_transf']), primer60=m['primer60'], sost60=m['sost60'], sost60_f=m['sost60_f'],
                    cob_min_reg=r4(m['cob_min_reg']), peor_anio=m['cob_peor_anio'], cobf_min_reg=r4(m['cobf_min_reg']), fondo_prov=r0(m['fondo_prov']), fondo_desde=m['fondo_desde'],
                    primer_aporte=m['primer_aporte'], anio100=m['anio100'], cob_serie=m['cob_serie'][:25], cobf_serie=m['cobf_serie'][:25], cobm_serie=m['cobm_serie'][:25])
    INST[i] = dict(v19=fila(MET[i]), v18=fila(M18[i]))

# ------------------------------------------------------------------ 8. comparación con la versión 18 (propuesta por propuesta)
EST18 = {i: {n: (jl(V18B + 'est/%s_%s.json' % (i, n)) if os.path.exists(V18B + 'est/%s_%s.json' % (i, n)) else None) for n in ('p90',)} for i in IDS}
def paso(i, nombre):
    f = V19 + 'mv/%s.json' % nombre
    return jl(f) if os.path.exists(f) else None
COMP = {}
for i in IDS:
    a, b = M18[i], MET[i]; p90a = EST18[i]['p90']; p90b = est(i, 'p90'); p90c = est(i, 'p90_adapt')
    rep = paso(i, '%s_v18rep' % RUN[i]); mix = paso(i, '%s_mix28c' % RUN[i])
    def causa(k, fmt):
        partes = []
        if rep is not None and k in rep: partes.append(('reglas corregidas (vaquillonas y pisos aprobados)', rep[k] - a[k]))
        x0 = rep if rep is not None else a
        if mix is not None and k in mix: partes.append(('galpón de guadua condicionado', mix[k] - x0[k])); x0 = mix
        partes.append(('calendario de la búsqueda local', b[k] - x0[k]))
        return '; '.join(f'{t}: {fmt(v)}' for t, v in partes if abs(v) >= (1 if fmt is not pct else 0.0005)) or 'Sin cambio'
    fu = lambda v: ('+' if v > 0 else '−') + usd(abs(v))[4:] if v else '0'
    fp = lambda v: ('+' if v > 0 else '−') + pct(abs(v))
    fn = lambda v: ('+' if v > 0 else '−') + num(abs(v), 1)
    fk = lambda v: ('+' if v > 0 else '−') + num(abs(v))
    filas = [
        ('Efectivo externo máximo', 'usd', a['ext'], b['ext'], causa('ext', fu)),
        ('Reserva bajo el tope', 'usd', TOPE[i] - a['ext'], TOPE[i] - b['ext'], 'Tope menos efectivo externo máximo'),
        ('Facturación de régimen', 'usd', a['ventas'], b['ventas'], causa('ventas', fu)),
        ('Ganancia monetaria de régimen', 'usd', a['caja'], b['caja'], causa('caja', fu)),
        ('VAN monetario de la explotación', 'usd', a['van_explotacion'], b['van_explotacion'], causa('van_explotacion', fu)),
        ('VAN económico, jornal de la Orden a USD 25', 'usd', a['van_econ_25'], b['van_econ_25'], causa('van_econ_25', fu)),
        ('VAN económico, jornal de la Orden a USD 20', 'usd', a['van_econ_20'], b['van_econ_20'], causa('van_econ_20', fu)),
        ('TIR de la explotación', 'pct', a['tir'], b['tir'], 'Sigue al VAN monetario'),
        ('Aporte institucional de régimen', 'usd', a['aporte'], b['aporte'], causa('aporte', fu)),
        ('Año desde el que se sostiene el 60 % con fondo de reposición', 'anio', a['sost60_f'], b['sost60_f'], 'Primer año desde el cual ningún año baja del 60 % con la provisión anual para reposiciones'),
        ('Peor año del régimen sin fondo', 'pct', a['cob_min_reg'], b['cob_min_reg'], 'Cobertura del año con la reposición más grande'),
        ('Empleo remunerado (puestos)', 'n1', a['emp'], b['emp'], causa('emp', fn)),
        ('Empleo agropecuario remunerado (puestos)', 'n1', a['emp_campo'], b['emp_campo'], 'Jornales contratados de campo y obra divididos por 250'),
        ('Jornales de la Orden por año', 'n0', a['jor_orden'], b['jor_orden'], causa('jor_orden', fk)),
        ('Maíz comprado por año (kg)', 'n0', a['maiz_comprado'], b['maiz_comprado'], 'Tierra apta abierta: el maíz propio tiene un techo de 12 %'),
        ('Maíz propio por año (kg)', 'n0', a['maiz_propio'], b['maiz_propio'], 'Ídem'),
        ('Vacas compradas (rodeo fundador)', 'n1', a['vacas_compradas'], b['vacas_compradas'], 'Compra única de 2027; la comparación de tamaños está en Rodeo fundador'),
        ('Cerdas compradas', 'n1', a['cerdas_compradas'], b['cerdas_compradas'], 'Núcleo de cachorras; el resto del plantel sale de retención'),
        ('Vacas obtenidas por retención (2036)', 'n1', a['vacas_propias_final'], b['vacas_propias_final'], 'La retención de 2028 de la versión 18 no cumplía la regla biológica'),
        ('Cerdas madres al final (2036)', 'n1', a['madres_final'], b['madres_final'], 'Retención del plantel'),
    ]
    v18f = jl(V18B + 'r/%s.json' % RUN[i])['L'].get('FRU', 0.0); v19f = RUNS[i]['L'].get('FRU', 0.0)
    filas.append(('Plantas de frutales compradas', 'n0', v18f * pl_ha, v19f * pl_ha, 'Primera plantación; el inventario de árboles existentes las reduce'))
    filas.append(('Material vegetal multiplicado (ha de guadua de chusquín propio)', 'n1', sum(jl(V18B + 'r/%s.json' % RUN[i])['L'].get(x, 0.0) for x in ('GUR', 'GUL', 'GUB')),
                  sum(RUNS[i]['L'].get(x, 0.0) for x in ('GUR', 'GUL', 'GUB')), 'Plantación de guadua desde matas del lugar'))
    if p90a and p90b:
        filas.append(('Efectivo externo con precios 10 % más bajos, plan fijo', 'usd', p90a['ext'], p90b['ext'], 'Mismo plan con precios de venta 10 % más bajos'))
        filas.append(('Cobertura con precios 10 % más bajos, plan fijo', 'pct', p90a['cobertura'], p90b['cobertura'], 'Ídem'))
    if p90c:
        filas.append(('Efectivo externo con precios 10 % más bajos y política adaptativa', 'usd', None, p90c['ext'], 'La versión 18 no tenía política adaptativa'))
    COMP[i] = [dict(n=n, t=t, v18=(None if x is None else (round(float(x), 4) if t == 'pct' else (round(float(x), 1) if t == 'n1' else (x if t == 'anio' else round(float(x)))))),
                    v19=(None if y is None else (round(float(y), 4) if t == 'pct' else (round(float(y), 1) if t == 'n1' else (y if t == 'anio' else round(float(y)))))),
                    dif=(None if (x is None or y is None or t == 'anio') else round(float(y) - float(x), 4 if t == 'pct' else 1)), causa=c) for n, t, x, y, c in filas]

# ------------------------------------------------------------------ 9. búsqueda: registro y límites
LSH = {}
for i in IDS:
    r = RUNS[i]; ls = r.get('ls') or []
    LSH[i] = dict(movimientos=[dict(fase=h['fase'], mov=h['mov'], ext=r0(h['ext']), van=r0(h['van']), van_econ=r0(h.get('van_econ'))) for h in ls if h.get('mov')],
                  inicio=(dict(ext=r0(ls[0]['ext']), van=r0(ls[0]['van']), van_econ=r0(ls[0].get('van_econ'))) if ls else None), reparacion=r.get('reparacion_vacas'))
BUSQ = dict(local=LSH, optimizador=MILP, estructura_n=len(FR),
            restricciones=[dict(n='Locales propios solo en años pares', antes='2028, 2030, 2032, 2034 y 2036', ahora='Cualquier año de 2028 a 2036', efecto='El optimizador monetario con la búsqueda ampliada eligió abrir el local de Jipijapa en 2031 y no mejoró la solución de la versión 18 en el tiempo dado.'),
                           dict(n='Camión propio evaluado en dos fechas', antes='Plan fijo con compra en 2027 o 2032', ahora='Variable entera por año en el optimizador', efecto='Ninguna corrida eligió camión propio: el flete contratado sale más barato con estos volúmenes.'),
                           dict(n='Búsqueda local de un año', antes='Adelantar o postergar un año cada inversión', ahora='Uno o dos años, y cada actividad completa en bloque', efecto='Se usó en las tres propuestas finales.'),
                           dict(n='Configuraciones constructivas excluidas', antes='Todo convencional', ahora='Convencional, guadua condicionada y toda de guadua', efecto='La guadua condicionada entra en las tres propuestas.'),
                           dict(n='Inversión de cada año en el primer trimestre', antes='Supuesto de la caja mensual', ahora='Se mantiene', efecto='Es prudente para el tope: adelanta los pagos. Escalonar la obra dentro del año bajaría el efectivo externo medido.')],
            limites=['El optimizador entero con el jornal de la Orden como costo no cerró la brecha en el tiempo dado. Sus soluciones son puntos de comparación, no óptimos demostrados.',
                     'La frontera estructural mantiene el calendario de cada propuesta para lo que queda: una estructura chica con su propio calendario podría mejorar algo.',
                     'La búsqueda local mueve años de inversión y actividades completas. No cambia escalas fuera de lo que define el plan de partida.',
                     'No se afirma optimalidad global.'])

# ------------------------------------------------------------------ 10. inconsistencias heredadas
SUERO_USO = {i: bool(sum(W[i]['suero16']['usado']) > 1) for i in IDS}
CERDOS = {i: max(W[i]['suero16']['cerdos']) for i in IDS}
INC = [
    dict(n='Fechas del suero en las limitaciones', donde='docs/limitaciones.md, bloque heredado de la versión 13.2: «el suero entra en la ración desde 2032 en B y C y 2038 en A»',
         hallazgo='Esas fechas son de las implementaciones de la versión 13.2. En la versión 18 ninguna propuesta usaba suero y el texto quedó.',
         resolucion=('En la versión 19 el suero entra en ' + ', '.join(i for i in IDS if SUERO_USO[i]) if any(SUERO_USO.values()) else 'En la versión 19 ninguna propuesta usa suero: con ' + ' y '.join(f'{num(CERDOS[i])} cerdos por año en {i}' for i in IDS) + ' el ahorro no cubre el manejo diario. El texto heredado queda marcado como de la versión 13.2.'),
         estado='corregida'),
    dict(n='Explicaciones de la propuesta B con guadua', donde='Limitaciones heredadas: «la implementación B queda condicionada a cotizaciones, al cálculo estructural y al inventario de caña» y la caña propia de la obra de B',
         hallazgo='Se refieren a la implementación B de la versión 13.2, que tenía galpones de guadua. En la versión 18 las tres propuestas eran convencionales.',
         resolucion='La versión 19 usa en las tres propuestas galpón de caña guadua condicionado desde 2028, con caña comprada hasta 2030 y convencional si falta una condición. Los textos describen esa estrategia y el escenario adverso sin guadua.', estado='corregida'),
    dict(n='Ficha de cerdos y chacinados con suero propio', donde='Bloque de actividades de la versión 18: dependencia «Genética inicial comprada; suero propio…»',
         hallazgo='La ficha decía suero propio y ninguna propuesta lo usaba.', resolucion='La dependencia sale de los datos: el suero figura solo si la ración lo usa.', estado='corregida'),
    dict(n='Crecimiento orgánico frente a vacas compradas', donde='Matriz de decisiones: «Reproducción propia, retención de vientres» y compra de unas 20 vacas en 2027',
         hallazgo='La compra no estaba justificada contra el crecimiento desde las dos vaquillonas de la Orden.',
         resolucion='La compra única del rodeo fundador queda justificada por su valor marginal (sección Rodeo fundador). La matriz la nombra como excepción explícita al crecimiento orgánico.', estado='corregida'),
    dict(n='Retención de vaquillonas en 2028', donde='Propuestas A y B de la versión 18, después de la búsqueda local',
         hallazgo='La búsqueda local de la versión 18 adelantó vaquillonas retenidas a 2028. La regla del modelo solo admite las dos vaquillonas de la Orden en 2027 y, desde 2030, el 16,5 % de las vacas de tres años antes. La búsqueda controlaba la regla de las cerdas y no la de las vacas.',
         resolucion='Las vaquillonas se postergan al primer año posible y la búsqueda de la versión 19 controla las reglas de vacas y de cerdas.', estado='corregida'),
    dict(n='Pisos aprobados postergados por la búsqueda local', donde='Propuestas A y B de la versión 18',
         hallazgo='La búsqueda local de la versión 18 postergó las gallinas de la casa a 2031 en B y a 2034 en A, y en A el café de 2028. Son pisos aprobados: huevos para la casa desde 2027 y café desde el principio. La búsqueda no los controlaba.',
         resolucion='Los pisos vuelven a su año y la búsqueda de la versión 19 los controla.' + (f" Con las dos correcciones, la versión 18 de A necesitaba {usd(jl(V19 + 'mv/A200_v18rep.json')['ext'])}: pasaba su tope de USD 200.000." if os.path.exists(V19 + 'mv/A200_v18rep.json') and jl(V19 + 'mv/A200_v18rep.json')['ext'] > 200000 else ''),
         estado='corregida'),
    dict(n='Equipo del galpón distinto según la estructura', donde='Referencia convencional (USD 30 por m² de equipo) y presupuesto de guadua (USD %s por m²)' % num(GUAD['equipo']['itemizado_m2'], 2),
         hallazgo='El equipo interior no depende del material de la estructura. La diferencia de %s por galpón viene de dos fuentes distintas.' % usd(GUAD['equipo']['diferencia_galpon']),
         resolucion='Las variantes constructivas mantienen cada fuente como estaba y la comparación de obra se hace con el mismo equipo. Queda la cotización del equipo como pendiente.', estado='documentada'),
    dict(n='Jornal contratado por debajo del costo formal', donde='Modelo: jornal pagado de USD 25',
         hallazgo=f"Con el salario básico de 2027 (USD 500, Decreto 538) un trabajador formal permanente cuesta unos USD {num(costo_formal(SBU[2027]), 1)} por jornada de trabajo con décimos, aporte patronal y fondo de reserva.",
         resolucion='Se mantiene el jornal de USD 25 del modelo hasta que la Orden confirme el valor. El efecto de pagar el costo formal en los puestos de campo se informa en Trabajo.', estado='pendiente de la Orden'),
]
INC_PUB = [dict(n=x['n'], donde=x['donde'], corr=x['resolucion'], estado=x['estado']) for x in INC]

# ------------------------------------------------------------------ 11. selección
SEL = []
for i in IDS:
    m = MET[i]; fx = est(i, 'p90'); ad = est(i, 'p90_adapt'); cb = est(i, 'combinado'); cba = est(i, 'combinado_adapt')
    SEL.append(dict(id=i, ext=r0(m['ext']), reserva=r0(TOPE[i] - m['ext']), van_expl=r0(m['van_explotacion']), van_econ_25=r0(m['van_econ_25']), van_econ_20=r0(m['van_econ_20']),
                    van_econ_25_res=r0(m['van_econ_25'] + m['residual_econ_25']), jeq=r1(m['jornal_equilibrio']), aporte=r0(m['aporte']), cobertura=r4(m['cobertura']),
                    sost60_f=m['sost60_f'], cobf_min_reg=r4(m['cobf_min_reg']), emp=r1(m['emp']), jor_orden=r0(m['jor_orden']), maiz_propio=r3(m['maiz_propio'] / max(1.0, m['maiz_propio'] + m['maiz_comprado'])),
                    madura=m['madura'], p90_fijo_ext=r0(fx['ext']) if fx else None, p90_fijo_cumple=bool(fx and fx['ext'] <= TOPE[i]), p90_adapt_ext=r0(ad['ext']) if ad else None,
                    p90_adapt_cob=r4(ad['cobertura']) if ad else None, comb_adapt_cumple=(bool(cba['ext'] <= TOPE[i]) if cba else None), comb_adapt_cob=r4(cba['cobertura']) if cba else None,
                    canal_local=r3(sum(v for c, v in (m.get('canal') or {}).items() if c == 'LOC') / max(1.0, sum((m.get('canal') or {}).values()))),
                    cana_parte=CANA[i]['parte_aporte']))
def marg(x, y):
    a, b = MET[x], MET[y]
    return dict(de=x, a=y, capital=r0(b['ext'] - a['ext']), van_expl=r0(b['van_explotacion'] - a['van_explotacion']), van_econ_25=r0(b['van_econ_25'] - a['van_econ_25']),
                van_econ_20=r0(b['van_econ_20'] - a['van_econ_20']), aporte=r0(b['aporte'] - a['aporte']), sost=(a['sost60_f'], b['sost60_f']),
                van_por_dolar=(round((b['van_explotacion'] - a['van_explotacion']) / (b['ext'] - a['ext']), 2) if b['ext'] - a['ext'] > 1000 else None))
MARGS = [marg('A', 'B'), marg('B', 'C')]
pos25 = [i for i in IDS if MET[i]['van_econ_25'] >= 0]; pos20 = [i for i in IDS if MET[i]['van_econ_20'] >= 0]
P = []
if not pos25:
    P.append('Ninguna propuesta tiene VAN económico positivo con el jornal de la Orden a USD 25. Ninguna se presenta como rentable económicamente con ese valor.')
P.append('Con el jornal a USD 20 el VAN económico es ' + '; '.join(f"{i}: {usd(MET[i]['van_econ_20']) if MET[i]['van_econ_20'] >= 0 else '−' + usd(-MET[i]['van_econ_20'])}" for i in IDS) + '.')
P.append('Jornal de la Orden que deja el VAN económico en cero: ' + '; '.join(f"{i}: USD {num(MET[i]['jornal_equilibrio'], 1)}" for i in IDS) + '.')
ab, bc = MARGS
P.append(f"De A a B: {usd(ab['capital'])} más de efectivo externo suman {usd(ab['van_expl'])} de VAN monetario y {usd(ab['van_econ_25']) if ab['van_econ_25'] >= 0 else '−' + usd(-ab['van_econ_25'])} de VAN económico a USD 25.")
P.append(f"De B a C: {usd(bc['capital'])} más suman {usd(bc['van_expl'])} de VAN monetario y {usd(bc['van_econ_25']) if bc['van_econ_25'] >= 0 else '−' + usd(-bc['van_econ_25'])} de VAN económico a USD 25.")
# regla de selección explícita: condiciones que se exigen y criterio de elección entre las que las cumplen
def cumple_sel(i):
    m = MET[i]; cba = est(i, 'combinado_adapt'); c_ok = (cba is None) or (cba['ext'] <= TOPE[i] + 1)
    sga = est(i, 'sin_guadua_adapt'); g_ok = (sga is None) or (sga['ext'] <= TOPE[i] + 1)
    return bool(m['ext'] <= TOPE[i] and m['sost60_f'] is not None and m['sost60_f'] <= 2037 and c_ok and g_ok)
OK_ = [i for i in IDS if cumple_sel(i)]
REGLA = 'Condiciones: efectivo externo bajo el tope, 60 % del gasto sostenido con fondo de reposición desde 2037 o antes, y dentro del tope con la política adaptativa en el escenario combinado adverso y en el escenario sin guadua. Entre las que cumplen, la de mayor VAN económico con el jornal de la Orden a USD 25; si dos quedan a menos de USD 10.000, la de menor efectivo externo.'
elegida = None
if OK_:
    best = max(OK_, key=lambda i: MET[i]['van_econ_25'])
    cerca = [i for i in OK_ if MET[best]['van_econ_25'] - MET[i]['van_econ_25'] < 10000]
    elegida = min(cerca, key=lambda i: MET[i]['ext'])
if elegida != REC: print('AVISO: la regla elige', elegida, 'y la configuración dice', REC)
P.append('Regla de selección. ' + REGLA)
P.append('Cumplen las condiciones: ' + (', '.join(OK_) if OK_ else 'ninguna') + '.' + ''.join(f" {i} no cumple: " + '; '.join(t for t, c in (('pasa el tope', MET[i]['ext'] > TOPE[i]), ('no sostiene el 60 % desde 2037', not (MET[i]['sost60_f'] and MET[i]['sost60_f'] <= 2037)), ('el escenario combinado pasa el tope aun con la política adaptativa', bool(est(i, 'combinado_adapt')) and est(i, 'combinado_adapt')['ext'] > TOPE[i]), ('sin guadua pasa el tope aun con la política adaptativa', bool(est(i, 'sin_guadua_adapt')) and est(i, 'sin_guadua_adapt')['ext'] > TOPE[i])) if c) + '.' for i in IDS if i not in OK_))
if elegida:
    otros = [i for i in IDS if i != elegida]
    P.append(f"Se recomienda la propuesta {elegida}: " + '; '.join(f"frente a {o}, {sgn(MET[elegida]['van_econ_25'] - MET[o]['van_econ_25'])} de VAN económico, {sgn(MET[elegida]['van_explotacion'] - MET[o]['van_explotacion'])} de VAN monetario y {sgn(MET[elegida]['ext'] - MET[o]['ext'])} de efectivo externo" for o in otros) + '.')
SELE = dict(criterios=SEL, marginal=MARGS, recomendada=REC, regla=REGLA, cumplen=OK_, elegida=elegida, puntos=P + CFG.get('puntos_rec', []))

# ------------------------------------------------------------------ 12. condiciones para un VAN económico positivo a USD 25
COND = {}
for i in IDS:
    m = MET[i]; pts = []
    for n_, f_ in (('p95', 0.95), ('base', 1.0), ('p105', 1.05), ('p110', 1.10)):
        x = m if n_ == 'base' else est(i, n_)
        if x: pts.append((f_, x['van_econ_25']))
    pts.sort(); cruce = None
    for (x0, a), (x1, b) in zip(pts, pts[1:]):
        if (a - 0) * (b - 0) <= 0 and a != b: cruce = round(x0 + (0 - a) * (x1 - x0) / (b - a), 3)
    COND[i] = dict(jornal=r1(m['jornal_equilibrio']), precio=cruce, residual=r0(m['van_econ_25'] + m['residual_econ_25']),
                   guadua=next((x for x in CONS.get(i, []) if x['id'].startswith('guad_')), None))

out = dict(fecha='2026-12-12', version='19', recomendada=REC, tope=TOPE, auditoria_van=AUDV, verificaciones=VERIF, chequeos=CHEQUEOS, frontera=FRONTERA, trabajo=TRAB, trabajo_nota=TRAB_NOTA,
           maiz=MAIZ, rodeo=ROD, animales=ANIM, vegetal=VEG, guadua=GUAD, construccion=CONS, galpon_anios=POC_ANIOS, adaptacion=ADAP, disparadores=GATES, cana=CANA, cana_nota=CANA_NOTA,
           institucional=INST, comparacion=COMP, busqueda=BUSQ, inconsistencias=INC, inconsistencias_publicar=INC_PUB, seleccion=SELE, condiciones=COND,
           cambio=dict(v='19', fecha='2026-12-12', t='Refinamiento económico y política adaptativa', d=CFG.get('cambio_txt', 'Auditoría del VAN económico, frontera de soluciones, galpón de guadua condicionado, fondo de reposición, política adaptativa de inversiones y corrección de la retención de vaquillonas.')))
json.dump(out, open(VB + 'web/refin19.json', 'w'), ensure_ascii=False, default=float)
print('refin19', {i: (r0(MET[i]['ext']), r0(MET[i]['van_econ_25']), MET[i]['sost60_f']) for i in IDS})
