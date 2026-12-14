# -*- coding: utf-8 -*-
"""Modelo único v5 del Plan Maestro SSEE: supuestos, simulación, optimización (MILP) y riesgo.
Una sola fuente de coeficientes para el optimizador, la simulación y la planilla."""
import numpy as np, json, copy, os
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix

NY = 25      # horizonte de evaluación (2027-2051)
ND = int(os.environ.get('SSEE_ND', 10))      # años con decisiones (2027-2036 por defecto; v12 lo extiende por variable de entorno)
HO = max(15, ND + 4)      # horizonte del optimizador
COM17 = None      # 11/12/2026: sistema comercial profesional (comercial17); None = esquema anterior
CANALES = ['PV']   # v12: canales de venta directa que dan capacidad de venta
Y0 = 2027
MES = ['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic']

# ---------------------------------------------------------------- supuestos generales
G = dict(
    tasa=0.10, jornal=20.0, pers0=15, pcrec=8, ptope=95, pres=11/12, gpp=450.0, canasta=730.0,
    sunk_pers=7, sunk_frac=1.0, obra_pers=18, obra_frac=1.0, jor_anio=250, hired_max_mes=200.0,
    coord_umbral=1750.0, coord_costo=656.0*12, estructura=900.0, imprev=0.05,
    agua_pp=0.222, pozo_m3h=3.33, pozo_horas=8.0, pozo2_m3d=20.0, alb_m3mes=977.0, arroyo_m3d=0.0, f_seco_pozo=0.7, f_seco_pozo2=0.8, f_seco_alb=0.6,
    p_maiz_v=15.0/45.36, p_maiz_c=19.5/45.36, p_N=0.59/0.46,
    prob=dict(normal=0.6, seco=0.2, nino=0.2),
)
LAND = dict(PL=1.9, LAD=4.4, BAJ=1.0, SEC=12.1)   # ha disponibles sin desmonte (cobertura nov-2026 x pendiente)
LANDN = dict(PL='Abierto plano (pendiente hasta 15 %)', LAD='Abierto en ladera (15 a 30 %)',
             BAJ='Bajo abierto (H1)', SEC='Vegetación secundaria hasta 30 % (AF y C1)')

def uni(dic=None):
    v = np.full(12, 1/12)
    return v
def prof(d):
    v = np.zeros(12)
    for k, x in d.items(): v[MES.index(k)] = x
    return v / v.sum()

# ---------------------------------------------------------------- productos
# dem: consumo por persona y año; pa: precio de compra evitada; s1: (tope, precio) venta directa local;
# s2: precio de venta sin tope (mercado profundo) o None
PROD = dict(
    huevo=dict(n='Huevos', u='cubeta', dem=212/30, pa=3.50, s1=(520, 3.30), s2=2.80),
    pollo=dict(n='Pollo en canal', u='kg', dem=20, pa=2.65, s1=(0, 0), s2=None),
    cerdo=dict(n='Cerdo en canal', u='kg', dem=8, pa=3.53, s1=(0, 0), s2=2.93),
    hort=dict(n='Hortalizas', u='kg', dem=70, pa=0.90, s1=(0, 0), s2=None),
    fruta=dict(n='Fruta', u='kg', dem=70, pa=0.80, s1=(0, 0), s2=None),
    plat=dict(n='Plátano y yuca', u='kg', dem=70, pa=0.50, s1=(0, 0), s2=None),
    arroz=dict(n='Arroz pilado', u='kg', dem=90, pa=0.70, s1=(0, 0), s2=None),
    legum=dict(n='Legumbres secas', u='kg', dem=10, pa=1.80, s1=(0, 0), s2=None),
    cafe=dict(n='Café oro', u='kg', dem=2/0.84, pa=(10.0-1.2)*0.84, s1=(0, 0), s2=220/46.0),
    cacao=dict(n='Cacao seco', u='qq', dem=0, pa=0, s1=(0, 0), s2=150.0),
    miel=dict(n='Miel', u='kg', dem=1, pa=10.0, s1=(300, 8.0), s2=4.0),
)
PK = list(PROD)

# ---------------------------------------------------------------- actividades (por unidad)
# land: clase y ha por unidad; inv/invj: inversión en USD y jornales por unidad nueva; vida: años hasta reponer (frac repo)
# cost: USD/unidad/año; jor: jornales/unidad/año; mes: perfil mensual; agua: m3 por mes seco; maiz: kg de maíz propio por unidad
# out: producto y cantidad en régimen; ramp: fracción por edad; mult: (normal, seco, niño); N: kg N recuperable; fert: kg N reemplazable
A = dict(
 MZP=dict(n='Maíz en plano', u='ha', land=('PL', 1), inv=0, invj=0, vida=99, repo=0, cost=600, jor=32,
          mes=prof(dict(ene=.25, feb=.2, mar=.1, abr=.05, may=.25, jun=.15)), agua=0, maiz=-4763, out={}, ramp=[1],
          mult=(1, .6, .85), N=0, fert=120),
 MZL=dict(n='Maíz en ladera con barreras vivas', u='ha', land=('LAD', 1), inv=60, invj=6, vida=99, repo=0, cost=600, jor=34,
          mes=prof(dict(ene=.25, feb=.2, mar=.1, abr=.05, may=.25, jun=.15)), agua=0, maiz=-4050, out={}, ramp=[1],
          mult=(1, .6, .85), N=0, fert=120),
 MZB=dict(n='Maíz en el borde del bajo', u='ha', land=('BAJ', 1), inv=0, invj=0, vida=99, repo=0, cost=600, jor=32,
          mes=prof(dict(ene=.25, feb=.2, mar=.1, abr=.05, may=.25, jun=.15)), agua=0, maiz=-4763, out={}, ramp=[1],
          mult=(1, .8, .3), N=0, fert=120),
 ARR=dict(n='Arroz de invierno en el bajo', u='ha', land=('BAJ', 1), inv=150, invj=20, vida=99, repo=0, cost=594, jor=60,
          mes=prof(dict(ene=.15, feb=.3, mar=.1, abr=.1, may=.1, jun=.25)), agua=0, maiz=0, out=dict(arroz=1984), ramp=[1],
          mult=(1, .3, 1.1), N=0, fert=80),
 PLA=dict(n='Plátano y yuca', u='ha', land=('LAD', 1), inv=900, invj=40, vida=8, repo=0.5, cost=350, jor=45,
          mes=uni(), agua=0, maiz=0, out=dict(plat=9000), ramp=[.3, 1], mult=(1, .7, .9), N=0, fert=60),
 LEG=dict(n='Fréjol de palo o maní intercalado en el maíz', u='ha', land=(None, 0), inv=0, invj=0, vida=99, repo=0, cost=120, jor=25,
          mes=prof(dict(ene=.2, feb=.1, jun=.2, jul=.3, ago=.2)), agua=0, maiz=0, out=dict(legum=600), ramp=[1],
          mult=(1, .7, .8), N=0, fert=0),
 HUE=dict(n='Huerta intensiva con riego', u='ha', land=('PL', 1), inv=12000, invj=400, vida=7, repo=0.4, cost=4000, jor=1000,
          mes=prof(dict(ene=1, feb=1, mar=1, abr=1, may=1, jun=1, jul=1, ago=1, sep=1, oct=1, nov=1, dic=.5)), agua=1000, maiz=0,
          out=dict(hort=30000), ramp=[.7, 1], mult=(1, .9, .8), N=0, fert=150),
 FRU=dict(n='Frutales (cítricos, aguacate, mango, papaya)', u='ha', land=('LAD', 1), inv=1400, invj=40, vida=25, repo=0, cost=250, jor=30,
          mes=uni(), agua=100, maiz=0, out=dict(fruta=8000), ramp=[0, .15, .4, .7, 1], mult=(1, .85, .9), N=0, fert=40),
 GAL=dict(n='Gallinas ponedoras', u='100 aves', land=('PL', 0.03), inv=2000, invj=20, vida=12, repo=0.6, cost=1477, jor=30,
          mes=uni(), agua=0.75, maiz=2400, out=dict(huevo=876), ramp=[.85, 1], mult=(1, 1, 1), N=30, fert=0),
 POL=dict(n='Pollos parrilleros', u='lote de 100 por año', land=('PL', 0.002), inv=100, invj=3, vida=12, repo=0.6, cost=237, jor=6,
          mes=prof(dict(ene=1, feb=1, mar=1, abr=1, may=1, jun=1, jul=1, ago=1, sep=1, oct=1, nov=1)), agua=0.1, maiz=294,
          out=dict(pollo=183), ramp=[1], mult=(1, 1, 1), N=4, fert=0),
 CER=dict(n='Cerdos de engorde en cama profunda', u='lote de 10 por año', land=('PL', 0.004), inv=600, invj=10, vida=12, repo=0.6, cost=1190, jor=30,
          mes=uni(), agua=1.2, maiz=1660, out=dict(cerdo=735), ramp=[1], mult=(1, 1, 1), N=12, fert=0),
 CAF=dict(n='Café bajo sombra en vegetación secundaria', u='ha', land=('SEC', 1), inv=1100, invj=85, vida=20, repo=0.6, cost=250, jor=55,
          mes=prof(dict(ene=.0375, feb=.0375, mar=.0375, abr=.0375, may=.0375, jun=.175, jul=.175, ago=.175, sep=.175, oct=.0375, nov=.0375, dic=.0375)),
          agua=0, maiz=0, out=dict(cafe=368), ramp=[0, 0, .35, .7, 1], mult=(1, .8, .75), N=0, fert=40),
 CAC=dict(n='Cacao con riego por goteo', u='ha', land=('SEC', 1), inv=2800, invj=90, vida=25, repo=0, cost=450, jor=70,
          mes=uni(), agua=650, maiz=0, out=dict(cacao=25), ramp=[0, 0, .3, .6, .85, 1], mult=(1, .9, .8), N=0, fert=60),
 MIE=dict(n='Apicultura', u='10 colmenas', land=(None, 0), inv=1300, invj=4, vida=10, repo=0.7, cost=150, jor=14,
          mes=prof(dict(ene=.05, feb=.05, mar=.05, abr=.05, may=.05, jun=.05, jul=.05, ago=.15, sep=.15, oct=.15, nov=.15, dic=.05)),
          agua=0, maiz=0, out=dict(miel=180), ramp=[.5, 1], mult=(1, .7, .6), N=0, fert=0),
)
AK = list(A)
G0 = dict(MZP=1.9, MZL=2.0, MZB=1.0, ARR=0.25, PLA=0.5, LEG=1.0, HUE=0.15, FRU=0.5, GAL=2, POL=6, CER=2, CAF=0.5, CAC=0.5, MIE=1)
UB = dict(MZP=1.9, MZL=4.4, MZB=1.0, ARR=1.0, PLA=2.0, LEG=5.0, HUE=0.6, FRU=2.5, GAL=12, POL=40, CER=30, CAF=10, CAC=6, MIE=5)
FAM = dict(MZP='GRA', MZL='GRA', MZB='GRA', LEG='GRA', ARR='ARR', PLA='PLA', HUE='HUE', FRU='FRU', GAL='GAL', POL='POL', CER='CER', CAF='CAF', CAC='CAC', MIE='MIE')
FAMK = ['GRA', 'ARR', 'PLA', 'HUE', 'FRU', 'GAL', 'POL', 'CER', 'CAF', 'CAC', 'MIE']
EXIST = ['GRA', 'PLA']
MINS = {}
PASO6 = {}   # ya se hacen hoy: no cuentan como unidad nueva

# inversiones fijas compartidas: costo, actividades que la requieren, vida
FIX = dict(
 BOD=dict(n='Bodega seca y silos metálicos', c=1800, req=['GAL', 'POL', 'CER', 'ARR'], vida=20),
 MOL=dict(n='Molino de martillos y mezcladora de balanceado', c=1500, req=['GAL', 'POL', 'CER'], vida=12),
 FAE=dict(n='Faena básica y congelador', c=1400, req=['POL', 'CER'], vida=10),
 BEN=dict(n='Despulpadora y marquesina de secado', c=1100, req=['CAF'], vida=15),
 EXT=dict(n='Extractor y equipo apícola', c=600, req=['MIE'], vida=15),
 VIV=dict(n='Vivero bajo sombra', c=800, req=['CAF', 'FRU', 'CAC'], vida=10),
 RIE=dict(n='Conducción y cabezal de riego', c=1200, req=['HUE', 'CAC'], vida=10),
)
FK = list(FIX)
WAT = dict(POZO2=dict(n='Pozo somero adicional para riego, con bomba', c=2000, m3mes=G['pozo2_m3d']*30, desde=1, vida=15),
           POZO3=dict(n='Segundo pozo somero adicional para riego', c=2000, m3mes=G['pozo2_m3d']*30, desde=3, vida=15),
           ALB=dict(n='Albarrada en la garganta del bajo (condicional)', c=5000, m3mes=G['alb_m3mes'], desde=3, vida=30))
WK = list(WAT)

# teca en linderos (plan fijo, fuera del optimizador): árboles por año de decisión
TECA = dict(arb=[0, 300, 300, 200] + [0]*6, dens=1111, ima=5.0, r1=.3, r2=.3, p10=55, p15=120, p20=250,
            plantin=0.45, jest=25, jm1=12, jm2=3, perm=100)

# Demografía del seminario por cohortes (corrección del 11/12/2026). Si G['demo'] es None se usa la serie lineal anterior.
DEMO_CENTRAL = dict(padres=4, cohortes0={2025: 8, 2026: 8}, ingreso=8, duracion=9, mes_ingreso=5, mes_vacaciones=12, tope=100, anio0=2027,
                    hipotesis='Los 16 seminaristas actuales son dos cohortes de 8 que ingresaron en 2025 y 2026. Supuesto provisional: la Orden no informó su antigüedad.')
DEMO_UNIFORME = dict(DEMO_CENTRAL, cohortes0={2018: 1, 2019: 1, 2020: 2, 2021: 2, 2022: 2, 2023: 2, 2024: 2, 2025: 2, 2026: 2},
                     hipotesis='Alternativa: los 16 seminaristas actuales repartidos en los nueve años de formación.')

def poblacion_mensual(demo, ny=None):
    """Residentes por mes desde enero del año inicial. Cada cohorte ingresa en mes_ingreso y egresa al completar
    duracion años (108 meses con nueve años). Las vacaciones no son egresos: en mes_vacaciones no hay nadie en la casa
    y ese mes no tiene gasto. Las cohortes nuevas se recortan si superarían el tope de residentes."""
    ny = NY if ny is None else ny; a0 = demo['anio0']; nm = 12*ny; mi = demo['mes_ingreso'] - 1
    coh = dict(demo['cohortes0'])                                   # año de ingreso -> personas
    sem = np.zeros(nm); ing = np.zeros(nm); egr = np.zeros(nm)
    for y in range(ny):
        anio = a0 + y
        # egresa la cohorte que completa la formación este año; ingresa la nueva en el mismo mes
        out = coh.get(anio - demo['duracion'], 0.0)
        activos = sum(v for k, v in coh.items() if anio - demo['duracion'] < k < anio)
        nuevo = min(demo['ingreso'], max(0.0, demo['tope'] - demo['padres'] - activos))
        coh[anio] = nuevo
        for m in range(12):
            k = 12*y + m
            if m < mi: sem[k] = sum(v for kk, v in coh.items() if anio - demo['duracion'] <= kk < anio)
            else: sem[k] = sum(v for kk, v in coh.items() if anio - demo['duracion'] < kk <= anio)
        ing[12*y + mi] = nuevo; egr[12*y + mi] = out
    res = sem + demo['padres']
    pres = np.array([0.0 if (k % 12) == demo['mes_vacaciones'] - 1 else 1.0 for k in range(nm)])
    return dict(seminaristas=sem, padres=np.full(nm, float(demo['padres'])), residentes=res, presentes=res*pres, ingresos=ing, egresos=egr, cohortes=coh)

def personas(g=1.0, tope=None):
    """Residentes equivalentes de cada año: promedio de los meses con la casa ocupada. El gasto anual es
    personas × gasto mensual × 12 × pres, con pres = 11/12: la reducción por vacaciones se aplica una sola vez."""
    demo = G.get('demo')
    if demo:
        pm = poblacion_mensual(demo)
        meses = [m for m in range(12) if m != demo['mes_vacaciones'] - 1]
        return np.array([pm['residentes'][12*y + np.array(meses)].mean() for y in range(NY)])
    tope = G['ptope'] if tope is None else tope
    return np.array([min(G['pers0'] + G['pcrec']*g*(y+1), tope) for y in range(NY)])

def agua_prod(pers_y, seco=False):
    """Agua disponible para producción en un mes seco (m3/mes): capacidad del pozo actual y de los pozos que la comunidad
    necesita de todos modos (dimensionados para año seco), menos el consumo de la comunidad."""
    com = G['agua_pp']*pers_y*30
    p1s = G['pozo_m3h']*G['pozo_horas']*30*G['f_seco_pozo']; p2s = G['pozo2_m3d']*30*G['f_seco_pozo2']
    nb = int(np.ceil(max(0.0, com - p1s)/p2s - 1e-9))
    if seco: return p1s + nb*p2s - com, nb
    return G['pozo_m3h']*G['pozo_horas']*30 + nb*G['pozo2_m3d']*30 - com, nb

IND_ESP = {'QUE', 'CHP', 'CHL', 'CHC', 'CHA', 'MAN', 'PRE'}
def cap_hundido(f=1.0):
    """Jornales por mes del personal de la Orden sin costo adicional: parquización a tiempo completo y obra eventual."""
    return (G['sunk_pers']*G['sunk_frac'] + G['obra_pers']*G['obra_frac']) * G['jor_anio'] / 12.0 * f

def emult(a, esc):
    m = A[a]['mult']
    if esc == 'normal': return m[0]
    if esc == 'seco': return m[1]
    if esc == 'nino': return m[2]
    p = G['prob']; return p['normal']*m[0] + p['seco']*m[1] + p['nino']*m[2]

def medio27(plan):
    """2027: una actividad que depende de una obra del segundo semestre (por ejemplo, el queso y la planta láctea) produce medio año."""
    med = set()
    if G.get('calendario27', True):
        for k_, yy_ in plan.get('fix', {}).items():
            if yy_ == 0 and k_ in FIX and k_ not in Q1_27 and k_ not in Q2_27: med.update(FIX[k_].get('req', []))
    return med

def secciones_poc(bp):
    """Galpón avícola construido por secciones enteras de 12 x 30 m (auditoría de cierre). Devuelve los incrementos de
    superficie construida expresados en lotes equivalentes: el modelo dimensiona por lote, la obra se hace por sección."""
    ps = G.get('poc_sec'); bp = np.array(bp, float)
    if not ps: return bp
    L_ = np.cumsum(bp); m2 = ps['m2_lote']; sec = ps['m2_sec']
    S_ = np.where(L_ > 1e-9, np.minimum(np.ceil(L_*m2/sec - 1e-6)*sec, max(ps['m2_max'], L_.max()*m2)), 0.0)/m2
    return np.diff(np.concatenate([[0.0], S_]))

def ramp(a, age):
    r = A[a]['ramp']; return r[min(age, len(r)-1)] if age >= 0 else 0.0

# ---------------------------------------------------------------- simulación
def simular(plan, esc='esperado', pers=None, pm=None, ym=None, tipos=None, costo_m=1.0, sunk_frac=None, detalle=False):
    """plan: dict(b={a: [ND]}, fix={k: año o None}, wat={k: año o None}, teca=True).
    esc: 'normal' | 'seco' | 'nino' | 'esperado'. tipos: lista NY de tipos de año (Monte Carlo).
    pm: multiplicadores de precio por producto [NY]; ym: multiplicadores de rinde por actividad [NY]."""
    pers = personas() if pers is None else pers
    pe = pers * G['pres']
    sunk_cap = cap_hundido(1.0 if sunk_frac is None else sunk_frac)
    cap_parq = G['sunk_pers'] * G['sunk_frac'] * G['jor_anio'] / 12.0
    b = {a: np.array(list(plan['b'].get(a, [0]*ND)) + [0]*(NY-ND), float) for a in AK}
    L = {a: np.cumsum(b[a]) for a in AK}
    R = {k: np.zeros(NY) for k in ['ventas', 'evitado', 'costos', 'mo_contratada', 'estructura', 'coord', 'inversion', 'reposicion',
                                   'jornales', 'jor_hundidos', 'jor_contratados', 'maiz_prod', 'maiz_uso', 'maiz_vend', 'maiz_comp',
                                   'agua_dem', 'agua_disp', 'credito_N', 'teca', 'patrimonio', 'madera', 'jor_obra', 'cana_obra', 'cana_comprada', 'cana_cosecha']}
    prod = {p: np.zeros(NY) for p in PK}; auto = {p: np.zeros(NY) for p in PK}; v1 = {p: np.zeros(NY) for p in PK}; v2 = {p: np.zeros(NY) for p in PK}
    desp = {p: np.zeros(NY) for p in PK}
    # v13.2 con destinos (11/12/2026): merma comercial, uso interno y ajustes de transformación por producto
    D14 = G.get('destino14')
    mer = {p: np.zeros(NY) for p in PK}; usoi = {p: np.zeros(NY) for p in PK}
    d14 = dict(que_L=np.zeros(NY), que_queso=np.zeros(NY), que_cost=np.zeros(NY), que_jor=np.zeros(NY), que_agua=np.zeros(NY),
               red={p: np.zeros(NY) for p in PK}, dev={p: np.zeros(NY) for p in PK}, red_cost={}, red_jor={},
               acond={p: np.zeros(NY) for p in PK})
    jm = np.zeros((NY, 12)); jm_esp = np.zeros((NY, 12))
    med27 = medio27(plan)
    AG16 = G.get('agro16'); S16 = G.get('suero16'); s16_desde = [None]
    ag16 = {p: dict(casa=np.zeros((NY, 12)), venta=np.zeros((NY, 12)), perdida=np.zeros((NY, 12)), dem=np.zeros((NY, 12))) for p in PK if PROD[p].get('cosecha') is not None}
    s16 = dict(leche=np.zeros(NY), queso_kg=np.zeros(NY), generado=np.zeros(NY), perdida=np.zeros(NY), disponible=np.zeros(NY), usado=np.zeros(NY),
               no_usado=np.zeros(NY), mes=np.zeros((NY, 12)), disp_mes=np.zeros((NY, 12)), uso={}, dmaiz=np.zeros(NY), dresto=np.zeros(NY), ahorro=np.zeros(NY), costo=np.zeros(NY),
               jornales=np.zeros(NY), inversion=np.zeros(NY), cerdos=np.zeros(NY), dias=np.zeros(NY))
    ps_ = G.get('poc_sec'); bsec = secciones_poc(b['POC']) if (ps_ and 'POC' in b) else None
    CM = COM17
    if CM:
        import comercial17 as _c17
        cst = _c17.Estado(); com = [None]*NY; ingp = {p: np.zeros(NY) for p in PK}
        if plan.get('com'):                                   # v18: estructura comercial decidida en la optimización integrada
            import com18 as _c18
            _c17.P['estructura'] = dict(locales=dict(plan['com']['locales']), camiones=list(plan['com']['camiones']), flete_todos=_c18.P18['flete_todos'],
                                        umbral_responsable=_c18.P18['umbral_responsable'], horas_paradas=_c18.P18['horas_paradas'], srv_fijo=plan['com'].get('srv_fijo'))
        else: _c17.P['estructura'] = None
        for k_ in ('com_costo', 'com_personal', 'com_fte', 'ctc', 'com_inv', 'com_repo', 'cxc'): R[k_] = np.zeros(NY)
    for y in range(NY):
        t = esc if tipos is None else tipos[y]
        mp = (lambda p: 1.0) if pm is None else (lambda p: pm[p][y])
        maizp = 0.0; maizu = 0.0; Nsup = 0.0; Nneed = 0.0; cost = 0.0; agua = 0.0; qact = {}
        for a in AK:
            d = A[a]; lv = L[a][y]
            if lv <= 0 and b[a][y] <= 0: continue
            mu = emult(a, t) * (1.0 if ym is None else ym[a][y])
            # producción por cohortes
            q = sum(b[a][c] * ramp(a, y-c) * (0.5 if (y == 0 and c == 0 and a in med27) else 1.0) for c in range(y+1)) * mu
            qact[a] = q
            if 'ramp_out' in d:                          # 11/12/2026: frutales con curva de producción propia de cada especie
                for p, k in d['out'].items():
                    rp = d['ramp_out'].get(p)
                    qp = q if rp is None else sum(b[a][c] * rp[min(y-c, len(rp)-1)] for c in range(y+1)) * mu
                    prod[p][y] += qp * k
            else:
                for p, k in d['out'].items(): prod[p][y] += q * k
            if d['maiz'] < 0: maizp += q * (-d['maiz'])
            else: maizu += lv * d['maiz']
            cost += lv * d['cost'] * costo_m
            pm_ = G.get('poc_mixto') if a in ('POC', 'POB') else None          # v19: galpón convencional hasta un año y de guadua desde ese año
            inv_y = d['inv'] + (pm_['dinv'] if (pm_ and y >= pm_['desde']) else 0.0); invj_y = pm_['invj'] if (pm_ and y >= pm_['desde']) else d['invj']
            jm[y] += lv * d['jor'] * d['mes'] + b[a][y] * invj_y / 12.0
            if a in IND_ESP: jm_esp[y] += lv * d['jor'] * d['mes']   # 13/12 (iteración 25): jornales de transformación, que piden oficio
            agua += lv * d['agua']
            Nsup += lv * d['N']; Nneed += lv * d['fert']
            R['inversion'][y] += b[a][y] * inv_y
            if a == 'POC' and bsec is not None:          # obra por secciones enteras: se adelanta la parte de sección que el lote todavía no usa
                R['inversion'][y] += (bsec[y] - b[a][y]) * ps_['m2_lote'] * ps_['cg']; jm[y] += (bsec[y] - b[a][y]) * ps_['m2_lote'] * ps_['jor_m2'] / 12.0
            # reposición al fin de la vida útil
            for c in range(y+1):
                age = y - c
                if age > 0 and d['vida'] < 99 and age % d['vida'] == 0:
                    R['reposicion'][y] += b[a][c] * (d['inv'] + (pm_['dinv'] if (pm_ and c >= pm_['desde']) else 0.0)) * d['repo']
                    if a == 'POC' and bsec is not None: R['reposicion'][y] += (bsec[c] - b[a][c]) * ps_['m2_lote'] * ps_['cg'] * d['repo']
        for k in FK:
            yk = plan['fix'].get(k)
            if yk is not None:
                if y == yk: R['inversion'][y] += FIX[k]['c']
                elif y > yk and (y-yk) % FIX[k]['vida'] == 0: R['reposicion'][y] += FIX[k]['c'] * 0.7
        wdisp = agua_prod(pers[y], t == 'seco')[0] + G['arroyo_m3d']*30
        for k in WK:
            yk = plan['wat'].get(k)
            if yk is not None:
                if y == yk: R['inversion'][y] += WAT[k]['c']
                elif y > yk and (y-yk) % WAT[k]['vida'] == 0: R['reposicion'][y] += WAT[k]['c'] * 0.5
                if y >= yk: wdisp += WAT[k]['m3mes'] * ((G['f_seco_alb'] if k == 'ALB' else G['f_seco_pozo2']) if t == 'seco' else 1.0)
        if y == 1 and plan.get('desmonte'): R['inversion'][y] += plan['desmonte'] * 35 * G['jornal']
        ex = plan.get('extra')
        if ex:
            R['inversion'][y] += ex['inv'][y] if y < len(ex['inv']) else 0.0
            wdisp += ex.get('agua', 0.0) if y >= ex.get('agua_desde', 0) else 0.0
        R['agua_dem'][y] = agua; R['agua_disp'][y] = wdisp
        # v13.2: caña propia usada en la obra de galpones de guadua. Desde la primera cosecha de la plantación
        # (G['cana_desde']) la caña de cada sección nueva, y la de cada reposición, sale de la producción propia y no se vende.
        # Primero se descuenta de la caña rolliza; si no alcanza, de la preservada; el faltante se compra.
        R['cana_cosecha'][y] = prod['cana'][y] + prod['canap'][y]          # cosecha de la plantación (la preservada sale 1 a 1 de la rolliza)
        kc = G.get('canas_lote', 0.0); pmc_ = G.get('poc_mixto'); previa_ = G.get('cana_previa_comprada', False) or pmc_ is not None
        if kc > 0 or pmc_:
            uso = 0.0; compra_previa = 0.0
            kcc = lambda c: (pmc_['kc'] if c >= pmc_['desde'] else 0.0) if pmc_ else kc
            for a_ in ('POC', 'POB'):
                if a_ not in b: continue
                bb = bsec if (a_ == 'POC' and bsec is not None) else b[a_]          # la caña se usa por sección construida
                if y >= G.get('cana_desde', 4): uso += kcc(y) * bb[y]
                elif previa_: compra_previa += kcc(y) * bb[y]                      # v19: antes de la primera cosecha propia la caña se compra
                for c in range(y):
                    age = y - c
                    if A[a_]['vida'] < 99 and age % A[a_]['vida'] == 0: uso += kcc(c) * bb[c] * A[a_]['repo']
            R['cana_obra'][y] = uso + compra_previa
            t_ = min(uso, max(prod['cana'][y], 0.0)); prod['cana'][y] -= t_; falta = uso - t_ + compra_previa
            t_ = min(falta, max(prod['canap'][y], 0.0)); prod['canap'][y] -= t_; falta -= t_
            R['cana_comprada'][y] = falta; cost += falta * G.get('p_cana_compra', 3.5)
        chan = sum(sum(b[ch][c] * ramp(ch, y-c) for c in range(y+1)) for ch in CANALES if ch in b)
        if D14:
            # (1) chacinados y maní procesado: la planta transforma solo lo que tiene destino (consumo de la casa y pedidos).
            # La materia prima que no se transforma vuelve a su producto (cerdo en canal, maní en cáscara) con su propio destino.
            for p_, a_, src in D14['procesos']:
                if a_ not in A or prod[p_][y] <= 1e-9 or PROD[p_]['s2'] is not None: continue
                pr = PROD[p_]
                if CM: capx = pr['dem'] * pe[y] + _c17.cap_total(cst, PROD, CM['M'], CM['pc'], p_, y)
                else: capx = pr['dem'] * pe[y] + pr['s1'][0] + pr.get('q', 0.0) * chan
                ex = prod[p_][y] - capx
                if ex > 1e-9:
                    u = ex / A[a_]['out'][p_]; dv = u * (-A[a_]['out'][src])
                    prod[p_][y] -= ex; prod[src][y] += dv; d14['red'][p_][y] += ex; d14['dev'][src][y] += dv
                    cost -= u * A[a_]['cost'] * costo_m; jm[y] -= u * A[a_]['jor'] * A[a_]['mes']
                    d14['red_cost'].setdefault(a_, np.zeros(NY))[y] -= u * A[a_]['cost'] * costo_m
                    d14['red_jor'].setdefault(a_, np.zeros(NY))[y] -= u * A[a_]['jor']
            # (2) leche que sobra después del consumo de la casa: queso adicional en la planta láctea, hasta la holgura operativa
            # de su volumen nominal del año. En 2027 la planta trabaja solo el segundo semestre y no recibe leche del primero.
            if 'QUE' in A and L['QUE'][y] > 0 and not (y == 0 and 'QUE' in med27):
                sob = prod['leche'][y] - PROD['leche']['dem'] * pe[y]
                if sob > 1e-9:
                    kq = -A['QUE']['out']['leche']; ex = min(sob, D14['holgura_que'] * L['QUE'][y] * kq); u = ex / kq
                    prod['leche'][y] -= ex; prod['queso'][y] += u * A['QUE']['out']['queso']
                    cost += u * A['QUE']['cost'] * costo_m; jm[y] += u * A['QUE']['jor'] * A['QUE']['mes']; R['agua_dem'][y] += u * A['QUE'].get('agua', 0.0)
                    d14['que_L'][y] = ex; d14['que_queso'][y] = u * A['QUE']['out']['queso']; d14['que_cost'][y] = u * A['QUE']['cost'] * costo_m
                    d14['que_jor'][y] = u * A['QUE']['jor']; d14['que_agua'][y] = u * A['QUE'].get('agua', 0.0)
        if S16 and 'QUE' in qact:
            # 11/12/2026: suero de la quesería propia en las dietas porcinas. Se calcula sobre la leche que entra a la quesería
            # (no sobre toda la leche) y se asigna mes a mes a las categorías donde ahorra más, sin superar el suero de ese mes.
            import suero16 as _s16
            lp_ = qact['QUE'] * (-A['QUE']['out']['leche']) + d14['que_L'][y]
            qk_ = (qact['QUE'] * A['QUE']['out']['queso'] + d14['que_queso'][y]) / 2.20462
            gen_ = max(lp_ - qk_, 0.0); per_ = gen_ * _s16.LOG['perdida']; disp_ = gen_ - per_
            vac_ = (G['demo']['mes_vacaciones'] if G.get('demo') else 12)
            casa_ = PROD['leche']['dem'] * pe[y] / 11.0 * np.array([0.0 if m == vac_ - 1 else 1.0 for m in range(12)])
            meses_ = np.ones(12) if not (y == 0 and 'QUE' in med27) else np.array([0.0] * 6 + [1.0] * 6)
            bruta_ = prod['leche'][y] + lp_                     # leche ordeñada: la que queda más la que entró a la quesería
            base_ = np.maximum(_s16.LECHE_MES * bruta_ / 12.0 - casa_, 0.0) * meses_
            sm_ = disp_ * base_ / base_.sum() if base_.sum() > 0 else np.zeros(12)
            cerdos_ = sum(L[a_][y] for a_ in ('CEC', 'CEK') if a_ in L) * 10.0
            s16['disp_mes'][y] = sm_; s16['leche'][y] = lp_; s16['queso_kg'][y] = qk_; s16['generado'][y] = gen_; s16['perdida'][y] = per_; s16['disponible'][y] = disp_; s16['cerdos'][y] = cerdos_
            if disp_ > 1e-6 and cerdos_ > 0:
                asg_ = _s16.asignar(sm_, cerdos_, S16['curvas'], S16['f'])
                dias_ = float((asg_['usado'] > 1e-9).sum()) * 30.4
                fijo_ = dias_ * (_s16.LOG['usd_dia'] + _s16.LOG['km_dia'] * S16['usd_km']); jor_ = dias_ * _s16.LOG['jor_dia']
                if asg_['ahorro'].sum() * costo_m - fijo_ * costo_m - jor_ * G['jornal'] > 0:    # se usa solo si el ahorro cubre el manejo con el trabajo pagado
                    maizu -= asg_['dmaiz'].sum() * 1.0; cost -= asg_['dresto'].sum() * costo_m; cost += fijo_ * costo_m
                    jm[y] += jor_ * (asg_['usado'] > 1e-9) / max((asg_['usado'] > 1e-9).sum(), 1)
                    if s16_desde[0] is None: s16_desde[0] = y
                    if (y - s16_desde[0]) % _s16.LOG['vida'] == 0:
                        iv_ = sum(_s16.LOG['inv'].values()); R['inversion'][y] += iv_; s16['inversion'][y] = iv_
                    s16['usado'][y] = asg_['usado'].sum(); s16['no_usado'][y] = asg_['no_usado'].sum(); s16['mes'][y] = asg_['usado']
                    for c_, v_ in asg_['uso'].items(): s16['uso'].setdefault(c_, np.zeros((NY, 12)))[y] = v_
                    s16['dmaiz'][y] = asg_['dmaiz'].sum(); s16['dresto'][y] = asg_['dresto'].sum(); s16['ahorro'][y] = asg_['ahorro'].sum() * costo_m
                    s16['costo'][y] = fijo_ * costo_m; s16['jornales'][y] = jor_; s16['dias'][y] = dias_
                else: s16['no_usado'][y] = disp_
            else: s16['no_usado'][y] = disp_
        # destino de la producción
        if CM:
            rest_ = {}
            for p in PK:
                pr = PROD[p]; dmd = pr['dem'] * pe[y]
                if AG16 and pr.get('cosecha') is not None:
                    import agro16 as _a16
                    am_, pm_, vm_, dm_ = _a16.mensual(prod[p][y], pr, pe[y], AG16['vac'], AG16['perdida_alm'])
                    auto[p][y] = am_.sum(); mer[p][y] += pm_.sum(); rest_[p] = vm_.sum()
                    ag16[p]['casa'][y] = am_; ag16[p]['venta'][y] = vm_; ag16[p]['perdida'][y] = pm_; ag16[p]['dem'][y] = dm_
                else:
                    auto[p][y] = min(prod[p][y], dmd); rest_[p] = max(prod[p][y] - auto[p][y], 0.0)
                R['evitado'][y] += auto[p][y] * pr['pa'] * mp(p)
            fy_ = CM.get('fy27', 5.0/12.0) if y == 0 else 1.0
            o_ = _c17.resolver(y, {p: rest_[p] for p in rest_ if rest_[p] > 1e-6 and p in CM['M']}, cst, PROD, CM['M'], CM['pc'], fy=fy_)
            com[y] = o_
            for p in PK:
                sv_ = sum(q_ for k_, q_ in o_['x'].items() if k_[0] == p); mm_ = o_['merma'].get(p, 0.0)
                v1[p][y] = sv_; mer[p][y] += mm_; ingp[p][y] = o_['ing'].get(p, 0.0) * mp(p)
                left_ = max(rest_.get(p, 0.0) - sv_ - mm_, 0.0)
                if D14 and p in D14['uso_interno']: usoi[p][y] = left_
                else: desp[p][y] = left_
                if D14 and D14['acond'].get(p):
                    ca = (sv_ + mm_) * D14['acond'][p] * costo_m; cost += ca; d14['acond'][p][y] = ca
                R['ventas'][y] += ingp[p][y]
            cc_ = sum(o_['costos'].values()); cost += cc_ * costo_m; R['com_costo'][y] = cc_ * costo_m
            R['com_inv'][y] = sum(o_['inversion'].values()); R['com_repo'][y] = sum(o_['reposicion'].values())
            R['inversion'][y] += R['com_inv'][y]; R['reposicion'][y] += R['com_repo'][y]
            R['ctc'][y] = o_['d_cxc'] + o_['d_stock']; R['cxc'][y] = o_['cxc']
        for p in (PK if not CM else []):
            pr = PROD[p]; dmd = pr['dem'] * pe[y]
            if AG16 and pr.get('cosecha') is not None:   # 11/12/2026: hortalizas y frutas por especie, con consumo de la casa mes a mes
                import agro16 as _a16
                am_, pm_, vm_, dm_ = _a16.mensual(prod[p][y], pr, pe[y], AG16['vac'], AG16['perdida_alm'])
                auto[p][y] = am_.sum(); mer[p][y] += pm_.sum(); rest = vm_.sum()
                ag16[p]['casa'][y] = am_; ag16[p]['venta'][y] = vm_; ag16[p]['perdida'][y] = pm_; ag16[p]['dem'][y] = dm_
            else:
                auto[p][y] = min(prod[p][y], dmd); rest = prod[p][y] - auto[p][y]
            capd = pr['s1'][0] + pr.get('q', 0.0) * chan
            m_ = D14['merma'].get(p, 0.0) if D14 else 0.0
            if m_ > 0:                                    # merma comercial: se pierde una parte de lo que sale a la venta
                env = min(rest, capd / (1.0 - m_)); v1[p][y] = env * (1.0 - m_); mer[p][y] += env * m_; rest -= env
            else:
                v1[p][y] = min(rest, capd); rest -= v1[p][y]
            if pr['s2'] is not None: v2[p][y] = rest
            elif D14 and p in D14['uso_interno']: usoi[p][y] = rest
            else: desp[p][y] = rest
            if D14 and D14['acond'].get(p):                # acondicionamiento de lo que sale a la venta (bolsa, lavado y clasificación)
                ca = (v1[p][y] + v2[p][y] + (env * m_ if m_ > 0 else 0.0)) * D14['acond'][p] * costo_m; cost += ca; d14['acond'][p][y] = ca
            R['evitado'][y] += auto[p][y] * pr['pa'] * mp(p)
            R['ventas'][y] += v1[p][y] * pr['s1'][1] * mp(p) + v2[p][y] * (pr['s2'] or 0) * mp(p)
        # maíz
        R['maiz_prod'][y] = maizp; R['maiz_uso'][y] = maizu
        bal = maizp - maizu
        mpz = 1.0 if pm is None else pm['maiz'][y]
        if bal >= 0: R['maiz_vend'][y] = bal; R['ventas'][y] += bal * G['p_maiz_v'] * mpz
        else: R['maiz_comp'][y] = -bal; cost += -bal * G['p_maiz_c'] * mpz
        cred = min(Nsup, Nneed) * G['p_N']; R['credito_N'][y] = cred
        # trabajo
        tot = jm[y]
        # 13/12 (iteración 25): disponibilidad de la Orden por año (personas equivalentes permanentes) y oficios de transformación contratados
        if G.get('orden_y') is not None:
            oy_ = G['orden_y']; py_ = oy_[min(y, len(oy_) - 1)]
            capy_ = py_ * G['jor_anio'] / 12.0; parq_y = min(py_, G['sunk_pers']) * G['jor_anio'] / 12.0
        else:
            capy_ = sunk_cap; parq_y = cap_parq
        if G.get('esp_contr'): s = np.minimum(np.maximum(0.0, tot - jm_esp[y]), capy_)
        else: s = np.minimum(tot, capy_)
        h = tot - s
        R['jornales'][y] = tot.sum(); R['jor_hundidos'][y] = s.sum(); R['jor_contratados'][y] = h.sum()
        R['jor_obra'][y] = np.maximum(0.0, s - parq_y).sum(); R.setdefault('jor_esp', np.zeros(NY))[y] = jm_esp[y].sum(); R.setdefault('h_pico', np.zeros(NY))[y] = h.max()
        R['mo_contratada'][y] = h.sum() * G['jornal']
        R['coord'][y] = (G['coord_costo'] if tot.sum() > G['coord_umbral'] else 0.0) + G.get('adm_jornal', 0.0) * max(0.0, G.get('adm_fijo', 0.0) + G.get('adm_frac', 0.0)*tot.sum() - G.get('adm_orden', 0.0))
        R['estructura'][y] = G['estructura'] if tot.sum() > 0 else 0.0
        R['costos'][y] = cost * (1 + G['imprev']) - cred
        if CM:
            cp_ = sum(com[y]['costo_personal'].values()); R['com_personal'][y] = cp_; R['mo_contratada'][y] += cp_
            R['com_fte'][y] = com[y]['fte'] * (fy_ if y == 0 else 1.0)
            R['jornales'][y] += R['com_fte'][y] * 250.0; R['jor_contratados'][y] += R['com_fte'][y] * 250.0
    # teca en linderos
    if plan.get('teca', True):
        T = TECA
        for c, n in enumerate(T['arb']):
            if n <= 0: continue
            ha = n / T['dens']
            for y in range(c, NY):
                age = y - c
                if age == 0: fl = -(n*1.1*T['plantin']) ; jr = T['jest']*ha
                elif age <= 4: fl = 0; jr = T['jm1']*ha
                elif age <= 20: fl = 0; jr = T['jm2']*ha
                else: fl = 0; jr = 0
                vol = T['ima']*age if age <= 10 else (T['ima']*10*(1-T['r1']) + T['ima']*(age-10) if age <= 15 else
                      ((T['ima']*10*(1-T['r1']) + T['ima']*5)*(1-T['r2']) + T['ima']*(age-15) if age <= 20 else 0))
                ing = 0
                if age == 10: ing = T['ima']*10*T['r1']*T['p10']*ha - T['perm']
                if age == 15: ing = (T['ima']*10*(1-T['r1']) + T['ima']*5)*T['r2']*T['p15']*ha - T['perm']
                if age == 20: ing = ((T['ima']*10*(1-T['r1']) + T['ima']*5)*(1-T['r2']) + T['ima']*5)*T['p20']*ha - T['perm']
                if fl < 0: R['inversion'][y] += -fl
                R['teca'][y] += ing
                R['jornales'][y] += jr; R['jor_contratados'][y] += jr; R['mo_contratada'][y] += jr*G['jornal']
                pr_ = T['p10'] if age < 13 else (T['p15'] if age < 18 else T['p20'])
                R['madera'][y] += (vol if age < 20 else 0) * ha * pr_ * (0 if age < 6 else 1)
    R['ventas'] = R['ventas'] + np.maximum(R['teca'], 0)
    eg = R['costos'] + R['mo_contratada'] + R['estructura'] + R['coord'] + R['inversion'] + R['reposicion']
    if CM: eg = eg + R['ctc']
    R['caja_unidad'] = R['ventas'] - eg
    R['aporte'] = R['caja_unidad'] + R['evitado']
    R['economico'] = R['aporte'] - R['jor_hundidos'] * G['jornal']
    R['operativo'] = R['ventas'] + R['evitado'] - R['costos'] - R['mo_contratada'] - R['estructura'] - R['coord']
    R['gasto_com'] = pers * G['gpp'] * 12 * G['pres']
    R['cobertura'] = R['aporte'] / R['gasto_com']
    R['cob_alim'] = R['evitado'] / (pe * G['canasta'])
    R['acum_aporte'] = np.cumsum(R['aporte']); R['acum_unidad'] = np.cumsum(R['caja_unidad'])
    # patrimonio: inversiones netas de depreciación lineal a 12 años + madera en pie (valor en pie, no es caja)
    inv_tot = R['inversion'] + R['reposicion']; pat = np.zeros(NY)
    for y in range(NY):
        pat[y] = sum(inv_tot[c] * max(0.0, 1 - (y-c)/12.0) for c in range(y+1)) + R['madera'][y]
    R['patrimonio'] = pat
    df = 1 / (1 + G['tasa']) ** np.arange(1, NY+1)
    K = dict(
        van_aporte=float((R['aporte']*df).sum()), van_unidad=float((R['caja_unidad']*df).sum()), van_econ=float((R['economico']*df).sum()),
        van_aporte10=float((R['aporte'][:10]*df[:10]).sum()), van_unidad10=float((R['caja_unidad'][:10]*df[:10]).sum()), van_econ10=float((R['economico'][:10]*df[:10]).sum()),
        inv_inicial=float(R['inversion'][0]), inv_2a=float(R['inversion'][:2].sum()), inv_10a=float((R['inversion'][:10]+R['reposicion'][:10]).sum()),
        max_capital=float(-min(0.0, R['acum_aporte'].min())), max_capital_unidad=float(-min(0.0, R['acum_unidad'].min())),
        anio_caja_pos=int(next((y for y in range(NY) if R['aporte'][y] > 0), -1) + 1),
        anio_recupero=int(next((y for y in range(NY) if R['acum_aporte'][y] > 0), -1) + 1),
        anio_unidad_pos=int(next((y for y in range(NY) if R['caja_unidad'][y] > 0 and y > 0), -1) + 1),
        operativo5=float(R['operativo'][4]), operativo10=float(R['operativo'][9]),
        aporte5=float(R['aporte'][4]), aporte10=float(R['aporte'][9]), ventas5=float(R['ventas'][4]), ventas10=float(R['ventas'][9]),
        evitado5=float(R['evitado'][4]), evitado10=float(R['evitado'][9]),
        cobertura5=float(R['cobertura'][4]), cobertura10=float(R['cobertura'][9]), cob_alim5=float(R['cob_alim'][4]), cob_alim10=float(R['cob_alim'][9]),
        puestos5=float(R['jornales'][4]/G['jor_anio']), puestos10=float(R['jornales'][9]/G['jor_anio']),
        jor_contr5=float(R['jor_contratados'][4]), jor_contr10=float(R['jor_contratados'][9]), jor_obra10=float(R['jor_obra'][9]), jor_obra_max=float(R['jor_obra'].max()), coord10=float(R['coord'][9]),
        patrimonio10=float(R['patrimonio'][9]), patrimonio20=float(R['patrimonio'][19]),
        agua_ok=bool(np.all(R['agua_dem'] <= R['agua_disp'] + 1e-6)),
        n_act=int(len(set(FAM[a] for a in AK if L[a][-1] > 1e-6))),
    )
    if detalle:
        out_ = dict(R=R, K=K, L=L, prod=prod, auto=auto, v1=v1, v2=v2, desp=desp, jm=jm, jm_esp=jm_esp, pers=pers, mer=mer, uso=usoi, d14=d14, ag16=ag16, s16=s16)
        if CM: out_.update(ing=ingp, com=com, com_estado=cst)
        return out_
    return K

# ---------------------------------------------------------------- optimizador
class LP:
    def __init__(s): s.n = 0; s.lb = []; s.ub = []; s.int = []; s.rows = []; s.lo = []; s.hi = []; s.names = []
    def var(s, name, lb=0.0, ub=np.inf, integer=False):
        s.lb.append(lb); s.ub.append(ub); s.int.append(1 if integer else 0); s.names.append(name); s.n += 1; return s.n - 1
    def con(s, expr, lo=-np.inf, hi=np.inf): s.rows.append(expr); s.lo.append(lo); s.hi.append(hi)

def add(e, i, c):
    if c != 0: e[i] = e.get(i, 0.0) + c

class _Res: pass
def _resolver_highs(c, A, lo, hi, lb, ub, integ, tlim, x0=None, gap_abs=None):
    import highspy
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('time_limit', float(tlim)); h.setOptionValue('mip_rel_gap', 2e-3)
    if gap_abs: h.setOptionValue('mip_abs_gap', float(gap_abs))
    import os as _os
    if _os.environ.get('HIGHS_THREADS'): h.setOptionValue('threads', int(_os.environ['HIGHS_THREADS']))
    INF = highspy.kHighsInf
    L = highspy.HighsLp(); L.num_col_ = A.shape[1]; L.num_row_ = A.shape[0]
    L.col_cost_ = np.asarray(c, float); L.col_lower_ = np.where(np.isfinite(lb), lb, -INF); L.col_upper_ = np.where(np.isfinite(ub), ub, INF)
    L.row_lower_ = np.where(np.isfinite(lo), lo, -INF); L.row_upper_ = np.where(np.isfinite(hi), hi, INF)
    L.a_matrix_.format_ = highspy.MatrixFormat.kColwise; L.a_matrix_.start_ = A.indptr; L.a_matrix_.index_ = A.indices; L.a_matrix_.value_ = A.data
    L.a_matrix_.num_col_ = A.shape[1]; L.a_matrix_.num_row_ = A.shape[0]
    L.integrality_ = [highspy.HighsVarType.kInteger if v else highspy.HighsVarType.kContinuous for v in integ]
    h.passModel(L)
    if x0 is not None:
        sol = highspy.HighsSolution(); sol.col_value = list(np.asarray(x0, float)); sol.value_valid = True; h.setSolution(sol)
    h.run()
    inf = h.getInfo(); st = h.getModelStatus(); r = _Res()
    vals = np.asarray(h.getSolution().col_value)
    ok = inf.primal_solution_status == 2 or (len(vals) == A.shape[1] and inf.mip_node_count >= 0 and np.isfinite(inf.objective_function_value))
    r.x = vals if (len(vals) == A.shape[1] and inf.primal_solution_status == 2) else None
    r.status = 0; r.message = str(h.modelStatusToString(st)); r.fun = float(inf.objective_function_value)
    r.mip_gap = float(inf.mip_gap); r.mip_dual_bound = float(inf.mip_dual_bound); r.mip_node_count = int(inf.mip_node_count)
    return r

def _diagnostico(A, lo, hi, lb, ub, integ, names, mip=False, tlim=300):
    """Problema elástico: cada fila admite holgura positiva o negativa con costo 1; las filas con holgura son las que el plan fijado no puede cumplir.
    Con mip=False se relaja la integralidad (las binarias fijadas siguen fijas por cotas)."""
    import highspy
    from scipy.sparse import hstack, identity, csc_matrix
    m_, n_ = A.shape; I = identity(m_, format='csc')
    A2 = hstack([A, I, -I]).tocsc()
    c = np.concatenate([np.zeros(n_), np.ones(2 * m_)])
    lb2 = np.concatenate([lb, np.zeros(2 * m_)]); ub2 = np.concatenate([ub, np.full(2 * m_, np.inf)])
    it2 = np.concatenate([integ if mip else np.zeros(n_), np.zeros(2 * m_)])
    h = highspy.Highs(); h.setOptionValue('output_flag', False); h.setOptionValue('time_limit', float(tlim))
    INF = highspy.kHighsInf; L = highspy.HighsLp(); L.num_col_ = A2.shape[1]; L.num_row_ = m_
    L.col_cost_ = c; L.col_lower_ = np.where(np.isfinite(lb2), lb2, -INF); L.col_upper_ = np.where(np.isfinite(ub2), ub2, INF)
    L.row_lower_ = np.where(np.isfinite(lo), lo, -INF); L.row_upper_ = np.where(np.isfinite(hi), hi, INF)
    L.a_matrix_.format_ = highspy.MatrixFormat.kColwise; L.a_matrix_.start_ = A2.indptr; L.a_matrix_.index_ = A2.indices; L.a_matrix_.value_ = A2.data
    L.a_matrix_.num_col_ = A2.shape[1]; L.a_matrix_.num_row_ = m_
    L.integrality_ = [highspy.HighsVarType.kInteger if v else highspy.HighsVarType.kContinuous for v in it2]
    h.passModel(L); h.run(); x = np.asarray(h.getSolution().col_value)
    if len(x) != A2.shape[1]: return dict(estado=str(h.modelStatusToString(h.getModelStatus())), filas=[])
    sp, sn = x[n_:n_ + m_], x[n_ + m_:]; viol = sp + sn; Ar = A.tocsr(); out = []
    for r in np.argsort(-viol):
        if viol[r] <= 1e-6: break
        row = Ar.getrow(r); terms = sorted(zip(row.indices, row.data), key=lambda t: -abs(t[1] * (x[t[0]] if abs(x[t[0]]) > 1e-9 else 1.0)))[:40]
        out.append(dict(fila=int(r), holgura=float(viol[r]), lo=float(lo[r]), hi=float(hi[r]), terminos=[(names[i], round(float(v), 4), round(float(x[i]), 4)) for i, v in terms], nvars=int(len(row.indices))))
        if len(out) >= 40: break
    return dict(estado=str(h.modelStatusToString(h.getModelStatus())), total=float(viol.sum()), filas=out)

def optimizar(modelo, esc='esperado', pers=None, verbose=False):
    """modelo: dict con objetivo y restricciones. Devuelve plan."""
    M = dict(K=25000.0, obj='aporte', fix_teca=True, max_act=None, nuevas_anio=None, desmonte=0.0, alb=True, pozo2=True,
             seco_factible=True, sin_coord=False, min_oper_desde=None, van_econ_min=None, van_aporte_min=None, ub=None,
             perennes_desde=0, cacao_desde=1, tlim=120, aprendizaje=True, min_b=None, inv_max=None, ub_hasta=None, bmax=None)
    M.update(modelo)
    if M['obj'] not in ('aporte', 'caja', 'econ', 'empleo', 'autonomia', 'equilibrio'): raise ValueError('objetivo desconocido: %s' % M['obj'])   # laboratorio: un objetivo mal escrito dejaba la función objetivo en cero
    pers = personas() if pers is None else pers; pe = pers * G['pres']
    lp = LP(); ub = dict(UB); ub.update(M['ub'] or {})
    b = {(a, y): lp.var(f'b_{a}_{y}', 0, ub[a]) for a in AK for y in range(ND)}
    fy = {(k, y): lp.var(f'f_{k}_{y}', 0, 1, True) for k in FK for y in range(ND)}
    wy = {(k, y): lp.var(f'w_{k}_{y}', 0, 1 if ((k != 'ALB' or M['alb']) and (k == 'ALB' or M['pozo2']) and y >= WAT[k]['desde']) else 0, True) for k in WK for y in range(ND)}
    act = {(a, y): lp.var(f'act_{a}_{y}', 0, 1, True) for a in AK for y in range(ND)}
    h = {(m, y): lp.var(f'h_{m}_{y}', 0, G['hired_max_mes']) for m in range(12) for y in range(HO)}
    _oy = G.get('orden_y')                                   # 14/12: misma disponibilidad de la Orden por año que el simulador
    s = {(m, y): lp.var(f's_{m}_{y}', 0, (_oy[min(y, len(_oy) - 1)] * G['jor_anio'] / 12.0) if _oy is not None else cap_hundido()) for m in range(12) for y in range(HO)}
    au = {(p, y): lp.var(f'au_{p}_{y}', 0, PROD[p]['dem']*pe[y]) for p in PK for y in range(HO)}
    s1 = {(p, y): lp.var(f's1_{p}_{y}', 0, PROD[p]['s1'][0] if not PROD[p].get('q') else np.inf) for p in PK for y in range(HO)}
    s2 = {(p, y): lp.var(f's2_{p}_{y}', 0, np.inf if PROD[p]['s2'] is not None else 0) for p in PK for y in range(HO)}
    mv = {y: lp.var(f'mv_{y}') for y in range(HO)}; mc = {y: lp.var(f'mc_{y}') for y in range(HO)}
    cn = {y: lp.var(f'cn_{y}') for y in range(HO)}
    co = {y: lp.var(f'co_{y}', 0, 0 if M['sin_coord'] else 1, True) for y in range(HO)}
    dz = lp.var('desm', 0, M['desmonte'])
    FJ = M.get('fijar')                                      # laboratorio: evalúa un plan dado con el optimizador (variables de inversión fijas)
    if FJ:
        for (a_, y_), v_ in FJ.get('b', {}).items():
            i_ = b[(a_, y_)]; v_ = max(0.0, min(float(v_), ub[a_])); tol_ = max(FJ.get('tola', 2e-3), FJ.get('tolf', 3e-3) * v_); lp.lb[i_] = max(0.0, v_ - tol_); lp.ub[i_] = min(ub[a_], v_ + tol_)
        for k_, y0_ in FJ.get('fix', {}).items():
            if k_ in FK:
                for y_ in range(ND): i_ = fy[(k_, y_)]; lp.lb[i_] = lp.ub[i_] = 1.0 if (y0_ is not None and y_ == y0_) else 0.0
        for k_, y0_ in FJ.get('wat', {}).items():
            if k_ in WK:
                for y_ in range(ND): i_ = wy[(k_, y_)]; lp.lb[i_] = lp.ub[i_] = 1.0 if (y0_ is not None and y_ == y0_) else 0.0
        for k_, Y_ in FJ.get('no_antes', {}).items():          # iteración 23: replanificación; una obra no ejecutada no puede aparecer en años ya pasados
            for y_ in range(min(ND, Y_)):
                if k_ in FK: lp.ub[fy[(k_, y_)]] = 0.0
                if k_ in WK: lp.ub[wy[(k_, y_)]] = 0.0
    MED27_ = set()                                          # 13/12: actividades que dependen de una obra del segundo semestre de 2027 producen medio año
    if G.get('calendario27', True):
        for k_ in FIX:
            if k_ not in Q1_27 and k_ not in Q2_27: MED27_.update(FIX[k_].get('req', []))
    CH = M.get('com_hook')                                   # v18: sistema comercial integrado en la misma optimización
    if CH: CH.setup(lp, b, s1, s2, HO, ND, pe)
    def Lx(a, y, c=1.0, e=None):
        e = {} if e is None else e
        for cc in range(min(y, ND-1)+1): add(e, b[(a, cc)], c)
        return e
    # una sola compra por inversión fija; actividad requiere la fija
    for k in FK: lp.con({fy[(k, y)]: 1 for y in range(ND)}, hi=1)
    for k in WK: lp.con({wy[(k, y)]: 1 for y in range(ND)}, hi=1)
    for k in FK:
        for a in FIX[k]['req']:
            for y in range(ND):
                e = Lx(a, y)
                for cc in range(y+1): add(e, fy[(k, cc)], -ub[a]*ND)
                for k2 in FIX[k].get('alt', []):              # laboratorio 13/12: obra alternativa que cumple el mismo requisito
                    if k2 in FK:
                        for cc in range(y+1): add(e, fy[(k2, cc)], -ub[a]*ND)
                lp.con(e, hi=0)
    for a in AK:
        for y in range(ND):
            e = Lx(a, y); add(e, act[(a, y)], -ub[a]); lp.con(e, hi=0)      # nivel <= ub*act
            lp.con(Lx(a, y), hi=ub[a])
            if y > 0: lp.con({act[(a, y)]: 1, act[(a, y-1)]: -1}, lo=0)
            if M['aprendizaje']:
                e = {b[(a, y)]: 1.0}
                if y > 0: Lx(a, y-1, -1.0, e)
                lp.con(e, hi=G0[a])
            if A[a]['ramp'] != [1] and len(A[a]['ramp']) > 2 and y < M['perennes_desde']: lp.con({b[(a, y)]: 1}, hi=0)
        if a == 'CAC':
            for y in range(min(M['cacao_desde'], ND)): lp.con({b[(a, y)]: 1}, hi=0)
    fam = {(f, y): lp.var(f'fam_{f}_{y}', 0, 1, True) for f in FAMK for y in range(ND)}
    for a in AK:
        for y in range(ND):
            lp.con({act[(a, y)]: 1, fam[(FAM[a], y)]: -1}, hi=0)
            e = Lx(a, y); add(e, act[(a, y)], -MINS.get(a, 0.05*G0[a])); lp.con(e, lo=0)      # activa solo con escala mínima real
    for f in FAMK:
        for y in range(ND):
            e = {fam[(f, y)]: 1}
            for a in AK:
                if FAM[a] == f: add(e, act[(a, y)], -1)
            lp.con(e, hi=0)
    for f in FAMK:
        for y in range(1, ND): lp.con({fam[(f, y)]: 1, fam[(f, y-1)]: -1}, lo=0)
    if M['max_act'] is not None: lp.con({fam[(f, ND-1)]: 1 for f in FAMK}, hi=M['max_act'])
    for (a_, y_), v_ in (M['min_b'] or {}).items(): lp.con({b[(a_, y_)]: 1}, lo=v_)
    for a_, v_ in (M['bmax'] or {}).items():
        for yy_ in range(ND): lp.con({b[(a_, yy_)]: 1}, hi=v_)
    for (a_, y_), v_ in (M['ub_hasta'] or {}).items():
        for yy_ in range(y_+1): lp.con(Lx(a_, yy_), hi=v_)
    if M.get('extra'): M['extra'](lp, b, Lx, add)      # v8: restricciones propias (retención de vientres, guadua con material del lugar)
    if M['inv_max'] is not None:
        for y in range(min(len(M['inv_max']), ND)):
            e = {b[(a, y)]: A[a]['inv'] for a in AK}
            for k in FK: e[fy[(k, y)]] = FIX[k]['c']
            for k in WK: e[wy[(k, y)]] = WAT[k]['c']
            lp.con(e, hi=M['inv_max'][y])
    if M['nuevas_anio'] is not None:
        for y in range(ND):
            e = {fam[(f, y)]: 1 for f in FAMK if f not in EXIST}
            if y > 0:
                for f in FAMK:
                    if f not in EXIST: add(e, fam[(f, y-1)], -1)
            lp.con(e, hi=(M['nuevas_anio'][min(y, len(M['nuevas_anio'])-1)] if isinstance(M['nuevas_anio'], (list, tuple)) else M['nuevas_anio']))
    for p in PK:
        if PROD[p].get('q') and 'PV' in A:
            for y in range(HO):
                e = {s1[(p, y)]: 1.0}
                for ch in CANALES:
                    if ch in A:
                        for cc in range(min(y, ND-1)+1): add(e, b[(ch, cc)], -PROD[p]['q'] * ramp(ch, y-cc))
                lp.con(e, hi=PROD[p]['s1'][0])
    # leguminosa intercalada <= maíz en plano y ladera
    for y in range(ND):
        e = Lx('LEG', y); Lx('MZP', y, -1, e); Lx('MZL', y, -1, e); lp.con(e, hi=0)
    # flujos por año
    df = 1 / (1 + G['tasa']) ** np.arange(1, NY+1)
    wgt = np.array([df[y] if y < HO-1 else df[HO-1:].sum() for y in range(HO)])
    ap = {y: {} for y in range(HO)}       # aporte (caja consolidada)
    ev = {y: {} for y in range(HO)}; jr = {y: {} for y in range(HO)}; oper = {y: {} for y in range(HO)}; iv = {y: {} for y in range(HO)}
    for y in range(HO):
        # tierra
        for cl, av in LAND.items():
            e = {}
            for a in AK:
                if A[a]['land'][0] == cl: Lx(a, y, A[a]['land'][1], e)
            if cl == 'LAD': add(e, dz, -1.0)
            if cl == 'SEC': add(e, dz, 1.0)
            if y < ND: lp.con(e, hi=av)
        # agua de meses secos (también en año seco si se pide)
        for dry in ([False, True] if M['seco_factible'] else [False]):
            e = {}
            for a in AK: Lx(a, y, A[a]['agua'], e)
            disp = agua_prod(pers[y], dry)[0] + G['arroyo_m3d']*30
            for k in WK:
                for cc in range(min(y, ND-1)+1): add(e, wy[(k, cc)], -WAT[k]['m3mes'] * ((G['f_seco_alb'] if k == 'ALB' else G['f_seco_pozo2']) if dry else 1.0))
            if y < ND: lp.con(e, hi=disp)
        # productos
        for p in PK:
            e = {}
            for a in AK:
                k = A[a]['out'].get(p)
                if k:
                    for cc in range(min(y, ND-1)+1): add(e, b[(a, cc)], k * ramp(a, y-cc) * emult(a, esc) * (0.5 if (y == 0 and cc == 0 and a in MED27_) else 1.0))   # 13/12: medio año en 2027, igual que el simulador
            AG16_ = G.get('agro16')
            if AG16_ and PROD[p].get('cosecha') is not None and M.get('casa_mensual', True):   # laboratorio: la casa consume por mes lo cosechado (igual que el simulador)
                import agro16 as _a16
                D_ = PROD[p]['dem'] * pe[y]
                if D_ > 1e-9:
                    pts_ = [D_ * t for t in (0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0, 10.0, 30.0)]
                    fv_ = [float(_a16.mensual(P_, PROD[p], pe[y], AG16_['vac'], AG16_['perdida_alm'])[0].sum()) for P_ in pts_]
                    for k_ in range(len(pts_) - 1):
                        sl_ = (fv_[k_+1] - fv_[k_]) / (pts_[k_+1] - pts_[k_]); c_ = fv_[k_] - sl_ * pts_[k_]
                        ec_ = {au[(p, y)]: 1.0}
                        for i_, v_ in e.items(): add(ec_, i_, -sl_ * v_)
                        lp.con(ec_, hi=c_)
            add(e, au[(p, y)], -1); add(e, s1[(p, y)], -1); add(e, s2[(p, y)], -1)
            if CH: CH.prod(p, y, e)
            if M.get('descarte', True): add(e, lp.var(f'dp_{p}_{y}', 0, np.inf), -1)   # 13/12: el sobrante se descarta sin valor, como en el simulador
            lp.con(e, lo=0, hi=0)
            pr = PROD[p]
            add(ap[y], au[(p, y)], pr['pa']); add(ev[y], au[(p, y)], pr['pa'])
            add(ap[y], s1[(p, y)], pr['s1'][1]); add(ap[y], s2[(p, y)], pr['s2'] or 0)
        # maíz
        e = {}
        for a in AK:
            mz = A[a]['maiz']
            if mz < 0:
                for cc in range(min(y, ND-1)+1): add(e, b[(a, cc)], -mz * emult(a, esc))
            elif mz > 0: Lx(a, y, -mz, e)
        add(e, mc[y], 1); add(e, mv[y], -1); lp.con(e, lo=0, hi=0)
        add(ap[y], mv[y], G['p_maiz_v']); add(ap[y], mc[y], -G['p_maiz_c']*(1+G['imprev']))
        # crédito de N
        e = {cn[y]: 1}
        for a in AK: Lx(a, y, -A[a]['N'], e)
        lp.con(e, hi=0)
        e = {cn[y]: 1}
        for a in AK: Lx(a, y, -A[a]['fert'], e)
        lp.con(e, hi=0)
        add(ap[y], cn[y], G['p_N'])
        # costos e inversiones
        for a in AK:
            Lx(a, y, -A[a]['cost']*(1+G['imprev']), ap[y])
            if y < ND: add(ap[y], b[(a, y)], -A[a]['inv']); add(iv[y], b[(a, y)], -A[a]['inv'])
            for cc in range(min(y, ND-1)+1):
                age = y - cc
                if age > 0 and A[a]['vida'] < 99 and age % A[a]['vida'] == 0: add(ap[y], b[(a, cc)], -A[a]['inv']*A[a]['repo']); add(iv[y], b[(a, cc)], -A[a]['inv']*A[a]['repo'])
        for k in FK:
            for cc in range(min(y, ND-1)+1):
                if cc == y: add(ap[y], fy[(k, cc)], -FIX[k]['c']); add(iv[y], fy[(k, cc)], -FIX[k]['c'])
                elif (y-cc) % FIX[k]['vida'] == 0: add(ap[y], fy[(k, cc)], -FIX[k]['c']*0.7); add(iv[y], fy[(k, cc)], -FIX[k]['c']*0.7)
        for k in WK:
            for cc in range(min(y, ND-1)+1):
                if cc == y: add(ap[y], wy[(k, cc)], -WAT[k]['c']); add(iv[y], wy[(k, cc)], -WAT[k]['c'])
                elif (y-cc) % WAT[k]['vida'] == 0: add(ap[y], wy[(k, cc)], -WAT[k]['c']*0.5); add(iv[y], wy[(k, cc)], -WAT[k]['c']*0.5)
        if y == 1: add(ap[y], dz, -35*G['jornal'])
        if CH: CH.flujos(y, ap[y], iv[y])
        # trabajo mensual
        for m in range(12):
            e = {}
            for a in AK:
                Lx(a, y, A[a]['jor']*A[a]['mes'][m], e)
                if y < ND: add(e, b[(a, y)], A[a]['invj']/12.0)
            add(e, h[(m, y)], -1); add(e, s[(m, y)], -1); lp.con(e, lo=0, hi=0)
            add(ap[y], h[(m, y)], -G['jornal']); add(jr[y], h[(m, y)], 1); add(jr[y], s[(m, y)], 1)
        e = dict(jr[y]); add(e, co[y], -1e5); lp.con(e, hi=G['coord_umbral'])
        add(ap[y], co[y], -G['coord_costo'])
        if G.get('adm_jornal'):                              # v12: administración escalable, pagada por jornal sobre la parte que no cubre la Orden
            ac = lp.var(f'ac_{y}', 0.0); e = {ac: 1.0}
            for i_, c_ in jr[y].items(): add(e, i_, -G.get('adm_frac', 0.0)*c_)
            lp.con(e, lo=G.get('adm_fijo', 0.0) - G.get('adm_orden', 0.0)); add(ap[y], ac, -G['adm_jornal'])
    const = np.array([-G['estructura']]*HO)   # estructura fija
    # teca fija: se suma después en la simulación (constante)
    # capital comprometido: acumulado del aporte >= -K
    for y in range(HO):
        e = {}
        for yy in range(y+1):
            for i, c in ap[yy].items(): add(e, i, c)
            if M.get('K_caja'):                                # v10: el tope se mide sobre la caja de la explotación, sin el gasto evitado
                for i, c in ev[yy].items(): add(e, i, -c)
        lp.con(e, lo=-M['K'] - const[:y+1].sum())
        if M.get('K_mes'):                                   # v12: caja al cierre del primer trimestre (inversiones pagas y una fracción de la operación del año)
            fi = M.get('K_mes_f', 0.25) if y > 0 else 0.0; e = {}
            for yy in range(y):
                for i, c in ap[yy].items(): add(e, i, c)
                for i, c in ev[yy].items(): add(e, i, -c)
            for i, c in iv[y].items(): add(e, i, c*(1.0-fi))
            for i, c in ap[y].items(): add(e, i, c*fi)
            for i, c in ev[y].items(): add(e, i, -c*fi)
            lp.con(e, lo=-M['K'] - const[:y].sum() - fi*const[y])
    for k_, y_ in (M.get('fix_desde') or {}).items():
        for yy in range(min(y_, ND)): lp.con({fy[(k_, yy)]: 1}, hi=0)
    if M['min_oper_desde'] is not None:
        for y in range(M['min_oper_desde'], HO): lp.con(dict(ap[y]), lo=-const[y])
    if M.get('cob_desde') is not None:                       # v19: cobertura mínima sostenida del gasto del seminario desde un año
        y0_, fr_ = M['cob_desde']; gst_ = pers * G['gpp'] * 12 * G['pres']
        for y in range(y0_, HO): lp.con(dict(ap[y]), lo=fr_ * float(gst_[min(y, len(gst_)-1)]) - const[y])
    obj = np.zeros(lp.n)
    def addobj(e, w):
        for i, c in e.items(): obj[i] += c * w
    wob = np.array(M['wobj'], float) if M.get('wobj') is not None else wgt
    if M['obj'] == 'aporte':
        for y in range(HO): addobj(ap[y], wob[y])
    elif M['obj'] == 'caja':
        for y in range(HO):
            addobj(ap[y], wob[y])
            for i, c in ev[y].items(): obj[i] -= c * wob[y]
    elif M['obj'] == 'econ':
        for y in range(HO):
            addobj(ap[y], wgt[y])
            for m in range(12): obj[s[(m, y)]] -= G['jornal'] * M.get('lam_orden', 1.0) * wgt[y]     # v19: precio sombra del jornal de la Orden
    elif M['obj'] == 'empleo':
        for y in range(HO):
            addobj(jr[y], wgt[y]); addobj(ap[y], wgt[y]*1e-4)
    elif M['obj'] == 'autonomia':
        for y in range(HO):
            for i, c in ev[y].items(): obj[i] += c * wgt[y] / (pe[y]*G['canasta']) * 1e5
            addobj(ap[y], wgt[y]*1e-2)
    elif M['obj'] == 'equilibrio':
        for y in range(HO):
            addobj(ap[y], wgt[y])
            for m in range(12): obj[s[(m, y)]] -= 0.5 * G['jornal'] * wgt[y]
            for i, c in ev[y].items(): obj[i] += 0.15 * c * wgt[y]
    if M['van_econ_min'] is not None or M['van_aporte_min'] is not None:
        e = {}
        for y in range(HO):
            for i, c in ap[y].items(): add(e, i, c*wgt[y])
            if M['van_econ_min'] is not None:
                for m in range(12): add(e, s[(m, y)], -G['jornal']*wgt[y])
        lo = (M['van_econ_min'] if M['van_econ_min'] is not None else M['van_aporte_min']) - float((const*wgt).sum())
        lp.con(e, lo=lo)
    Amat = lil_matrix((len(lp.rows), lp.n))
    for r, e in enumerate(lp.rows):
        for i, c in e.items(): Amat[r, i] = c
    if M.get('diag'):                                          # laboratorio 13/12: diagnóstico de infactibilidad por holguras elásticas
        return dict(diag=_diagnostico(Amat.tocsc(), np.array(lp.lo), np.array(lp.hi), np.array(lp.lb), np.array(lp.ub), np.array(lp.int), lp.names, M.get('diag_mip', False), M['tlim']))
    if M.get('highs') or M.get('x0') is not None:              # laboratorio: HiGHS directo, con solución inicial cuando se la da
        res = _resolver_highs(-obj, Amat.tocsc(), np.array(lp.lo), np.array(lp.hi), np.array(lp.lb), np.array(lp.ub),
                              (np.zeros(lp.n) if M.get('relax') else np.array(lp.int)), M['tlim'], M.get('x0'), M.get('gap_abs'))
    else:
        res = milp(-obj, constraints=LinearConstraint(Amat.tocsr(), np.array(lp.lo), np.array(lp.hi)), integrality=(np.zeros(lp.n) if M.get('relax') else np.array(lp.int)),
               bounds=Bounds(np.array(lp.lb), np.array(lp.ub)), options=dict(time_limit=M['tlim'], mip_rel_gap=2e-3, disp=False))
    if res.x is None: raise RuntimeError('sin solución: ' + str(res.message))
    x = res.x
    plan = dict(b={a: [round(float(x[b[(a, y)]]), 3) if x[b[(a, y)]] > 1e-4 else 0.0 for y in range(ND)] for a in AK},
                fix={k: next((y for y in range(ND) if x[fy[(k, y)]] > (0.02 if M.get('relax') else 0.5)), None) for k in FK},
                wat={k: next((y for y in range(ND) if x[wy[(k, y)]] > (0.02 if M.get('relax') else 0.5)), None) for k in WK},
                teca=True, desmonte=round(float(x[dz]), 2))
    plan['milp'] = dict(estado=int(res.status), mensaje=str(res.message)[:90], objetivo=float(-res.fun), brecha=(None if getattr(res, 'mip_gap', None) is None else float(res.mip_gap)),
                        cota=(None if getattr(res, 'mip_dual_bound', None) is None else float(-res.mip_dual_bound)), nodos=(None if getattr(res, 'mip_node_count', None) is None else int(res.mip_node_count)))
    if CH: plan['com'] = CH.extraer(x)
    if M.get('devolver_x'): np.save(M['devolver_x'], np.asarray(x)); plan['milp']['nvars'] = int(lp.n); plan['milp']['nint'] = int(sum(lp.int)); plan['milp']['nrows'] = len(lp.rows)
    plan['milp']['ap'] = [round(float(sum(c * x[i] for i, c in ap[y].items()) + const[y]), 1) for y in range(HO)]      # v18: aporte por año según el optimizador
    def _grp(nm):
        if nm.startswith('b_'): return 'inv_o_costo_' + nm.split('_')[1]
        if '|' in nm: return 'com_' + nm.split('|')[0]
        if nm.startswith('au_'): return 'au_' + nm.split('_')[1]
        return nm.split('_')[0]
    parts = []
    for y in range(HO):
        dd = {}
        for i, c in ap[y].items():
            g_ = _grp(lp.names[i]); dd[g_] = dd.get(g_, 0.0) + c * float(x[i])
        parts.append({k: round(v, 1) for k, v in dd.items() if abs(v) > 0.5})
    plan['milp']['ap_partes'] = parts
    plan['milp']['s'] = [round(float(sum(x[s[(m_, y)]] for m_ in range(12))), 1) for y in range(HO)]; plan['milp']['h'] = [round(float(sum(x[h[(m_, y)]] for m_ in range(12))), 1) for y in range(HO)]
    # limpieza: quitar fijas sin uso
    for k in FK:
        if not any(sum(plan['b'][a]) > 0 for a in FIX[k]['req']): plan['fix'][k] = None
    if verbose: print(res.message, 'obj', -res.fun)
    return plan

Q1_27 = ('VAS', 'VAB', 'VAK', 'VASr', 'VAKr', 'CAF', 'MIE', 'HUE', 'VIV', 'BEN', 'EXT', 'RIE', 'FRU', 'PLA', 'GUR', 'GUL', 'GUB', 'ARR', 'TOS', 'MZP', 'MZB', 'LEG', 'MNI', 'MAN', 'GAP', 'MOL')
Q2_27 = ('SIT', 'CAM', 'MOL2', 'BOD', 'SALm', 'CEC', 'PD', 'PD2', 'PIL', 'PV')

def inv27(plan, b):
    """Inversión de 2027 por partida y meses de desembolso según el plan de ejecución trimestral."""
    out = []
    for a in AK:
        v = b[a][0] * A[a]['inv']
        if a == 'POC' and G.get('poc_sec'): v += (secciones_poc(b[a])[0] - b[a][0]) * G['poc_sec']['m2_lote'] * G['poc_sec']['cg']
        if v <= 0: continue
        if a == 'POC': out += [((3, 4, 5), v*0.5), ((6, 7, 8), v*0.5)]
        elif a in Q1_27: out.append(((0, 1, 2), v))
        elif a in Q2_27: out.append(((3, 4, 5), v))
        else: out.append(((6, 7, 8, 9, 10, 11), v))
    for k in FK:
        if plan['fix'].get(k) == 0:
            out.append((((0, 1, 2) if k in Q1_27 else (3, 4, 5) if k in Q2_27 else (6, 7, 8, 9, 10, 11)), FIX[k]['c']))
    for k in WK:
        if plan['wat'].get(k) == 0: out.append(((6, 7, 8, 9, 10, 11), WAT[k]['c']))
    ex = plan.get('extra')
    if ex and ex['inv'] and ex['inv'][0]: out.append(((0, 1, 2), ex['inv'][0]))
    return out

CAL_REAL = dict(sep_nov=(-4, -3, -2), jul_oct=(-6, -5, -4, -3), jun_oct=(-7, -6, -5, -4, -3), jul_sep=(-6, -5, -4), nov_dic=(-2, -1), oct_nov=(-3, -2), q1=(0, 1, 2))
CAL_TIPO = dict(POC='sep_nov', MAN='sep_nov', TOS='sep_nov', SALm='sep_nov', BOD='sep_nov', MOL='sep_nov', BEN='sep_nov', EXT='sep_nov', VIV='sep_nov', RIE='sep_nov',
                SIT='jul_oct', SIT2='jul_oct', CAM='jul_oct', PIL='jul_oct', SALA='jul_oct', MOL2='jul_oct', LAC='sep_nov', QUE='sep_nov', PRES='sep_nov', PRE='sep_nov',
                CHP='oct_nov', CHL='oct_nov', CHC='oct_nov', CHA='oct_nov', TIL='jun_oct')
def invreal(plan, b, y, R):
    """Inversión de un año desde 2028 repartida según el calendario constructivo de cada tipo de obra (meses relativos a enero del año)."""
    out = []; tot = 0.0
    for a in AK:
        v = b[a][y] * A[a]['inv']
        if a == 'POC' and G.get('poc_sec'): v += (secciones_poc(b[a])[y] - b[a][y]) * G['poc_sec']['m2_lote'] * G['poc_sec']['cg']
        if v <= 0: continue
        out.append((CAL_REAL[CAL_TIPO.get(a, 'q1')], v)); tot += v
    for k in FK:
        if plan['fix'].get(k) == y: out.append((CAL_REAL[CAL_TIPO.get(k, 'sep_nov')], FIX[k]['c'])); tot += FIX[k]['c']
    for k in WK:
        if plan['wat'].get(k) == y: out.append((CAL_REAL['jul_sep' if k.startswith('POZO') else 'jun_oct'], WAT[k]['c'])); tot += WAT[k]['c']
    if COM17 and 'com_inv' in R and R['com_inv'][y] > 0: out.append((CAL_REAL['nov_dic'], R['com_inv'][y])); tot += R['com_inv'][y]
    resid = R['inversion'][y] - tot
    if abs(resid) > 0.01: out.append((CAL_REAL['q1'], resid))
    if R['reposicion'][y] > 0: out.append(((6, 7, 8, 9), R['reposicion'][y]))   # reposiciones: estación seca del mismo año, alineadas con el fondo
    return out

def caja_mensual(plan, esc='esperado', meses=36, **kw):
    """Caja consolidada (aporte) y caja de la unidad, mes a mes, con reglas simples de calendario."""
    d = simular(plan, esc=esc, detalle=True, **kw); R = d['R']; ny = meses // 12
    b = {a: np.array(list(plan['b'].get(a, [0]*ND)) + [0]*(NY-ND), float) for a in AK}; L = d['L']
    ap = np.zeros(meses); un = np.zeros(meses)
    granos = ('MZP', 'MZL', 'MZB', 'ARR', 'LEG')
    for y in range(ny):
        o = y*12
        inv = R['inversion'][y] + R['reposicion'][y]
        if y == 0 and G.get('calendario27', True):
            # 2027 sigue el plan de ejecución por trimestre (auditoría de cierre): siembras, animales y plantaciones en el primer
            # trimestre; sitio, camino, molino, bodega, traspatio y pedidos en el segundo; el galpón mitad en el segundo y mitad en el
            # tercero; salas, plantas, pozos y reservorios en el segundo semestre. Desde 2028 el plan tiene precisión anual y la
            # inversión del año se carga de enero a marzo, que es la convención prudente.
            partes = inv27(plan, b); resid = inv - sum(v for _, v in partes)
            if COM17 and 'com_inv' in R and R['com_inv'][0] > 0:             # camión, local y notificaciones: un mes antes de la primera venta
                partes.append(((6,), R['com_inv'][0])); resid -= R['com_inv'][0]
            if abs(resid) > 0.01: partes.append(((0, 1, 2), resid))           # teca de lindero y otros movimientos del año
            for (meses, v) in partes:
                for m in meses: un[o+m] -= v/len(meses)
        elif G.get('cal_real'):
            # 13/12 (iteración 24): calendario constructivo por tipo de obra. Cada obra se construye y se paga en la estación seca
            # previa al arranque (mayo a diciembre); animales, cultivos y guadúa en el primer trimestre, con las lluvias.
            for (meses_, v) in invreal(plan, b, y, R):
                for m in meses_: un[o+m] -= v/len(meses_)
        else:
            for m in range(3): un[o+m] -= inv/3.0
        cg = sum(L[a][y]*A[a]['cost'] for a in granos) * (1+G['imprev'])
        cot = R['costos'][y] - cg
        for m, f in zip([0, 1, 4, 5], [.3, .3, .2, .2]): un[o+m] -= cg*f
        ini = 3 if y == 0 else 0
        for m in range(ini, 12): un[o+m] -= cot/(12-ini)
        tot = d['jm'][y]; cap = cap_hundido()
        if G.get('orden_y') is not None: oy_ = G['orden_y']; cap = oy_[min(y, len(oy_) - 1)] * G['jor_anio'] / 12.0   # iteración 25: misma regla que simular
        esm_ = d['jm_esp'][y] if (G.get('esp_contr') and 'jm_esp' in d) else np.zeros(12)
        for m in range(12): un[o+m] -= (tot[m] - min(max(0.0, tot[m] - esm_[m]), cap))*G['jornal'] + (R['estructura'][y] + R['coord'][y])/12.0
        vmz = R['maiz_vend'][y]*G['p_maiz_v']; un[o+6] += vmz
        vcafe = d['ing']['cafe'][y] if 'ing' in d else d['v2']['cafe'][y]*PROD['cafe']['s2']
        for m in (7, 8, 9): un[o+m] += vcafe/3.0
        vmiel = d['ing']['miel'][y] if 'ing' in d else d['v1']['miel'][y]*PROD['miel']['s1'][1] + d['v2']['miel'][y]*PROD['miel']['s2']
        for m in (8, 9, 10, 11): un[o+m] += vmiel/4.0
        resto = R['ventas'][y] - vmz - vcafe - vmiel
        iv = 7 if (y == 0 and G.get('calendario27', True)) else ini      # 2027: primer lote de pollos en el tercer trimestre y ventas a comercios e instituciones desde agosto
        for m in range(iv, 12): un[o+m] += resto/(12-iv)
        if 'ing' in d:                                                        # personal comercial y crédito a clientes
            mc_ = 6 if (y == 0 and G.get('calendario27', True)) else 0
            for m in range(mc_, 12): un[o+m] -= R['com_personal'][y]/(12-mc_)
            for m in range(iv, 12): un[o+m] -= R['ctc'][y]/(12-iv)
        ms = [m for m in range(ini, 11)]
        for m in ms: ap[o+m] += R['evitado'][y]/len(ms)
    ap = ap + un
    return dict(aporte=ap, unidad=un, acum_aporte=np.cumsum(ap), acum_unidad=np.cumsum(un),
                nec_caja=float(-min(0.0, np.cumsum(ap).min())), nec_caja_12=float(-min(0.0, np.cumsum(ap)[:12].min())),
                nec_caja_unidad=float(-min(0.0, np.cumsum(un).min())), mes_min=int(np.argmin(np.cumsum(ap)))+1)

def redondear(plan):
    """Lleva el plan a módulos operables (ha a 0,05; lotes y módulos enteros o medios)."""
    p = copy.deepcopy(plan)
    paso = dict(MZP=.05, MZL=.05, MZB=.05, ARR=.05, PLA=.05, LEG=.05, HUE=.01, FRU=.05, GAL=.5, POL=1, CER=1, CAF=.25, CAC=.25, MIE=.5)
    for a in AK:
        st = PASO6.get(a, paso.get(a, 1)); cum = np.cumsum(p['b'][a]); cr = np.round(cum / st) * st
        if a == 'POC': cr = np.floor(cum / st + 1e-6) * st      # v18: hacia abajo, para que el redondeo no pida una sección de galpón más
        if np.isfinite(UB.get(a, np.inf)): cr = np.minimum(cr, np.floor(UB[a] / st + 1e-9) * st)   # el redondeo no puede pasar el tope de diseño
        nb = np.diff(np.concatenate([[0], cr])); nb[nb < 0] = 0
        p['b'][a] = [round(float(v), 3) for v in nb]
    return p

if __name__ == '__main__':
    pl = optimizar(dict(K=25000, obj='aporte', nuevas_anio=3), verbose=True)
    print(json.dumps(pl, indent=0)[:1500])
    k = simular(pl); print({q: round(v, 2) if isinstance(v, float) else v for q, v in k.items()})
