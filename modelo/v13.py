# -*- coding: utf-8 -*-
"""Versión 13: producción propia como restricción estructural, escala recuperada y restricciones resueltas con obras.
Cambios sobre v12: sin compra de producto terminado (POX y CEX fuera del conjunto de decisiones; el maní se cultiva);
cerdos a escala comercial en un segundo sitio (condicionado a Agrocalidad); 2 ha de tilapia con estanques hondos cargados
con escorrentía; reservorios y cosecha de techos como inversiones de agua; mercado regional por niveles con curva de
crecimiento; chacinados por producto; 2027 con implementación productiva."""
import os, sys, json, copy, time
import numpy as np
import v12
from v12 import *
from v12 import v11, v10, v9

REVENTA = ('POX', 'CEX')                                      # compra de producto terminado: fuera del conjunto de decisiones
for _a in REVENTA:
    for _l in (S.AK, S.FAMK, v12.BLOQUE):
        while _a in _l: _l.remove(_a)
    for _d in (FAM, G0, UB, S.PASO6): _d.pop(_a, None)
    _stub = copy.deepcopy(A.pop(_a))                          # queda sólo como molde para que escenario12 no falle; nunca es variable

# Destino de toda la producción (11/12/2026). Parámetros que faltaban para cerrar los balances físicos. Cada uno es modificable.
P14 = dict(
    holgura_que=0.10,        # la planta láctea procesa hasta 10 % sobre el volumen nominal del año con el mismo equipo (más lotes de cuajada). Hipótesis técnica
    pollo_mayor_lb=1.15,     # venta del pollo faenado que excede los pedidos, a tiendas y mayoristas: USD 1,15 la libra (P12 pollo_mayor, clase G). Proyección condicionada
    mani_cascara_lb=0.70,    # maní en cáscara a acopiadores de Manabí: USD 70 el quintal (El Diario, 28/5/2025). Proyección condicionada
    legum_kg=1.20,           # fréjol de palo seco por pedidos: USD 1,20 el kg, piso del fréjol panamito mayorista del MAG (1,21 a 1,76; Expreso, 10/2/2026). Hipótesis
    legum_q=500.0,           # kg por 1.000 consumidores equivalentes y por año en pedidos. Hipótesis sin demanda validada
    merma=dict(hort=0.10, fruta=0.10, plat=0.05, legum=0.02),     # merma comercial de lo que sale a la venta. Referencia FAO: 11,6 % de pérdida promedio de la poscosecha al comercio en América Latina
    acond=dict(hort=0.03, fruta=0.03, plat=0.02, legum=0.05),     # USD por kg enviado: bolsa, lavado y clasificación. Estimación sin cotización
)
P13 = dict(mercado=12.5, mercado_A=7.65, mercado_B=4.85, local_max=2.0, ped2_f=1.30,
           rampa_A=[1.5, 3.5, 5.5, 7.65], rampa_B=[0.0, 0.0, 1.5, 3.0, 4.85],
           chp=(5.00, 700.0, 750.0, 30.0), chl=(2.50, 900.0, 600.0, 25.0), chc=(2.25, 400.0, 600.0, 25.0),   # precio USD/lb, kg por 1.000 consumidores, insumos por t, jornales por t
           canal_chac=1200.0,
           mani_cascara_ha=3086.0, mani_rinde=0.65, mani_costo_ha=350.0, mani_jor_ha=60.0, mani_proc=150.0, mani_base=1176.0,
           til_ha=2.0, til_reposicion=250.0, til_obra_ha=6000.0, til_infiltracion=2.0, til_prof=1.8, cuenca_ha=6.3, escorrentia=0.25,
           res_m3=6000.0, res_util=4300.0, res_costo=20000.0, techo_util=2000.0, techo_costo=13400.0,
           gap_max=3.0, piso_huerta=0.23, piso_gallinas=1.0, piso_colmenas=5.0, galpon_m2=70.0, galpon_jor_m2=0.35, sit2_costo=30000.0, sit2_techo=0.16, cerdo_com_desde=2, cek_max=200.0, pollo_ini=0.5, cec_min=10.0)
LLU = np.array([183, 259, 304, 191, 121, 33, 12, 10, 12, 22, 16, 79.0]); ET0 = np.array([112, 104, 118, 111, 105, 93, 96, 102, 105, 108, 105, 112.0])
SECO = np.array([0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 0.0])
CONS13 = dict(leche=['QUE'], cana=['PRE'], cerdo=['CHP', 'CHL', 'CHC'], manic=['MAN'])
NUEVAS = dict(CEK='CEC', PD2='PD', CHP='CHA', CHL='CHA', CHC='CHA', MNI='LEG', GAP='GAC')
for _a, _b in NUEVAS.items():
    A[_a] = copy.deepcopy(A[_b]); S.AK.append(_a); FAM[_a] = _a; S.FAMK.append(_a); G0[_a] = 1; UB[_a] = 0.0; S.PASO6[_a] = S.PASO6.get(_b, 1)
for _p in ('chp', 'chl', 'chc', 'manic'):
    PROD[_p] = copy.deepcopy(PROD['chac']); S.PK.append(_p)
for _k, _v in (('RES1', dict(n='Reservorio de riego de 6.000 m3 en el bajo, cargado en la época de lluvias', c=P13['res_costo'], m3mes=P13['res_util']/6/0.8, desde=0, vida=30)),
               ('RES2', dict(n='Segundo reservorio de 6.000 m3', c=P13['res_costo'], m3mes=P13['res_util']/6/0.8, desde=1, vida=30)),
               ('TEC', dict(n='Cosecha de lluvia de los techos de galpones con cisterna de 2.000 m3', c=P13['techo_costo'], m3mes=P13['techo_util']/6/0.8, desde=1, vida=20))):
    WAT[_k] = _v; v11.WAT0[_k] = _v['m3mes']
    if _k not in S.WK: S.WK.append(_k)
if not all(q in v11.WAT0 for q in ('POZO2', 'POZO3', 'ALB')): v11.WAT0.update({q: WAT[q]['m3mes'] for q in ('POZO2', 'POZO3', 'ALB')})
WAT['POZO2']['desde'] = 0; WAT['POZO3']['desde'] = 1; WAT['ALB']['desde'] = 1
G0.update(GAP=3, POB=150, CEE=40, CEB=40, GAB=15, LEC=20, CEK=60, PD2=1.5, CHP=2, CHL=2, CHC=2, MNI=2.0, TIL=1.0)   # las copias heredaban un arranque de una sola unidad
BLOQUE13 = [a for a in v12.BLOQUE if a != 'CHA'] + ['CEK', 'PD2', 'CHP', 'CHL', 'CHC']

def escenario13(tec='cen', precio='loc', mercado=None, cerdo_com=True, til=None, f_precio=1.0, f_costo=1.0, til_agua=None, cana=True, canal_f=1.0, rampa_f=1.0, galpon=None, f_dem=1.0, f_agua=1.0, techo_extra=0.0, avi=None, demo='central', destino=True, mayorista=True, agro=True, suero=True, comercial=True, canales=None, max_locales=None, forzar_locales=None, f_part=1.0, **kw):
    for a in REVENTA: A[a] = copy.deepcopy(_stub)
    A['MAN']['cost'] = P13['mani_base']                      # el molde vuelve a su valor de origen antes de recalcular el capital de trabajo
    escenario12(tec, precio, 'mixto', ped_f=canal_f, **kw)
    for a in REVENTA: A.pop(a, None); UB.pop(a, None)
    # demografía del seminario: 'central' (cohortes, corrección del 11/12/2026), 'uniforme' (hipótesis alternativa) o 'lineal' (serie anterior)
    G['demo'] = dict(central=S.DEMO_CENTRAL, uniforme=S.DEMO_UNIFORME).get(demo) if isinstance(demo, str) else demo
    S6.CANALES[:] = ['PV', 'PD', 'PD2']; LBK = v9.LBK
    P13['_mercado'] = P13['mercado'] if mercado is None else mercado; P13['_cerdo_com'] = cerdo_com; P13['_rampa_f'] = rampa_f
    # ---- canales por niveles: A (Pedro Pablo Gómez, Paján y Jipijapa) y B (Puerto López y resto de los tres cantones)
    UB['PD'] = min(P13['mercado_A'], P13['_mercado']); UB['PV'] = P13['local_max']
    A['PD2'] = copy.deepcopy(A['PD']); A['PD2']['n'] = 'Venta por pedidos en el segundo nivel de destinos'; A['PD2']['cost'] = A['PD']['cost']*P13['ped2_f']; A['PD2']['jor'] = A['PD']['jor']*1.15
    UB['PD2'] = max(0.0, min(P13['mercado_B'], P13['_mercado'] - P13['mercado_A'])); v11.WCU['PD2'] = v11.WCU['PD']
    # ---- cerdos: traspatio comercial junto a los pollos y granja comercial en un segundo sitio
    S.MINS['CEC'] = P13['cec_min']
    A['CEK'] = copy.deepcopy(A['CEC']); A['CEK']['n'] = 'Cerdos de ciclo completo en el segundo sitio de granjas'; A['CEK']['land'] = ('GR2', 0.00079)
    LAND['GR2'] = P13['sit2_techo']; UB['CEK'] = P13['cek_max'] if cerdo_com else 0.0; S.MINS['CEK'] = 30; v11.WCU['CEK'] = v11.WCU['CEC']
    FIX['SIT2'] = dict(n='Segundo sitio de granjas para cerdos: plataforma, camino, agua, cerco y energía', c=P13['sit2_costo']*f_costo, req=['CEK'], vida=30)
    if 'SIT2' not in S.FK: S.FK.append('SIT2')
    for k in FIX:
        if k not in ('SIT', 'CAM', 'SIT2') and 'CEC' in FIX[k]['req'] and 'CEK' not in FIX[k]['req']: FIX[k]['req'] = list(FIX[k]['req']) + ['CEK']
    A['POB']['land'] = A['POC']['land']; A['GAB']['land'] = A['GAC']['land']          # las copias con balanceado comprado no ocupaban techo
    A['GAP'] = copy.deepcopy(A['GAC']); A['GAP']['n'] = 'Gallinas ponedoras en el gallinero existente, para consumo propio'; A['GAP']['land'] = (None, 0); UB['GAP'] = P13['gap_max']; v11.WCU['GAP'] = v11.WCU.get('GAC', 0.0)
    for k in FIX:
        if k not in ('SIT', 'CAM', 'SIT2') and 'GAC' in FIX[k]['req'] and 'GAP' not in FIX[k]['req']: FIX[k]['req'] = list(FIX[k]['req']) + ['GAP']
    if galpon is not None:                                   # construcción propia con guadua del predio: baja la obra del galpón
        for a_ in ('POC', 'POB'): A[a_]['inv'] -= (P13['galpon_m2'] - galpon)*A['POC']['land'][1]*1e4; A[a_]['invj'] = A[a_].get('invj', 0) + P13['galpon_jor_m2']*A['POC']['land'][1]*1e4
        for a_ in ('CEC', 'CEK', 'CEE', 'CEB', 'LEC'): A[a_]['inv'] -= (P13['galpon_m2'] - galpon)*A[a_]['land'][1]*1e4; A[a_]['invj'] = A[a_].get('invj', 0) + P13['galpon_jor_m2']*A[a_]['land'][1]*1e4
    if avi:                                                  # unidad avícola optimizada (avicola13.py): superficie, obra, equipo, jornales de obra y agua propios
        if isinstance(avi, str): avi = json.load(open(avi))['mod']
        for a_ in ('POC', 'POB'):
            m0 = A[a_]['land'][1]*1e4; m2 = avi['m2_lote']
            A[a_]['inv'] += m2*(avi['obra_m2'] + avi['equipo_m2'] + v11.P11['sitio_m2']) - m0*(P13['galpon_m2'] + 30.0 + v11.P11['sitio_m2'])
            A[a_]['invj'] = avi['jor_m2']*m2; A[a_]['land'] = ('GRJ', m2/1e4); A[a_]['agua'] = avi['agua_lote_mes']
        FIX['SIT']['c'] = avi['sit']; FIX['BOD']['c'] = avi['bod']; UB['POC'] = avi['ub_poc']
        # auditoría de cierre: la obra se construye por secciones de 12 x 30 m (360 m²), nueve en total
        G['poc_sec'] = dict(m2_lote=avi['m2_lote'], m2_sec=360.0, m2_max=3240.0, cg=avi['obra_m2'] + avi['equipo_m2'] + v11.P11['sitio_m2'], jor_m2=avi['jor_m2'])
    else: G['poc_sec'] = None
    # v13.2: cañas propias por lote de galpón de guadua (0 en construcción convencional) y año de la primera cosecha propia
    G['canas_lote'] = float(avi.get('canas_lote', 0.0)) if avi else 0.0
    G['cana_desde'] = int(avi.get('cana_desde', 4)) if avi else 4
    # ---- chacinados por producto
    UB['CHA'] = 0.0; PROD['chac']['dem'] = 0.0
    for a, p, nom, dem in (('CHP', 'chp', 'Chorizo artesanal parrillero', 0.5), ('CHL', 'chl', 'Longaniza manaba', 1.0), ('CHC', 'chc', 'Chorizo fresco tipo cuencano', 0.5)):
        pr, q, ins, jor = P13[p]
        A[a] = copy.deepcopy(A['CHA']); A[a]['n'] = nom; A[a]['cost'] = ins*f_costo; A[a]['jor'] = jor; A[a]['out'] = {p: 1000.0, 'cerdo': -P13['canal_chac']}
        UB[a] = 40.0; v11.WCU[a] = v11.WCU['CHA']
        PROD[p] = dict(n=nom, u='kg', dem=dem, pa=pr*LBK*f_precio, s1=(0, pr*LBK*f_precio), s2=None, q=q)
    for k in FIX:
        if 'CHA' in FIX[k]['req']: FIX[k]['req'] = [x for x in FIX[k]['req'] if x not in ('CHP', 'CHL', 'CHC')] + ['CHP', 'CHL', 'CHC']
    # ---- maní: se cultiva; la planta sólo procesa maní propio
    PROD['manic'] = dict(n='Maní en cáscara propio', u='lb', dem=0.0, pa=0.0, s1=(0, 0.0), s2=None)
    A['MNI'] = copy.deepcopy(A['LEG']); A['MNI'].update(n='Maní de invierno en ladera abierta', u='ha', land=('LAD', 1.0), inv=0.0, invj=0, cost=P13['mani_costo_ha']*f_costo, jor=P13['mani_jor_ha'], agua=0.0, maiz=0.0, out={'manic': P13['mani_cascara_ha']}, ramp=[1], N=0, fert=40)
    A['MNI']['mes'] = np.array([.25, .15, .1, .1, .4, 0, 0, 0, 0, 0, 0, 0.0]); UB['MNI'] = LAND['LAD']
    A['MAN']['out'] = {'mani': 1000.0, 'manic': -1000.0/P13['mani_rinde']}; A['MAN']['cost'] = P13['mani_proc']*f_costo
    # ---- tilapia: estanques de 1,8 m en el bajo, cargados con lluvia y escorrentía; el pozo sólo repone
    UB['TIL'] = P13['til_ha'] if til is None else til
    A['TIL']['agua'] = P13['til_reposicion'] if til_agua is None else til_agua; A['TIL']['inv'] += P13['til_obra_ha']*f_costo
    # ---- huerta y frutales por especie (11/12/2026): composición concreta dentro de las superficies aprobadas
    if agro:
        import agro16
        agro16.aplicar(A, PROD, G, S)
    else: G['agro16'] = None
    # ---- destino de toda la producción (11/12/2026): ningún producto queda sin destino identificado
    if destino:
        G['destino14'] = dict(holgura_que=P14['holgura_que'], merma=dict(P14['merma']), acond=dict(P14['acond']), uso_interno={'leche'},
                              procesos=[('chp', 'CHP', 'cerdo'), ('chl', 'CHL', 'cerdo'), ('chc', 'CHC', 'cerdo'), ('mani', 'MAN', 'manic')])
        if agro:                                              # merma y acondicionamiento propios de cada especie
            for e_, v_ in agro16.ESP.items(): G['destino14']['merma'][e_] = v_['merma']; G['destino14']['acond'][e_] = v_['acond']
            for p_ in ('hort', 'fruta'): G['destino14']['merma'].pop(p_, None); G['destino14']['acond'].pop(p_, None)
            G['destino14']['uso_interno'] |= set(agro16.ESP)    # lo que excede los pedidos del año va a la compostera del sitio de granjas, sin valor
        PROD['pollo']['s2'] = P14['pollo_mayor_lb'] * LBK if mayorista else None
        PROD['manic']['s2'] = P14['mani_cascara_lb']
        PROD['legum']['s1'] = (0, P14['legum_kg']); PROD['legum']['q'] = P14['legum_q']
    else:
        G['destino14'] = None; PROD['pollo']['s2'] = None; PROD['legum']['s1'] = (0, 0); PROD['legum'].pop('q', None)
    # ---- factores de estrés sobre precios de carnes, queso y tilapia, y sobre costos de granja
    if f_precio != 1.0:
        for p in ('pollo', 'cerdo', 'queso', 'tilapia', 'huevo'):
            PROD[p]['s1'] = (PROD[p]['s1'][0], PROD[p]['s1'][1]*f_precio)
    if f_costo != 1.0:
        for a in ('POC', 'POB', 'CEC', 'CEK', 'CEE', 'CEB', 'GAC', 'GAB', 'LEC', 'TIL'): A[a]['cost'] *= f_costo
        G['p_maiz_c'] *= f_costo
    if f_dem != 1.0:                                          # menor compra por consumidor
        for p in PROD:
            if PROD[p].get('q'): PROD[p]['q'] *= f_dem
    if f_agua != 1.0:                                         # pozos y albarrada con menos caudal
        for q in ('POZO2', 'POZO3', 'ALB'): WAT[q]['m3mes'] *= f_agua
        G['pozo_m3h'] *= f_agua
    if techo_extra: LAND['GRJ'] += techo_extra               # valor de una plataforma adicional de galpones
    if not cana: PROD['canap']['s2'] = None; UB['PRE'] = 0.0
    # ---- auditoría de cierre (11/12/2026)
    # Decisión de la Orden: cerdos solo en ciclo completo con vientres propios. El engorde con lechón comprado queda fuera del optimizador.
    UB['CEE'] = 0.0; UB['CEB'] = 0.0
    # La unidad avícola son tres galpones de 12 × 90 m (3.240 m²) y los ocupa el módulo con alimento propio (POC hasta ub_poc).
    # El módulo con balanceado comprado usaría techo que el sitio no tiene: queda fuera.
    if avi: UB['POB'] = 0.0
    # Bosque preservado: las actividades dentro del bosque quedan fuera aunque su tierra ya sea 0 ha.
    for a_ in ('GUF', 'VAF', 'VAFr'): UB[a_] = 0.0
    # Rezago biológico del primer año. Ciclo completo: gestación de 114 días, lactancia de 21 a 28 y engorde de unos 150 días hasta
    # 100 kg de peso vivo. Con cerdas preñadas compradas al inicio del año, los primeros cerdos terminados salen hacia el mes 8:
    # una camada de las 2,2 del año pleno (0,4). El corral de traspatio de 2027 se arma en el segundo trimestre: no vende cerdos ese año.
    A['CEK']['ramp'] = [0.4, 1.0]; A['CEC']['ramp'] = [0.0, 1.0]
    # Tilapia: engorde de unos 6 meses. Con estanques llenos por las lluvias de enero a abril, el primer año da dos cosechas escalonadas (0,5).
    A['TIL']['ramp'] = [0.5, 1.0]
    FIX['PIL'] = dict(n='Pruebas comercial y productiva con producción propia', c=P12['piloto'], req=[a for a in BLOQUE13 if a not in ('LEC', 'MAN', 'FLE')], vida=99)
    # ---- suero de la quesería en las dietas porcinas (11/12/2026): raciones de mínimo costo con suero por categoría
    if suero:
        import suero16
        fc_ = 1.10 if tec == 'con' else 1.0
        G['suero16'] = dict(curvas=suero16.curvas(tec, G['p_maiz_c']), f=v12.PRES['mort_cerdo'] * fc_, usd_km=P12['ped']['usd_km'], tec=tec)
    else: G['suero16'] = None
    # ---- sistema comercial profesional (corrección estructural del 11/12/2026): sin venta por pedidos individuales ni punto de venta por
    # consumidores equivalentes. La producción se coloca en mayoristas, comercio minorista, institucional, locales propios y venta en origen.
    if comercial:
        import comercial17 as C17
        M = C17.matriz(PROD)
        if precio == 'ref':                                   # precios de ciudad en todas las localidades
            for p_ in M:
                for c_ in M[p_]['precios']: M[p_]['precios'][c_]['pueblo'] = M[p_]['precios'][c_]['ciudad']
        if f_precio != 1.0:
            for p_ in ('pollo', 'cerdo', 'queso', 'tilapia', 'huevo', 'chp'):   # longaniza y chorizo fresco ya toman el precio escalado de PROD
                for c_ in M[p_]['precios']:
                    for k_ in M[p_]['precios'][c_]: M[p_]['precios'][c_][k_] *= f_precio
        if not mayorista:
            for p_ in M: M[p_]['precios'].pop('MAY', None)
        if canales is not None:                               # comparación de estrategias: solo los canales indicados (la venta en origen queda siempre)
            for p_ in M: M[p_]['precios'] = {c_: v_ for c_, v_ in M[p_]['precios'].items() if c_ in canales or c_ == 'ORI'}
        C17.P['max_locales'] = max_locales; C17.P['forzar'] = forzar_locales; C17.P['f_part'] = f_part
        pc = C17.consumo_pc(PROD)
        if f_dem != 1.0: pc = {k_: v_ * f_dem for k_, v_ in pc.items()}
        S6.COM17 = dict(M=M, pc=pc, fy27=5.0/12.0)
        PROD['pollo']['s2'] = None                           # el pollo a mayoristas tiene su precio en la matriz comercial
        S6.CANALES[:] = []
        for a_ in ('PD', 'PD2', 'PV', 'FLE'): UB[a_] = 0.0
    else: S6.COM17 = None

def extra13(piso=True, lb_final=None, anio_lb=None):
    def f(lp, b, Lx, add):
        v11.extra11(piso)(lp, b, Lx, add)
        for y in range(ND):
            e = Lx('PV', y); Lx('PD', y, 1.0, e); Lx('PD2', y, 1.0, e); lp.con(e, hi=P13['_mercado'])
            e = Lx('CEC', y, 0.5); Lx('LEC', y, 0.5, e); lp.con(e, hi=P12['madres_tope'])                    # junto a los pollos: traspatio comercial de la Resolución 0287
            e = Lx('CEC', y, 5.5); Lx('LEC', y, 0.5, e); Lx('CEE', y, 3.3, e); Lx('CEB', y, 3.3, e); lp.con(e, hi=P12['cerdos_tope'])
            lp.con(Lx('HUE', y), lo=P13['piso_huerta'] if y >= 1 else 0.15); lp.con(Lx('GAP', y), lo=P13['piso_gallinas'])       # alimentos propios aprobados: huerta y huevos de la casa
            if y >= 4: lp.con(Lx('MIE', y), lo=P13['piso_colmenas'])
            lp.con(Lx('CAF', y), lo=min(1.0, 0.5*(y+1)))                                                     # café y cacao aprobados: se implantan desde el principio
            if y >= 1: lp.con(Lx('CAC', y), lo=min(1.75, 0.5*y))
        for a, v in (lb_final or {}).items():                  # implementación escalonada: la misma escala final del proyecto maestro
            if a in S.AK and v > 1e-6: lp.con(Lx(a, ND-1 if anio_lb is None else anio_lb), lo=v)
    return f

def modelo13(K=None, piso=True, tlim=300, obj='van', lb_final=None, anio_lb=None, **kw):
    m = v10.modelo10(None, piso, tlim); m['extra'] = extra13(piso, lb_final, anio_lb); m['sin_coord'] = True
    uh = dict(m.get('ub_hasta') or {}); f = P13.get('_rampa_f', 1.0)
    for y in range(ND):                                       # curva de crecimiento comercial y obras que tardan
        uh[('PD', y)] = min(UB['PD'], P13['rampa_A'][min(y, len(P13['rampa_A'])-1)]*f); uh[('PD2', y)] = min(UB['PD2'], P13['rampa_B'][min(y, len(P13['rampa_B'])-1)]*f)
    uh[('POC', 0)] = P13['pollo_ini']*LAND['GRJ']/A['POC']['land'][1]; uh[('TIL', 0)] = 0.0; uh[('PRE', 0)] = 0.0
    for y in range(P13['cerdo_com_desde']): uh[('CEK', y)] = 0.0
    m['ub_hasta'] = uh; m['fix_desde'] = {'SIT2': P13['cerdo_com_desde']}
    if K is not None: m['K'] = K; m['K_caja'] = True; m['K_mes'] = True
    else: m['K'] = 1e9
    df = 1/(1.1)**np.arange(1, S6.NY+1)
    if obj == 'regimen': m['wobj'] = [1e-3*df[y] for y in range(HO-1)] + [1.0]
    elif obj == 'ac5': m['wobj'] = [1.0]*5 + [1e-2*df[y] for y in range(5, HO)]
    elif obj == 'caja': m['obj'] = 'caja'
    m.update(kw); return m

def ajustar13(pl):
    pl = copy.deepcopy(pl); cap = dict(LAND)
    for _ in range(30):
        use = {}
        for a in AK:
            cl, ha = A[a]['land']
            if cl and ha > 0: use.setdefault(cl, []).append((sum(pl['b'][a])*ha, a, ha))
        over = [(cl, sum(u for u, _, _ in v) - cap[cl], v) for cl, v in use.items() if cl in cap and sum(u for u, _, _ in v) > cap[cl] + 1e-6]
        if not over: break
        cl, exc, v = over[0]; u, a, ha = max(v); red = exc/ha*1.001; k = ND-1
        while red > 1e-9 and k >= 0:
            t = min(red, pl['b'][a][k]); pl['b'][a][k] = round(pl['b'][a][k]-t, 4); red -= t; k -= 1
    for _ in range(200):
        d = simular(pl, detalle=True); mal = None
        for p, acts in CONS13.items():
            for y in range(ND):
                if d['prod'][p][y] < -0.5:
                    a = max(acts, key=lambda q: sum(pl['b'][q][:y+1])); mal = (p, a, y); break
            if mal: break
        if not mal: break
        p, a, y = mal; red = min(-d['prod'][p][y]/(-A[a]['out'][p])*1.03 + 1e-3, float(sum(pl['b'][a][:y+1]))); r = red; k = y
        while r > 1e-9 and k >= 0:
            t = min(r, pl['b'][a][k]); pl['b'][a][k] = round(pl['b'][a][k]-t, 4); r -= t; k -= 1
        if y+1 < ND: pl['b'][a][y+1] = round(pl['b'][a][y+1]+red, 4)
    return pl

def agua13(L, wat):
    """Balance mensual del año de régimen con almacenamiento. L: niveles finales; wat: año de cada obra (None si no se hace)."""
    riego = ('CAC', 'HUE', 'FRU', 'TIL', 'PLA')
    if G.get('demo'):                                   # residentes de régimen; en el mes de vacaciones no hay nadie en la casa
        pers = float(np.mean(S.personas()[15:25])) * np.array([0.0 if m == G['demo']['mes_vacaciones'] - 1 else 1.0 for m in range(12)])
    else: pers = 100
    dem = np.zeros(12); det = {}
    for a, lv in L.items():
        if a not in A or not A[a].get('agua'): continue
        if A[a].get('agua_mes') is not None: v = lv*np.asarray(A[a]['agua_mes'])          # huerta y frutales: perfil mensual por especie (11/12/2026)
        else: v = lv*A[a]['agua']*(SECO if a in riego else np.ones(12))
        dem += v; det[a] = v
    com = G['agua_pp']*pers*30*np.ones(12); dem += com
    of = G['pozo_m3h']*G['pozo_horas']*30*np.where(SECO > 0, G['f_seco_pozo'], 1.0)
    for k in ('POZO2', 'POZO3'):
        if wat.get(k) is not None: of = of + WAT[k]['m3mes']*np.where(SECO > 0, G['f_seco_pozo2'], 1.0)
    if wat.get('ALB') is not None: of = of + WAT['ALB']['m3mes']*np.where(SECO > 0, G['f_seco_alb'], 1.0)
    cap = sum(P13['res_m3'] for k in ('RES1', 'RES2') if wat.get(k) is not None) + (P13['techo_util'] if wat.get('TEC') is not None else 0.0)
    techo = (LLU/1000.0*LAND['GRJ']*1e4*0.85) if wat.get('TEC') is not None else np.zeros(12)
    area_res = sum(P13['res_m3']/1.8 for k in ('RES1', 'RES2') if wat.get(k) is not None)
    evap = np.maximum(ET0 - LLU, 0)/1000.0*area_res
    s = cap*0.5; niv = []; falta = np.zeros(12)
    for vuelta in range(3):
        niv = []
        for m in list(range(11, 12)) + list(range(0, 11)):   # el año hidrológico empieza en diciembre
            s = s + of[m] + techo[m] - dem[m] - evap[m]
            if s < 0: falta[m] = -s if vuelta == 2 else 0.0; s = 0.0
            s = min(s, cap); niv.append((m, s))
    orden = [m for m, _ in niv]; nivel = np.zeros(12)
    for m, v in niv: nivel[m] = v
    # estanques de tilapia: nivel con lluvia, escorrentía de la cuenca medida, evaporación e infiltración
    ha = L.get('TIL', 0.0); h = P13['til_prof']; hmin = h; serie = np.zeros(12)
    if ha > 0:
        esc = LLU/1000.0*P13['cuenca_ha']*1e4*P13['escorrentia']/(ha*1e4)
        for vuelta in range(2):
            for m in list(range(11, 12)) + list(range(0, 11)):
                h = min(P13['til_prof'], h + LLU[m]/1000.0 + esc[m] - ET0[m]/1000.0 - P13['til_infiltracion']*30.4/1000.0 + (A['TIL']['agua']*SECO[m])/1e4)
                serie[m] = h
        hmin = float(serie.min())
    return dict(demanda=[round(float(x)) for x in dem], oferta=[round(float(x + t)) for x, t in zip(of, techo)], nivel=[round(float(x)) for x in nivel], falta=[round(float(x)) for x in falta],
                capacidad=round(cap), faltante_anual=round(float(falta.sum())), por_actividad={a: [round(float(x)) for x in v] for a, v in det.items()}, comunidad=round(float(com.max())),
                estanque_nivel=[round(float(x), 2) for x in serie], estanque_min=round(hmin, 2))

def cerrar_agua(pl):
    """Si el balance mensual con almacenamiento no cierra, adelanta o agrega obras de agua hasta que cierre."""
    pl = copy.deepcopy(pl); orden = ['RES1', 'TEC', 'RES2', 'POZO2', 'POZO3', 'ALB']
    for _ in range(8):
        d = simular(pl, detalle=True); L = {a: float(d['L'][a][ND-1]) for a in d['L']}
        if agua13(L, pl['wat'])['faltante_anual'] <= 50: break
        k = next((q for q in orden if pl['wat'].get(q) is None), None)
        if k is None:
            k = next((q for q in orden if pl['wat'][q] > max(WAT[q]['desde'], 1)), None)
            if k is None: break
        pl['wat'][k] = max(WAT[k]['desde'], 1)
    return pl

def _medir_base(pl):
    c0 = dict(v12.CONS); v12.CONS.clear()                    # la prueba de existencias de v12 mira un solo consumidor por insumo: se reemplaza abajo
    try: r = v12.medir12(pl)
    finally: v12.CONS.update(c0)
    d = simular(pl, detalle=True); R = d['R']; pr = list(r['pruebas'])
    for p in d['prod']:                                       # 100 % producción propia: ningún producto se vende, consume o procesa por encima de lo producido en la explotación
        m_ = float(np.min(np.array(d['prod'][p][:ND+2])))
        if m_ < -0.5: pr.append(f'producto {p} sin respaldo propio {m_:.0f}')
    for a in REVENTA:
        if a in S.AK or a in A or sum(pl['b'].get(a, [0])) > 0: pr.append(f'actividad de reventa presente: {a}')
    if sum(pl['b'].get('MAN', [0])) > 0 and A['MAN']['out'].get('manic', 0) >= 0: pr.append('maní procesado sin maní propio')
    r['pruebas'] = pr; r['propia'] = not any(('sin respaldo' in x) or ('reventa' in x) or ('maní' in x) for x in pr)
    r['agua13'] = agua13(r['L'], pl['wat'])
    reg = slice(15, 25)
    r['van_econ'] = float((np.array(R['economico'][:S6.NY], float) / 1.1 ** np.arange(1, S6.NY + 1)).sum())     # v19: aporte menos jornales de la Orden a G['jornal']
    r['R'] = {k: [round(float(x), 1) for x in np.array(R[k])[:20]] for k in ('ventas', 'evitado', 'costos', 'mo_contratada', 'estructura', 'coord', 'inversion', 'reposicion', 'jornales', 'jor_contratados', 'caja_unidad', 'aporte', 'economico', 'agua_dem', 'agua_disp', 'maiz_prod', 'maiz_uso')}
    r['Ly'] = {a: [round(float(x), 3) for x in d['L'][a][:ND]] for a in d['L'] if max(d['L'][a]) > 1e-6}
    r['tierra'] = {cl: round(sum(r['L'].get(a, 0)*A[a]['land'][1] for a in r['L'] if a in A and A[a]['land'][0] == cl), 3) for cl in LAND}
    r['tir'] = None
    try:
        cj = np.array(R['caja_unidad'], float); xs = np.linspace(-0.5, 5, 2000); v = [(cj/(1+x)**np.arange(len(cj))).sum() for x in xs]
        i = next((k for k in range(1, len(xs)) if v[k-1] > 0 >= v[k]), None); r['tir'] = None if i is None else float(xs[i])
    except Exception: pass
    return r
medir13 = _medir_base

def correr13(spec):
    t0 = time.time(); escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), **spec.get('esc', {}))
    for k, v in spec.get('ub', {}).items(): UB[k] = v
    if spec.get('plan'):                                      # valuar un plan dado sin optimizar (comparación homogénea y estrés)
        src = json.load(open(spec['plan'])); pl = src['plan'] if 'plan' in src else src
        for a in S.AK: pl['b'].setdefault(a, [0.0]*ND)
        for a in list(pl['b']):
            if a not in S.AK: pl['b'].pop(a)
            else: pl['b'][a] = (list(pl['b'][a]) + [0.0]*ND)[:ND]
        for k in S.FK: pl['fix'].setdefault(k, None)
        for k in S.WK: pl['wat'].setdefault(k, None)
        for k in list(pl['fix']):
            if k not in S.FK: pl['fix'].pop(k)
        if spec.get('ajustar', True): pl = ajustar13(pl)
        r = medir13(pl); r['plan'] = pl; r['milp'] = None
    else:
        lb = None
        if spec.get('meta'):
            lb = {a: v*spec.get('meta_f', 0.97) for a, v in json.load(open(spec['meta']))['L'].items() if a in spec.get('meta_act', list(S.AK))}
        m = modelo13(spec.get('K'), tlim=spec.get('tl', 300), obj=spec.get('obj', 'van'), lb_final=lb, anio_lb=spec.get('anio_lb'), **spec.get('mod', {}))
        try: pl = cerrar_agua(ajustar13(redondear(optimizar(m))))
        except RuntimeError as e: return dict(nombre=spec['nombre'], noviable=True, error=str(e)[:200], spec=spec, seg=round(time.time()-t0))
        r = medir13(pl); r['plan'] = pl; r['milp'] = pl.get('milp')
    r.update(nombre=spec['nombre'], spec=spec, seg=round(time.time()-t0)); return r

if __name__ == '__main__':
    spec = json.loads(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    r = correr13(spec); json.dump(r, open(os.path.join(out, spec['nombre'] + '.json'), 'w'), default=float)
    if r.get('noviable'): print(spec['nombre'], 'SIN PLAN', r.get('error'), r['seg'], 's', flush=True)
    else:
        mi = r.get('milp') or {}
        print(spec['nombre'], 'aporte', round(r['aporte']), f"{r['aporte']/4950:.1f}%", 'caja', round(r['caja']), f"{r['caja']/4950:.1f}%", 'ext', round(r['ext']), 'mes', r['mes_ext'], 'emp', round(r['emp'], 1), 'jor', round(r['jor']), 'ventas', round(r['ventas']),
              'ac5', round(r['ac5']), 'van', round(r['van']), 'a60', r['anio60'], 'a100', r['anio100'], 'mad', r['madura'], 'brecha', None if mi.get('brecha') is None else round(mi['brecha']*100, 1), 'pr', r['pruebas'][:3], 'propia', r['propia'], r['seg'], 's',
              '| agua falta', r['agua13']['faltante_anual'], 'estanque min', r['agua13']['estanque_min'], '| L', {a: round(v, 2) for a, v in r['L'].items()}, '| fix', {k: v for k, v in r['fix'].items() if v}, {k: v for k, v in r['wat'].items() if v}, flush=True)
