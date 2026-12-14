# -*- coding: utf-8 -*-
"""Extrae de una corrida de la versión 13.2 todo lo que la plataforma necesita: componentes mensuales de caja que
reproducen exactamente la caja del modelo, inversión por partida y año, capital de trabajo, ventas y costos por grupo,
estado físico por año, precios y parámetros del balance de agua. Uso: python3 exporta_impl.py <corrida> <avi>"""
import sys, json, math, os
nombre, avik = sys.argv[1], sys.argv[2]; sys.argv = ['x']
import numpy as np
import v13
from v13 import *
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
KC = 3*J0['pres']['canas']/J['ub_poc']                      # cañas propias por lote de galpón de guadua (1.530 cañas para 1.815,5 lotes)
AVI = dict(guad=dict(J, canas_lote=KC), conv=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5), guad_eq30=dict(J, equipo_m2=30.0, canas_lote=KC))
sys.path.insert(0, '/home/claude/v30'); import estado30   # versión 30: escenario del laboratorio con siete trabajadores de la Orden
r, pl, _LAB = estado30.prepara(os.environ.get('SSEE_RUNS', '/home/claude/v132/r') + '/%s.json' % nombre)
for _k, _v in (r.get('spec') or {}).get('g', {}).items(): G[_k] = _v          # v19: parámetros de la corrida (construcción progresiva del galpón)
for _k, _v in (r.get('spec') or {}).get('ub', {}).items(): UB[_k] = _v
d = simular(pl, detalle=True); estado30.ajusta(d, pl); R = d["R"]; L = d["L"]; NYr = 25          # horizonte de evaluación 2027-2051
GRUPO = dict(POC='pollos', POB='pollos', CEC='cerdos', CEK='cerdos', CEE='cerdos', CEB='cerdos', LEC='cerdos', CHP='chacinados', CHL='chacinados', CHC='chacinados',
             VAB='lecheria', VAK='lecheria', VAS='lecheria', VAKr='lecheria', VASr='lecheria', QUE='lecheria', GUR='guadua', GUL='guadua', GUB='guadua', PRE='guadua', TIL='tilapia',
             PD='comercial', PD2='comercial', PV='comercial')
GFIX = dict(SIT='granjas', CAM='granjas', BOD='granjas', MOL2='granjas', SALm='pollos', PIL='comercial', SIT2='cerdos', SALA='chacinados', LAC='lecheria', PRES='guadua', FRIO='comercial', SUE='cerdos',
            COMV='comercial', COML='comercial', COMN='comercial')
COMN_ = dict(COMV='Camiones con furgón refrigerado para el reparto comercial', COML='Locales propios: adecuación y equipamiento', COMN='Notificaciones sanitarias de productos procesados')
def grupo(a): return GRUPO.get(a, GFIX.get(a, 'agua' if a in WAT else 'cultivos'))
# ---- inversión por partida y año (la suma reproduce R['inversion'])
part = {}
def add(k, y, v, tipo):
    if abs(v) < 1e-9: return
    e = part.setdefault(k, dict(k=k, tipo=tipo, grupo=grupo(k), v=[0.0]*NYr, ct=[0.0]*NYr)); e['v'][y] += v
for a in S.AK:
    bb = list(pl['b'].get(a, [0.0]*ND)) + [0.0]*NYr
    for y in range(NYr):
        _pm = G.get('poc_mixto') if a in ('POC', 'POB') else None
        _inv = A[a]['inv'] + (_pm['dinv'] if (_pm and y >= _pm['desde']) else 0.0)
        if bb[y] > 0 and bb[y]*_inv > 1e-9:
            add(a, y, bb[y]*_inv, 'actividad'); part[a]['ct'][y] += bb[y]*v11.WCU.get(a, 0.0)
if G.get('poc_sec') and 'POC' in pl['b']:                   # galpón por secciones enteras, igual que sistema6.simular
    bp_ = list(pl['b']['POC']) + [0.0]*NYr; bs_ = S.secciones_poc(bp_)
    for y in range(NYr): add('POC', y, (bs_[y] - bp_[y])*G['poc_sec']['m2_lote']*G['poc_sec']['cg'], 'actividad')
for k, y0 in pl['fix'].items():
    if y0 is not None and k in FIX: add(k, int(y0), FIX[k]['c'], 'instalacion')
for k, y0 in pl['wat'].items():
    if y0 is not None and k in WAT: add(k, int(y0), WAT[k]['c'], 'agua')
for y in range(NYr):                                         # equipo de manejo del suero (tanques, canoas y accesorios)
    if d.get('s16') is not None and d['s16']['inversion'][y] > 0: add('SUE', y, float(d['s16']['inversion'][y]), 'instalacion')
if d.get('com'):                                            # sistema comercial: camiones, locales y notificaciones sanitarias
    for y in range(NYr):
        for k_, kk_ in (('camiones', 'COMV'), ('locales', 'COML'), ('notificaciones', 'COMN')): add(kk_, y, float(d['com'][y]['inversion'][k_]), 'comercial')
res = [R['inversion'][y] - sum(e['v'][y] for e in part.values()) for y in range(NYr)]
if max(abs(x) for x in res) > 1: part['OTR'] = dict(k='OTR', tipo='otros', grupo='otros', v=res, ct=[0.0]*NYr)
# ---- ventas por producto y año; costos por actividad (asignación proporcional dentro del año al total del modelo)
mp = lambda p: 1.0
ventas_p = {}
for p in d['v1']:
    pr = PROD[p]; s1 = pr['s1'][1] if pr.get('s1') else 0.0; s2 = pr.get('s2') or 0.0
    v = [float(d['ing'][p][y]) if 'ing' in d else float(d['v1'][p][y]*s1 + d['v2'][p][y]*s2) for y in range(NYr)]
    if max(v) > 0.5: ventas_p[p] = v
vm = [float(R['maiz_vend'][y]*G['p_maiz_v']) for y in range(NYr)]
if max(vm) > 0.5: ventas_p['maiz'] = [a + b for a, b in zip(ventas_p.get('maiz', [0.0]*NYr), vm)]
PG = dict(pollo='pollos', cerdo='cerdos', chp='chacinados', chl='chacinados', chc='chacinados', queso='lecheria', leche='lecheria', ganado='lecheria', tilapia='tilapia', canap='guadua', cana='guadua', lechon='cerdos')
vg = {}
for p, v in ventas_p.items():
    g = PG.get(p, 'cultivos'); vg[g] = [a + b for a, b in zip(vg.get(g, [0.0]*NYr), v)]
tot_v = [sum(v[y] for v in ventas_p.values()) for y in range(NYr)]
cbase = {}
for a in S.AK:
    if a not in L: continue
    c = [float(L[a][y]*A[a]['cost'] + L[a][y]*A[a].get('maiz', 0.0)*G['p_maiz_c']) for y in range(NYr)]
    if max(c) > 0.5: cbase[a] = c
cg = {}
ccom_ = [float(R['com_costo'][y])*(1+G['imprev']) if 'com_costo' in R else 0.0 for y in range(NYr)]
for y in range(NYr):
    s = sum(c[y] for c in cbase.values()) or 1.0
    for a, c in cbase.items():
        g = grupo(a); cg.setdefault(g, [0.0]*NYr)[y] += (R['costos'][y] - ccom_[y])*c[y]/s
    if ccom_[y]: cg.setdefault('comercial', [0.0]*NYr)[y] += ccom_[y]
# ---- componentes mensuales: reproducen caja_mensual del modelo
C = {k: np.zeros(12 * NYr) for k in ('inversion_fija', 'capital_trabajo', 'reposicion', 'costos', 'mano_obra_estructura', 'ventas')}
granos = ('MZP', 'MZL', 'MZB', 'ARR', 'LEG'); cap = S.cap_hundido()
for y in range(NYr):
    o = y*12; ct = sum(e['ct'][y] for e in part.values())
    if y == 0 and G.get('calendario27', True):                  # 2027 según el plan de ejecución trimestral, igual que sistema6.caja_mensual
        for e in part.values():
            v, c_ = e['v'][0], e['ct'][0]
            if abs(v) < 1e-9: continue
            k = e['k']
            tramos = ([(3, 4, 5), (6, 7, 8)], 0.5) if k == 'POC' else ([(6,)], 1.0) if k in COMN_ else ([(0, 1, 2) if (k in S.Q1_27 or k == 'OTR') else (3, 4, 5) if k in S.Q2_27 else (6, 7, 8, 9, 10, 11)], 1.0)
            for ms in tramos[0]:
                for m in ms:
                    C['inversion_fija'][o+m] -= (v - c_)*tramos[1]/len(ms); C['capital_trabajo'][o+m] -= c_*tramos[1]/len(ms)
        for m in range(3): C['reposicion'][o+m] -= R['reposicion'][y]/3.0
    elif G.get('cal_real'):                                   # versión 30: calendario constructivo por tipo de obra, igual que sistema6.invreal
        b_ = {a: np.array(list(pl['b'].get(a, [0]*S.ND)) + [0]*(S.NY-S.ND), float) for a in S.AK}
        partes = S.invreal(pl, b_, y, R)
        if R['reposicion'][y] > 0:
            ms_, v_ = partes.pop()
            for m in ms_: C['reposicion'][o+m] -= v_/len(ms_)
        pos_ = sum(v_ for _, v_ in partes if v_ > 0); fct = min(1.0, ct/pos_) if pos_ > 1e-9 else 0.0
        for ms_, v_ in partes:                                  # el capital de trabajo se reparte entre las partes positivas; el descuento de la guadua (parte negativa) es inversión fija
            f_ = fct if v_ > 0 else 0.0
            for m in ms_: C['inversion_fija'][o+m] -= v_*(1-f_)/len(ms_); C['capital_trabajo'][o+m] -= v_*f_/len(ms_)
    else:
        for m in range(3):
            C['inversion_fija'][o+m] -= (R['inversion'][y] - ct)/3.0; C['capital_trabajo'][o+m] -= ct/3.0; C['reposicion'][o+m] -= R['reposicion'][y]/3.0
    cgr = sum(L[a][y]*A[a]['cost'] for a in granos) * (1+G['imprev']); cot = R['costos'][y] - cgr
    for m, f in zip([0, 1, 4, 5], [.3, .3, .2, .2]): C['costos'][o+m] -= cgr*f
    ini = 3 if y == 0 else 0
    for m in range(ini, 12): C['costos'][o+m] -= cot/(12-ini)
    tot = d['jm'][y]
    cap_ = cap
    if G.get('orden_y') is not None: oy_ = G['orden_y']; cap_ = oy_[min(y, len(oy_) - 1)] * G['jor_anio'] / 12.0   # versión 30: siete trabajadores de la Orden
    esm_ = d['jm_esp'][y] if (G.get('esp_contr') and 'jm_esp' in d) else np.zeros(12)                    # transformación por personal contratado
    for m in range(12): C['mano_obra_estructura'][o+m] -= (tot[m] - min(max(0.0, tot[m] - esm_[m]), cap_))*G['jornal'] + (R['estructura'][y] + R['coord'][y])/12.0
    vmz = R['maiz_vend'][y]*G['p_maiz_v']; C['ventas'][o+6] += vmz
    vcafe = d['ing']['cafe'][y] if 'ing' in d else d['v2']['cafe'][y]*PROD['cafe']['s2']
    for m in (7, 8, 9): C['ventas'][o+m] += vcafe/3.0
    vmiel = d['ing']['miel'][y] if 'ing' in d else d['v1']['miel'][y]*PROD['miel']['s1'][1] + d['v2']['miel'][y]*PROD['miel']['s2']
    for m in (8, 9, 10, 11): C['ventas'][o+m] += vmiel/4.0
    resto = R['ventas'][y] - vmz - vcafe - vmiel
    iv = 7 if (y == 0 and G.get('calendario27', True)) else ini
    for m in range(iv, 12): C['ventas'][o+m] += resto/(12-iv)
    if 'ing' in d:                                           # personal comercial y crédito a clientes, igual que sistema6.caja_mensual
        mc_ = 6 if (y == 0 and G.get('calendario27', True)) else 0
        for m in range(mc_, 12): C['mano_obra_estructura'][o+m] -= R['com_personal'][y]/(12-mc_)
        for m in range(iv, 12): C['capital_trabajo'][o+m] -= R['ctc'][y]/(12-iv)
un = sum(C.values()); dif = float(np.abs(np.array(r['mensual']) - un).max())
assert dif < 2.0, dif
ac = np.cumsum(un); mes = int(np.argmin(ac))
# ---- estado físico por año
Ly = {a: [float(x) for x in L[a][:NYr]] for a in L if max(L[a][:NYr]) > 1e-6}
g0 = lambda a, y: Ly.get(a, [0.0]*NYr)[y]
m2l = A['POC']['land'][1]*1e4
fis = []
for y in range(NYr):
    m2 = (g0('POC', y) + g0('POB', y))*m2l
    fis.append(dict(anio=2027+y, pollitos=round(100*(g0('POC', y)+g0('POB', y))), galpon_m2=round(m2), secciones=int(math.ceil(m2/360.0 - 1e-6)) if m2 > 0 else 0, galpon_construido_m2=360*(int(math.ceil(m2/360.0 - 1e-6)) if m2 > 0 else 0),
                    cerdos=round(10*sum(g0(a, y) for a in ('CEC', 'CEK', 'CEE', 'CEB'))), madres_traspatio=round(g0('CEC', y)), vacas=round(10*sum(g0(a, y) for a in ('VAK', 'VAS', 'VAB', 'VAKr', 'VASr', 'VABr'))),
                    tilapia_ha=round(g0('TIL', y), 2), guadua_ha=round(g0('GUR', y)+g0('GUL', y)+g0('GUB', y), 2), canas_preservadas=round(1000*g0('PRE', y)),
                    locales=(len(d['com'][y]['locales']) if d.get('com') else 0), camiones=(d['com'][y]['camiones'] if d.get('com') else 0),
                    clientes=(round(sum(d['com'][y]['clientes'].values())) if d.get('com') else 0), personal_comercial=(round(d['com'][y]['fte'], 1) if d.get('com') else 0), colmenas=round(10*g0('MIE', y)), cafe_ha=round(g0('CAF', y), 2), cacao_ha=round(g0('CAC', y), 2),
                    chacinados_t=round(g0('CHP', y)+g0('CHL', y)+g0('CHC', y), 1), queso_lotes=round(g0('QUE', y), 2), gallinas=round(100*g0('GAP', y))))
# ---- caña guadua: cosecha, venta y uso en la obra de galpones (v13.2: la caña de obra no se vende)
canas = dict(cosecha=[round(float(R['cana_cosecha'][y])) for y in range(NYr)],
              vendidas_rollizas=[round(float(d['v1']['cana'][y] + d['v2']['cana'][y])) for y in range(NYr)],
              vendidas_preservadas=[round(float(d['v1']['canap'][y] + d['v2']['canap'][y])) for y in range(NYr)],
              obra=[round(float(R['cana_obra'][y])) for y in range(NYr)], compradas=[round(float(R['cana_comprada'][y])) for y in range(NYr)],
              canas_lote=G.get('canas_lote', 0.0), desde=2027 + G.get('cana_desde', 4))
import flujos132 as FL
FX = FL.calcular(pl, d)
import matriz14 as M14
MX = M14.matriz(pl, d, FX)
r20 = lambda v: [round(float(x), 2) for x in np.array(v)[:NYr]]
matriz = dict(fis={p: {k: r20(v) for k, v in f.items()} for p, f in MX['fis'].items()},
              eco={p: {k: r20(v) for k, v in e.items()} for p, e in MX['eco'].items()},
              comunes={k: r20(v) for k, v in MX['comunes'].items()}, control={k: r20(v) for k, v in MX['control'].items()},
              sub={k: {kk: (r20(vv) if hasattr(vv, '__len__') and not isinstance(vv, str) else vv) for kk, vv in v.items()} for k, v in MX['sub'].items()},
              dem={p: (PROD[p]['dem'] if p in PROD else 0.0) for p in MX['fis']}, pe=[float(x) for x in (d['pers'] * G['pres'])[:NYr]],
              d14=dict(que_L=r20(d['d14']['que_L']), que_queso=r20(d['d14']['que_queso']), acond={p: r20(v) for p, v in d['d14']['acond'].items() if np.max(v) > 0},
                       red={p: r20(v) for p, v in d['d14']['red'].items() if np.max(v) > 0}, dev={p: r20(v) for p, v in d['d14']['dev'].items() if np.max(v) > 0}) if d.get('d14') else None)
r25 = lambda v: [round(float(x), 2) for x in np.array(v)[:25]]
flujos = {p: {k: r25(v) for k, v in ds.items()} for p, ds in FX['dest'].items()}
econ_act = {a: {k: ({pp: r25(vv) for pp, vv in v.items()} if isinstance(v, dict) else r25(v) if hasattr(v, '__len__') and not isinstance(v, str) else v) for k, v in e.items()} for a, e in FX['econ'].items()}
conc = {k: r25(v) for k, v in FX['conc'].items()}
FUm, FUa = FL.fuentes_usos(C, R)
fuentes = dict(mensual={k: [round(float(x), 2) for x in v] for k, v in FUm.items()}, anual={k: [round(float(x), 2) for x in v] for k, v in FUa.items()})
precios = {p: dict(n=PROD[p].get('n', p), u=PROD[p].get('u', ''), pa=PROD[p].get('pa'), s1=(PROD[p]['s1'][1] if PROD[p].get('s1') else None), s2=PROD[p].get('s2')) for p in PROD}
aguap = dict(LLU=[float(x) for x in LLU], ET0=[float(x) for x in ET0], SECO=[float(x) for x in SECO], til_prof=P13['til_prof'], til_infiltracion=P13['til_infiltracion'], cuenca_ha=P13['cuenca_ha'],
             escorrentia=P13['escorrentia'], til_reposicion=A['TIL']['agua'], res_m3=P13['res_m3'], techo_util=P13['techo_util'], agua_pp=G['agua_pp'], pozo_m3h=G['pozo_m3h'], pozo_horas=G['pozo_horas'],
             f_seco_pozo=G['f_seco_pozo'], f_seco_pozo2=G['f_seco_pozo2'], f_seco_alb=G['f_seco_alb'], wat_m3mes={k: WAT[k]['m3mes'] for k in WAT}, grj_m2=LAND['GRJ']*1e4,
             agua_act={a: A[a].get('agua', 0.0) for a in S.AK if A.get(a) and A[a].get('agua')}, riego=['CAC', 'HUE', 'FRU', 'TIL', 'PLA'])
out = dict(nombre=nombre, avi=avik, canas=canas, flujos=flujos, matriz=matriz, econ_act=econ_act, conciliacion=conc, fuentes=fuentes, avi_mod=AVI[avik], mensual={k: [round(float(x)) for x in v] for k, v in C.items()}, mes_max=mes+1, acum_min=float(ac.min()), dif_control=dif,
           partidas=[dict(e, n=(A[e['k']]['n'] if e['k'] in A else FIX[e['k']]['n'] if e['k'] in FIX else WAT[e['k']]['n'] if e['k'] in WAT else COMN_[e['k']] if e['k'] in COMN_ else 'Otros movimientos de inversión'),
                          v=[round(x) for x in e['v']], ct=[round(x) for x in e['ct']]) for e in part.values()],
           ventas_producto={p: [round(x) for x in v] for p, v in ventas_p.items()}, ventas_grupo={g: [round(x) for x in v] for g, v in vg.items()}, costos_grupo={g: [round(x) for x in v] for g, v in cg.items()},
           Ly={a: [round(x, 5) for x in v] for a, v in Ly.items()}, fisico=fis, precios=precios, agua_param=aguap,
           unidades={a: dict(ub=UB.get(a), n=A[a]['n'], u=A[a].get('u', ''), inv=A[a]['inv'], wcu=v11.WCU.get(a, 0.0), cost=A[a]['cost'], jor=A[a].get('jor', 0), invj=A[a].get('invj', 0), vida=A[a].get('vida'), land=A[a]['land'], agua=A[a].get('agua', 0), maiz=A[a].get('maiz', 0), out=A[a].get('out', {})) for a in S.AK if a in A},
           fix={k: dict(n=FIX[k]['n'], c=FIX[k]['c'], vida=FIX[k].get('vida'), req=FIX[k]['req']) for k in FIX}, wat={k: dict(n=WAT[k]['n'], c=WAT[k]['c'], m3mes=WAT[k].get('m3mes'), vida=WAT[k].get('vida')) for k in WAT},
           R25={k: [round(float(x)) for x in np.array(R[k])] for k in ('ventas', 'evitado', 'costos', 'mo_contratada', 'estructura', 'coord', 'inversion', 'reposicion', 'jornales', 'jor_contratados', 'caja_unidad', 'aporte', 'maiz_prod', 'maiz_uso', 'maiz_comp', 'maiz_vend')},
           G=dict(jornal=G['jornal'], imprev=G['imprev'], p_maiz_c=G['p_maiz_c'], p_maiz_v=G['p_maiz_v'], adm_fijo=G.get('adm_fijo', 0.0), adm_frac=G.get('adm_frac', 0.0), adm_orden=G.get('adm_orden', 0.0)))
# ---- huerta y frutales por especie y suero en las dietas porcinas (11/12/2026)
import agro16 as AG, suero16 as SU
Yr = slice(15, 25)
ag = d.get('ag16') or {}
agro = dict(especies={p: dict(casa_mes=[round(float(x), 1) for x in np.array(v['casa'])[Yr].mean(0)], venta_mes=[round(float(x), 1) for x in np.array(v['venta'])[Yr].mean(0)],
                              perdida_mes=[round(float(x), 2) for x in np.array(v['perdida'])[Yr].mean(0)], dem_mes=[round(float(x), 1) for x in np.array(v['dem'])[Yr].mean(0)],
                              perdida_anual=[round(float(x), 2) for x in np.array(v['perdida']).sum(1)[:NYr]], casa_anual=[round(float(x), 2) for x in np.array(v['casa']).sum(1)[:NYr]],
                              casa_dic=[round(float(x), 2) for x in np.array(v['casa'])[:NYr, 11]], dem_anual=[round(float(x), 2) for x in np.array(v['dem']).sum(1)[:NYr]],
                              casa_max_exceso=round(float(np.max(np.array(v['casa']) - np.array(v['dem']))), 4))
                      for p, v in ag.items()},
            fru_ha=[round(float(x), 3) for x in L['FRU'][:NYr]], fru_nuevas=[round(float(x), 3) for x in (list(pl['b'].get('FRU', [])) + [0.0] * NYr)[:NYr]],
            hue_ha=[round(float(x), 3) for x in L['HUE'][:NYr]])
s16 = d.get('s16')
suero = None
if s16 is not None:
    suero = {k: r20(s16[k]) for k in ('leche', 'queso_kg', 'generado', 'perdida', 'disponible', 'usado', 'no_usado', 'dmaiz', 'dresto', 'ahorro', 'costo', 'jornales', 'inversion', 'cerdos', 'dias')}
    suero['uso_cat'] = {c: r20(np.array(v).sum(1)) for c, v in s16['uso'].items()}
    suero['mes_disp'] = [round(float(x)) for x in np.array(s16['disp_mes'])[Yr].mean(0)]; suero['mes_uso'] = [round(float(x)) for x in np.array(s16['mes'])[Yr].mean(0)]
    suero['mes_uso_anios'] = {str(2027 + y): [round(float(x)) for x in s16['mes'][y]] for y in range(NYr)}
    suero['mes_disp_anios'] = {str(2027 + y): [round(float(x)) for x in s16['disp_mes'][y]] for y in range(NYr)}
    # comparación de raciones por categoría con el suero medio por animal y día de cada año
    cur = G['suero16']['curvas']; f_ = G['suero16']['f']; comp = {}
    for c in cur:
        dias = np.array(s16['cerdos']) * SU.CAT[c]['dias'] * f_
        w = np.divide(np.array(s16['uso'].get(c, np.zeros((NY, 12)))).sum(1), dias, out=np.zeros(NY), where=dias > 1e-9)
        filas = []
        for y in range(NYr):
            b0 = cur[c]['base']; r1 = SU.racion(c, float(w[y]), G['suero16']['tec'], G['p_maiz_c']) if w[y] > 1e-6 else b0
            filas.append(dict(W=round(float(w[y]), 3), dias=round(float(dias[y])), base={k: round(float(v), 4) for k, v in b0['kg'].items()}, suero={k: round(float(v), 4) for k, v in r1['kg'].items()},
                              costo0=round(b0['costo'], 4), costo1=round(r1['costo'], 4), ms0=round(b0['ms'], 4), ms1=round(r1['ms'], 4), em0=round(b0['em']), em1=round(r1['em']),
                              pb0=round(b0['pb'], 2), pb1=round(r1['pb'], 2), lys0=round(b0['lys'], 4), lys1=round(r1['lys'], 4)))
        comp[c] = dict(wmax=cur[c]['wmax'], tramos=[{k: round(float(v), 4) for k, v in tr.items()} for tr in cur[c]['tramos']], anios=filas)
    suero['comparacion'] = comp
    suero['param'] = dict(imp=G['imprev'], pmc=G['p_maiz_c'], jornal=G['jornal'], km_dia=SU.LOG['km_dia'], usd_dia=SU.LOG['usd_dia'], usd_km=G['suero16']['usd_km'], f=G['suero16']['f'])
out['agro16'] = agro; out['suero16'] = suero
if d.get('com'):
    import comercial17 as C17
    ra = lambda v: round(float(v), 2)
    anios = []
    for y in range(NYr):
        o = d['com'][y]; xs = {}
        for (p, c, l), q in o['x'].items():
            pz = C17.matriz  # noqa
            prc = S6.COM17['M'][p]['precios'][c][C17.LX[l]['clase'] if l != 'FIN' else 'pueblo']
            xs[f'{p}|{c}|{l}'] = [ra(q), ra(q*prc), ra(prc)]
        anios.append(dict(anio=2027+y, x=xs, canal={k: ra(v) for k, v in o['ing_canal'].items()}, loc={k: ra(v) for k, v in o['ing_loc'].items()},
                          costos={k: ra(v) for k, v in o['costos'].items()}, personal=o['personal'], costo_personal={k: ra(v) for k, v in o['costo_personal'].items()},
                          inversion={k: ra(v) for k, v in o['inversion'].items()}, reposicion={k: ra(v) for k, v in o['reposicion'].items()},
                          cxc=ra(o['cxc']), stock=ra(o['stock']), ctc=ra(R['ctc'][y]), km_propio=ra(o['km_propio']), km_flete=ra(o['km_flete']),
                          viajes={l: [ra(a), ra(b)] for l, (a, b) in o['viajes'].items()}, clientes={f'{c}|{l}': ra(v) for (c, l), v in o['clientes'].items()},
                          locales=o['locales'], camiones=o['camiones'], sin_vender={p: ra(v) for p, v in o['sin_vender'].items() if v > 0.5},
                          merma={p: ra(v) for p, v in o['merma'].items() if v > 0.01}, fte=ra(o['fte']), costo_total=ra(sum(o['costos'].values()) + sum(o['costo_personal'].values()))))
    out['comercial'] = dict(anios=anios, apertura={l: 2027+y0 for l, y0 in d['com_estado'].abiertos.items()}, camiones_compra=[2027+y0 for y0 in d['com_estado'].camiones])
json.dump(out, open(os.environ.get('SSEE_WEB', '/home/claude/v132/web') + '/%s.json' % nombre, 'w'), default=float)
print(nombre, 'control', round(dif, 3), 'mes', mes+1, 'min', round(ac.min()), 'ext', round(r['ext']), 'partidas', len(part), 'grupos ventas', list(vg.keys()))
