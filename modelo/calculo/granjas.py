import os
import os, sys, json, copy
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
None
None
import modelo as M
import porcinos as CE, aves_nucleo as AV, bovinos as BO
import escala_porcina as ES, granja_porcina as GJ
import cria_bovina as BC
from param_granjas import v, P
S = M.S
G = S.G
NY = 25
ORIGEN_A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'datos', 'plan_A_h20.json')))
SALIDA = os.path.join(AQUI, 'salidas', 'planes')
os.makedirs(SALIDA, exist_ok=True)
UNIT = {'UMZ': dict(n='Maíz para la ración pecuaria de C', u='kg', maiz=1.0), 'UCO': dict(n='Costos pecuarios de C sin maíz', u='USD', cost=1.0), 'UJO': dict(n='Jornales pecuarios de C', u='jornal', jor=1.0), 'UAG': dict(n='Agua pecuaria de C', u='m³ por mes', agua=1.0), 'UPC': dict(n='Carne de cerdo de C', u='kg', out=dict(cerdo=1.0)), 'UPH': dict(n='Huevos de mesa de C', u='cubeta', out=dict(huevo=1.0)), 'UPP': dict(n='Carne de ave de C', u='kg', out=dict(pollo=1.0)), 'UPL': dict(n='Leche, sin uso en el plan', u='L', out=dict(leche=1.0)), 'UPG': dict(n='Venta de terneros y descarte de C', u='USD', out=dict(ganado=1.0)), 'ULS': dict(n='Silvopastura de C', u='ha', land=('SEC', 1.0)), 'ULL': dict(n='Pasto de corte de C', u='ha', land=('LAD', 1.0)), 'ULG': dict(n='Techo de granjas de C', u='ha', land=('GRJ', 1.0)), 'UI12': dict(n='Instalaciones de cerdos y aves de C', u='USD', inv=1.0, vida=12, repo=0.6, invj=10.0 / 1540.66), 'UI6': dict(n='Incubadoras de C', u='USD', inv=1.0, vida=6, repo=1.0), 'UI8': dict(n='Picadora de forraje de C', u='USD', inv=1.0, vida=8, repo=1.0), 'UI10': dict(n='Pasturas y cercos de C', u='USD', inv=1.0, vida=10, repo=0.5), 'UI20': dict(n='Corral y sala de ordeño de C', u='USD', inv=1.0, vida=20, repo=0.7), 'UI30': dict(n='Sitio de granjas y acceso de C', u='USD', inv=1.0, vida=30, repo=0.7), 'UIAN': dict(n='Animales fundadores de C', u='USD', inv=1.0, vida=99, repo=0.0)}

def registra():
    base = dict(n='', u='', land=(None, 0), inv=0.0, invj=0.0, vida=99, repo=0.0, cost=0.0, jor=0.0, mes=np.full(12, 1 / 12.0), agua=0.0, maiz=0.0, out={}, ramp=[1], mult=(1, 1, 1), N=0, fert=0)
    for a, d in UNIT.items():
        S.A[a] = dict(base, **d)
        if a not in S.AK:
            S.AK.append(a)
        S.FAM[a] = 'U'
    if 'U' not in S.FAMK:
        S.FAMK.append('U')
    M.PROPUESTAS['C'] = dict(plan=os.path.join(SALIDA, 'C.json'), tope=1000000000.0, nombre='Reproducción propia y autoabastecimiento')

def _producto_pie():
    S.PROD['cerdo_pie'] = dict(n='Cerdo en pie', u='kg', dem=0, pa=0, s1=(0, 0), s2=None)
    if 'cerdo_pie' not in S.PK:
        S.PK.append('cerdo_pie')
    if S.COM17:
        import plan_a
        fp = ((plan_a.E or {}).get('st') or {}).get('f_precio', 1.0)
        pr = v('c_valor_lb') * v('lb_kg') * fp
        S.COM17['M']['cerdo_pie'] = dict(precios={'ORI': {'pueblo': pr, 'ciudad': pr}}, fuente='Orden: cerdo en pie USD 1,00 a 1,50 por libra', cert='relevado')
        import comercial_a as C17
        C17.P.setdefault('cap_ori', {})
        S.PROD['cerdo_pie_m'] = dict(n='Cerdo en pie a comerciantes', u='kg', dem=0, pa=0, s1=(0, 0), s2=None)
        if 'cerdo_pie_m' not in S.PK:
            S.PK.append('cerdo_pie_m')
        prm = v('e_precio_pie_m') * v('lb_kg') * fp * G.get('granjas_f_precio_pie', 1.0)
        S.COM17['M']['cerdo_pie_m'] = dict(precios={'ORI': {'pueblo': prm, 'ciudad': prm}}, fuente='Cerdo en pie para faenamiento, SIPA y ASPE', cert='referencia')
        S.COM17['M']['cerdo_pie']['precios'] = {'ORI': {'pueblo': pr * G.get('granjas_f_precio_pie', 1.0), 'ciudad': pr * G.get('granjas_f_precio_pie', 1.0)}}
        S.COM17['M']['leche'] = dict(precios={'ORI': {'pueblo': v('b_precio_leche_acopio') * fp, 'ciudad': v('b_precio_leche_acopio') * fp}}, fuente='Precio mínimo de sustentación (MAG)', cert='oficial')
        C17.P['cap_ori'] = dict(C17.P['cap_ori'] or {}, cerdo_pie=v('c_pie_cap'), leche=1000000000.0 if G.get('granjas_acopio') else 0.0)
import plan_a as _PA
_SETUP0 = _PA.setup

def _setup(*a, **k):
    registra()
    r = _SETUP0(*a, **k)
    if G.get('granjas_f_maiz') is not None:
        G['p_maiz_c'] *= G['granjas_f_maiz']
    _producto_pie()
    S.PROD['res'] = dict(n='Carne bovina', u='kg', dem=G.get('granjas_res_kg', 7.0), pa=G.get('granjas_res_precio', 3.5 * 2.20462), s1=(0, 0), s2=None)
    if 'res' not in S.PK:
        S.PK.append('res')
    return r
_PA.setup = _setup
registra()
UNIT['UPV'] = dict(n='Cerdos en pie de C', u='kg vivo', out=dict(cerdo_pie=1.0))
UNIT['UPM'] = dict(n='Cerdos en pie de C a comerciantes y faenadores', u='kg vivo', out=dict(cerdo_pie_m=1.0))
UNIT['UIEQ'] = dict(n='Equipos de la granja porcina de C', u='USD', inv=1.0, vida=10, repo=1.0)
UNIT['UIPL'] = dict(n='Galpón y silos de la planta de balanceado de C', u='USD', inv=1.0, vida=20, repo=0.5)
UNIT['ULG2'] = dict(n='Techo del segundo sitio de granjas de C', u='ha', land=('GR2', 1.0))
UNIT['UIEF'] = dict(n='Biodigestor y lagunas de efluentes de C', u='USD', inv=1.0, vida=20, repo=0.5)
UNIT['URS'] = dict(n='Carne bovina propia para la casa', u='kg', out=dict(res=1.0))
UNIT['UIFR'] = dict(n='Freezer para la carne bovina', u='USD', inv=1.0, vida=10, repo=1.0)
UNIT['UQS'] = dict(n='Queso fresco, sin uso en el plan', u='lb', out=dict(queso=1.0))
registra()
PROD_Q_DEM = float(S.PROD['queso']['dem'])
_A_CARGADO = M.carga('A')
DIETA = {}

def dietas():
    if DIETA:
        return DIETA
    cur = G['suero']['curvas']
    for k, kk in (('gest', 'gestacion'), ('crec', 'crecimiento'), ('eng', 'terminacion')):
        b = cur[kk]['base']
        DIETA[k] = (float(b['maiz']) / float(b['seco']), float(b['resto']) / float(b['seco']))
    tot = 294 + 136 + 22.6
    DIETA['pol'] = (294 / tot, (136 * 0.7054673721340388 + 22.6 * 2.5) / tot)
    DIETA['pon'] = (0.6, 0.25 * 0.7054673721340388 + 0.09 * 0.12 + 0.06 * 2.5)
    return DIETA

def personas():
    return S.personas() * G['pres']

def anual(x):
    return np.asarray(x, float)[:300].reshape(25, 12).sum(1)

def pico(x):
    return np.asarray(x, float)[:300].reshape(25, 12).max(1)

def costo_m2_cerdo():
    r = CE.simular({})
    cerdos = anual(r['faenados'])[12:20].mean()
    unidades = cerdos / 10.0
    return unidades * float(_A_CARGADO[1] and S.A['CEC']['inv']) / float(pico(r['m2'])[12:20].mean())
CM2 = costo_m2_cerdo()
SEC_U = S.G['poc_sec']['m2_sec'] / S.G['poc_sec']['m2_lote']
CFG0 = dict(cerdos=dict(m_compra=15, prenada=False, servicio='mixto', madres1=7, madres2=12), pollos=dict(inicio=None, secciones=(1, 2, 3), cada=2, fuente='ps', max_unidades=604.5), aves=dict(gallinas_obj=120), bovinos=dict(fundadores=0, tope_uba=None), bovinos_activo=True, aves_activo=True, cerdos_activo=True, chorizo_desde=2037, frac_chorizo=0.8, cerdo_pie_hasta=2036, quesera_desde=None, leche_venta=False, srv_fijo={'PPG': 2036, 'JIP': 2037, 'PAJ': 2037}, locales={'JIP': 2037}, sit2_mes=None, sitio_pleno=None, pollos_mercado=None, gap_a=False, bov2=None, queseria=None, suero=False, leche_cerdos=False, escala=None, cria=None)

def oferta_v2(b2):
    yl = b2.get('lote_desde', 2027) - 2027
    ys = b2.get('sec_desde', 2027) - 2027
    util_ha = v('n_ha_lote') * b2.get('util', v('n_util'))
    corte_ha = min(b2.get('ha_corte', 0.0), util_ha)
    lote_ha = min(b2.get('ha_lote', util_ha), util_ha - corte_ha) if b2.get('nuevo', True) else 0.0
    corte_ha = corte_ha if b2.get('nuevo', True) else 0.0
    sec_ha = b2.get('sec_ha', 0.0)
    lote = np.zeros(NY)
    sec = np.zeros(NY)
    corte = np.zeros(NY)
    lote[yl:] = lote_ha
    if b2.get('ha_serie') is not None:
        lote = np.array([min(util_ha, float(h)) for h in b2['ha_serie']] + [min(util_ha, float(b2['ha_serie'][-1]))] * (NY - len(b2['ha_serie'])))[:NY]
    corte[yl:] = corte_ha
    sec[ys:] = sec_ha
    ap_l = v('n_aprov_rotativo') if b2.get('rotativo', True) else v('b_aprovechamiento')
    ap_s = v('b_aprovechamiento')
    ofe = np.zeros(NY)
    for y in range(NY):
        ofe[y] = (lote[y - 1] if y >= 1 else 0.0) * ap_l + (sec[y - 1] if y >= 1 else 0.0) * ap_s
    corte_ef = np.concatenate([[0.0], corte[:-1]])
    return (list(ofe), dict(lote=lote, sec=sec, corte=corte, corte_ef=corte_ef, util_ha=util_ha))

def capacidad_bovina(bcfg, pe):
    hi, lo = (60.0, 1.0)
    best = lo
    for _ in range(18):
        mid = 0.5 * (hi + lo)
        r = BO.simular(dict(bcfg, tope_uba=mid), pe)
        if anual(r['deficit']).max() <= 1.0:
            best, lo = (mid, mid)
        else:
            hi = mid
    return best
CANAL_ANT = None

def canal_anterior():
    global CANAL_ANT
    if CANAL_ANT is None:
        cc = dict(CFG0['cerdos'], prenada=False, m_compra=15, genetica='rotacional', umbral_verraco=2, ia_nuevo=False)
        r = CE.simular(dict(cc, mes_sitio2=156, madres2=cc['madres2']))
        CANAL_ANT = anual(r['faenados'])
    return CANAL_ANT

def _mes_default(total_y, tipo):
    out = np.zeros(300)
    for y in range(1, NY):
        o = y * 12
        if tipo == 'inv':
            out[o:o + 3] = total_y[y] / 3.0
        else:
            out[o:o + 12] = total_y[y] / 12.0
    return out

def _bloque_escala(c, r, f, dt, U, ra):
    e = c['escala']
    poc_m2 = float(U.max()) * S.A['POC']['land'][1] * 10000.0 if U.sum() > 0 else 0.0
    if ra is not None:
        poc_m2 += float(pico(ra['m2']).max())
    if c['pollos'].get('fuente', 'ps') == 'ps' and c['pollos'].get('inicio') is not None:
        poc_m2 += 0.0
    g = GJ.evaluar(r, e.get('granja'), poc_m2=np.full(NY, poc_m2), p_maiz=G['p_maiz_c'], dieta=dt)
    m = g['m']
    A = anual
    vend_m = m['vendidos']
    kg_m = m['kg_mercado']
    proc = np.zeros(NY)
    pr_cfg = e.get('proc', 'anterior')
    if pr_cfg == 'anterior':
        y0 = min(c['srv_fijo'].values()) - 2027
        proc[y0:] = canal_anterior()[y0:]
    elif isinstance(pr_cfg, dict):
        y0 = pr_cfg['desde'] - 2027
        proc[y0:] = pr_cfg['cerdos']
    auto = np.zeros(NY)
    if e.get('auto_desde') is not None:
        ya = e['auto_desde'] - 2027
        dem = S.PROD['cerdo']['dem'] * np.asarray(personas(), float)[:NY]
        auto[ya:] = np.ceil(dem[ya:] / v('c_canal'))
    vend_y = A(vend_m)
    proc = np.minimum(proc + auto, vend_y)
    frac = np.where(vend_y > 0, proc / np.maximum(vend_y, 1e-09), 0.0)
    canal_kg = proc * v('c_canal')
    vivo_y = A(kg_m) * (1 - frac) + A(m['kg_desc_eq'])
    loc = np.minimum(vivo_y, g['y']['kg_loc'].max() if False else e.get('cap_local', v('c_pie_cap')))
    loc = np.minimum(vivo_y, e.get('cap_local', v('c_pie_cap')))
    f['UPV'] += loc
    f['UPM'] += vivo_y - loc
    f['UPC'] += canal_kg
    G['granjas_camal'] = list(proc)
    G['granjas_cerdos'] = list(vend_y)
    ych = c['chorizo_desde'] - 2027 if c.get('chorizo_desde') is not None else None
    chorizo = None
    if ych is not None and pr_cfg == 'anterior':
        chp = np.zeros(NY)
        base = canal_anterior() * v('c_canal')
        chp[ych:] = base[ych:] * c['frac_chorizo'] / 1200.0
        chorizo = np.floor(chp * 10) / 10.0
    f['UMZ'] += A(m['mz'])
    usd_m = m['resto'] + m['alim_compra'] + m['creep'] + m['san'] + m['energia'] + m['ia'] + m['mant'] + m['efl_op'] + m['reposicion'] + m['lechones'] + m['verracos'] + m['licencia']
    f['UCO'] += A(usd_m)
    f['UJO'] += A(m['jor'])
    f['UAG'] += A(m['agua']) / 12.0
    f['UI12'] += A(m['galpon'])
    f['UIEQ'] += A(m['equipo'])
    f['UIPL'] += A(m['planta'])
    f['UIEF'] += A(m['efluentes'])
    f['UI30'] += A(m['sitio'])
    f['UIAN'] += A(m['fundadores'])
    sem_ = g['sem']
    m2_y = np.array([sem_['m2'][ES.MES // 12 == y].max() if (ES.MES // 12 == y).any() else 0.0 for y in range(NY)])
    m2_y = np.maximum.accumulate(m2_y)
    cap_grj = max(0.0, v('e_techo')['GRJ'] - poc_m2)
    grj = np.minimum(m2_y, cap_grj)
    gr2 = m2_y - grj
    f['ULG'] = f['ULG'] + grj / 10000.0
    f['ULG2'] = gr2 / 10000.0
    pm = G['p_maiz_c']
    inv_m = m['galpon'] + m['equipo'] + m['planta'] + m['efluentes'] + m['sitio'] + m['fundadores']
    cos_m = usd_m + m['mz'] * pm
    prm = v('e_precio_pie_m') * v('lb_kg') * G.get('granjas_f_precio_pie', 1.0)
    ven_m = (kg_m * (1 - np.repeat(frac, 12)) + m['kg_desc_eq']) * prm
    adj = np.zeros(300)
    adj -= inv_m - _mes_default(A(inv_m), 'inv')
    adj -= cos_m - _mes_default(A(cos_m), 'op')
    adj += ven_m - _mes_default(A(ven_m), 'op')
    adj[:12] = 0.0
    pago = int(e.get('pago_meses', 0))
    if pago > 0:
        comp = m['resto'] + m['creep'] + m['san'] + m['energia']
        sh = np.concatenate([np.zeros(pago), comp[:-pago]])
        adj += comp - sh
    lag = int(e.get('cobro_meses', 0))
    if lag > 0:
        sh = np.concatenate([np.zeros(lag), ven_m[:-lag]])
        adj += sh - ven_m
    G['granjas_ajuste_m'] = adj
    y_pl = None if g['hitos']['w_planta'] is None else int(ES.MES[g['hitos']['w_planta']] // 12)
    return dict(g=g, proc=proc, auto=auto, canal_kg=canal_kg, vivo=vivo_y, loc=loc, chorizo=chorizo, y_planta=y_pl, m2=m2_y, grj=grj, gr2=gr2, poc_m2=poc_m2, cap_grj=cap_grj, adj=adj)

def _cm3(plan, esc='esperado', meses=36, **kw):
    r = _CM_BASE(plan, esc=esc, meses=meses, **kw)
    adj = G.get('granjas_ajuste_m')
    if adj is None or not (isinstance(plan, dict) and plan.get('granjas_nueva')):
        return r
    un = np.array(r['unidad'], float)
    ap = np.array(r['aporte'], float)
    n = min(len(un), len(adj))
    un[:n] += adj[:n]
    ap[:n] += adj[:n]
    return dict(r, unidad=un, aporte=ap, acum_unidad=np.cumsum(un), acum_aporte=np.cumsum(ap), nec_caja_unidad=float(-min(0.0, np.cumsum(un).min())), nec_caja=float(-min(0.0, np.cumsum(ap).min())))
_CM_BASE = M.caja_mensual_c
for _m in list(M.MODS_CM) + [M.S, M.L]:
    _m.caja_mensual = _cm3
CRIA_CACHE = {}

def _bloque_cria(cc, f):
    import json as _j
    clave = _j.dumps(cc, sort_keys=True, default=str)
    r = CRIA_CACHE.get(clave)
    if r is None:
        r = BC.simular(par=cc.get('par'), pol=cc.get('pol'), R=cc.get('R', 300), semilla=cc.get('semilla', 1))
        CRIA_CACHE[clave] = r
    a = r['par']
    p = r['pol']
    A = BC.anual
    uba_y = np.asarray(r['uba']).reshape(NY, 12).mean(1)
    hay = np.asarray(r['stock_ini']).reshape(NY, 12).mean(1) > 0.05
    faenas = A(r['faena_novillo']) + A(r['faena_vaquillona']) + A(r['faena_vaca'])
    costo_faena = sum(a['faena'].values())
    f['URS'] += A(r['carne_cons'])
    f['UPG'] += A(r['venta_usd']) + A(r['toro_venta']) * a['peso_toro'] * BC.LBK * a['precio_adulto']
    usd = uba_y * (a['san'] + a['sal']) + A(r['servicios_ia']) * a['ia_usd'] + A(r['montas']) * a['monta_usd'] + faenas * costo_faena + A(r['ensilado']) * a['silo_usd'] + A(r['supl_usd'])
    util_ha = r['util_ha']
    mej = np.asarray(r['mejora_ha'])
    y_fr = int(np.argmax(faenas > 0.01)) if faenas.sum() > 0 else None
    fr = np.zeros(NY)
    if y_fr is not None:
        fr[y_fr:] = 1.0
        f['UIFR'][y_fr] += a['freezer_usd']
    usd += mej * a['usd_ha'] + fr * a['freezer_kwh_dia'] * 365 * a['kwh_usd']
    f['UCO'] += usd
    jor = hay * a['jor_fijo'] * 365 + BC.fin_anio(r['vacas']) * a['jor_vaca'] + mej * a['jor_ha'] + A(r['ensilado']) * a['silo_jor'] + faenas * a['jor_faena']
    dm = np.diff(np.concatenate([[0.0], mej]))
    jor += np.maximum(dm, 0) * a['jor_establecer']
    f['UJO'] += jor
    f['UAG'] += A(r['agua_m3']) / 12.0
    f['UI10'] += np.maximum(dm, 0) * v('n_establecer')
    obras = cc.get('obras', {})
    for k_, (anio, usd_) in obras.items():
        y_ = anio - 2027
        if k_ in ('reparacion', 'agua'):
            f['UI10'][y_] += usd_
        elif k_ in ('corral', 'tranqueras'):
            f['UI20'][y_] += usd_
        elif k_ == 'division':
            f['UI8'][y_] += usd_
    f['UIAN'] += A(r['toro_compra']) * a['toro_usd']
    return dict(r=r, faenas=faenas, usd=usd, jor=jor)

def construye(cfg=None, nombre='C', guardar=True, demog=None):
    c = copy.deepcopy(CFG0)
    for k, val in (cfg or {}).items():
        if isinstance(val, dict) and isinstance(c.get(k), dict) and (k not in ('srv_fijo', 'locales')):
            c[k].update(val)
        else:
            c[k] = val
    pe = personas()
    dt = dietas()
    if demog is None:
        demog = {}
        demog['cerdos'] = CE.simular(dict(c['cerdos'], mes_sitio2=c['sit2_mes'], madres2=c['cerdos']['madres2'] if c['sit2_mes'] is not None else 0)) if c['cerdos_activo'] and (not c.get('escala')) else None
        demog['escala'] = ES.simular(c['escala']['plantel']) if c.get('escala') else None
        demog['aves'] = AV.simular(dict(c['aves'], carne_mes=c['pollos_mercado']) if c['pollos_mercado'] else c['aves'], pe) if c['aves_activo'] else None
        if c['bovinos_activo'] and c.get('bov2'):
            b2 = c['bov2']
            bc = dict(c['bovinos'], leche_venta=c['leche_venta'])
            bc['ofe_serie'], c['_areas'] = oferta_v2(b2)
            bc['ha_corte'] = c['_areas']['corte_ef']
            q = c.get('queseria')
            if q and q.get('desde') is not None:
                bc['quesera_desde'] = (q['desde'] - 2027) * 12
                cap = q['lote_l'] * q['lotes_sem'] * 52.0 / 12.0
                pe12 = np.repeat(np.asarray(pe, float)[:25], 12)
                casa_l = v('q_rend') * PROD_Q_DEM * pe12 / v('lb_kg') / 12.0
                y_venta = min(c['srv_fijo'].values()) - 2027 if q.get('venta', True) else 99
                bc['queso_cap'] = np.array([cap if mm // 12 >= y_venta else min(cap, casa_l[mm]) for mm in range(300)])
            for kk in ('genetica', 'l_extra', 'f_lact', 'f_pasto', 'f_prenez', 'f_mort', 'f_intervalo', 'retraso_parto', 'f_leche', 'm_fundadores', 'm_fundadores_tipo'):
                if kk in b2:
                    bc[kk] = b2[kk]
            if bc.get('tope_uba') is None:
                bc['tope_uba'] = capacidad_bovina(bc, pe)
            demog['bovinos'] = BO.simular(bc, pe)
            demog['bovinos']['tope'] = bc['tope_uba']
        elif c['bovinos_activo']:
            bc = dict(c['bovinos'], quesera_desde=None if c['quesera_desde'] is None else (c['quesera_desde'] - 2027) * 12, leche_venta=c['leche_venta'])
            if bc.get('tope_uba') is None:
                bc['tope_uba'] = capacidad_bovina(bc, pe)
            demog['bovinos'] = BO.simular(bc, pe)
            demog['bovinos']['tope'] = bc['tope_uba']
        else:
            demog['bovinos'] = None
    rc, ra, rb = (demog['cerdos'], demog['aves'], demog['bovinos'])
    G['granjas_acopio'] = bool(c['leche_venta'])
    f = {k: np.zeros(NY) for k in UNIT}
    inv_det = []
    if rc is not None:
        mz = rc['kg_gest'] * dt['gest'][0] + (rc['kg_lact'] + rc['kg_crec']) * dt['crec'][0] + rc['kg_eng'] * dt['eng'][0]
        usd = rc['kg_gest'] * dt['gest'][1] + (rc['kg_lact'] + rc['kg_crec']) * dt['crec'][1] + rc['kg_eng'] * dt['eng'][1] + rc['kg_creep'] * v('c_usd_creep')
        if rc['cfg'].get('genetica') == 'rotacional' or rc['cfg'].get('ia_nuevo'):
            costo_serv = v('c_ia_dosis_servicio') * v('c_ia_dosis_precio') + v('c_ia_insumos') + v('c_ia_transporte')
            usd = usd + rc['san'] + rc['servicios_ia'] * costo_serv + rc['compras_verracos'] * v('c_precio_verraco_duroc')
        else:
            usd = usd + rc['san'] + rc['servicios_ia'] * v('c_costo_ia') + rc['compras_verracos'] * v('c_precio_verraco')
        f['UMZ'] += anual(mz)
        f['UCO'] += anual(usd)
        f['UJO'] += anual(rc['jor'])
        f['UAG'] += anual(rc['agua_m3']) / 12.0
        pie_hasta = c.get('cerdo_pie_hasta')
        vivo = anual(rc['faenados'] * 100.0 + rc['descarte_cerdas'] * 200.0 * 0.8 + rc['descarte_verracos'] * 230.0 * 0.8)
        canal = anual(rc['canal'])
        msk = np.array([pie_hasta is not None and 2027 + y <= pie_hasta for y in range(NY)])
        f['UPV'] += np.where(msk, vivo, 0.0)
        f['UPC'] += np.where(msk, 0.0, canal)
        cf = rc['cfg']
        pr = v('c_precio_cerda') * (1 + (v('c_extra_prenada') if cf['prenada'] else 0.0))
        f['UIAN'] += anual(rc['compras_cerdas']) * pr
        G['granjas_camal'] = list(np.where(msk, 0.0, anual(rc['faenados'] + rc['descarte_cerdas'] + rc['descarte_verracos'])))
        G['granjas_cerdos'] = list(anual(rc['faenados']))
        m2 = pico(rc['m2'])
        inv_det.append(('cerdos_m2', m2))
    else:
        G['granjas_camal'] = None
        G['granjas_cerdos'] = None
    if ra is not None:
        mz = ra['kg_pon'] * dt['pon'][0] + ra['kg_pol'] * dt['pol'][0]
        usd = ra['kg_pon'] * dt['pon'][1] + ra['kg_pol'] * dt['pol'][1] + ra['san'] + ra['compras_gallos'] * v('a_precio_gallo') + ra['compras_pollitos'] * v('a_precio_pollito_dp')
        f['UMZ'] += anual(mz)
        f['UCO'] += anual(usd)
        f['UJO'] += anual(ra['jor'])
        f['UAG'] += anual(ra['agua_m3']) / 12.0
        f['UPH'] += anual(ra['huevos_mesa']) / 30.0
        f['UPP'] += anual(ra['canal'])
        G['granjas_aves'] = True
        inv_det.append(('aves_m2', pico(ra['m2'])))
        inc = anual(ra['incubadoras']) * v('a_incubadora')['usd']
        f['UI6'] += inc
    else:
        G['granjas_aves'] = False
    if rb is not None:
        f['UCO'] += anual(rb['san'])
        f['UJO'] += anual(rb['jor'])
        f['UAG'] += anual(rb['agua_m3']) / 12.0
        f['UPL'] += anual(rb['leche_casa'] + rb['leche_queso'] + rb['leche_venta'])
        f['UPG'] += anual(rb['usd_ventas'])
        f['UIAN'] += anual(rb['compras']) * v('b_precio_vientre')
    U = np.zeros(NY)
    pc = c['pollos']
    if pc.get('inicio') is not None:
        y0 = pc['inicio'] - 2027
        sec_u = SEC_U
        for i, ns in enumerate(pc['secciones']):
            yy = y0 + i * pc['cada']
            if yy < NY:
                U[yy:] = min(pc['max_unidades'], ns * sec_u)
        if pc.get('fuente', 'ps') == 'ps':
            C = U * 100.0
            pich = v('ps_huevos') * v('ps_fertilidad') * v('ps_nacimiento')
            nps = C / pich / (1 - v('ps_mort_cria'))
            huevos = C / (v('ps_fertilidad') * v('ps_nacimiento'))
            adel = np.concatenate([nps[1:], nps[-1:]])
            dtp = dt['pon']
            kg_cria = adel * v('ps_kg_cria') * (1 + v('ps_machos'))
            kg_post = nps * (1 - v('ps_mort_cria')) * v('ps_kg_postura') * (1 + v('ps_machos'))
            f['UMZ'] += (kg_cria + kg_post) * dtp[0]
            f['UCO'] += (kg_cria + kg_post) * dtp[1] + adel * (v('ps_precio') * (1 + v('ps_machos')) + v('ps_san')) + C * v('ps_san_pollito') + huevos * v('ps_usd_huevo') - C * v('pb_motor')
            f['UJO'] += adel * v('ps_jor_ave') + huevos * v('ps_jor_huevo')
            f['UAG'] += nps * 1.11 * 0.3 * 30.4 / 1000.0 * 1.2
            m2ps = np.maximum.accumulate(np.ceil(np.maximum(nps, adel) * 1.17 * (1 + v('ps_machos')) * v('ps_m2') / 10.0) * 10.0)
            f['UI12'] += np.diff(np.concatenate([[0.0], m2ps])) * 105.1
            ninc = np.maximum.accumulate(np.ceil(huevos / 12.0 / (v('a_incubadora')['huevos'] * v('a_inc_ciclos_mes')) - 1e-09))
            f['UI6'] += np.diff(np.concatenate([[0.0], ninc])) * v('a_incubadora')['usd']
            f['ULG'] = f['ULG'] + m2ps / 10000.0
    k_cria = None
    if c.get('cria'):
        k_cria = _bloque_cria(c['cria'], f)
    G['granjas_ajuste_m'] = None
    if c.get('escala'):
        k_esc = _bloque_escala(c, demog['escala'], f, dt, U, ra)
    else:
        k_esc = None
    yrs = np.arange(NY)
    m2c = dict(inv_det).get('cerdos_m2', np.zeros(NY))
    m2a = dict(inv_det).get('aves_m2', np.zeros(NY))
    cm2 = CM2
    cap_c = np.maximum.accumulate(np.ceil(m2c / 10.0) * 10.0)
    cap_a = np.maximum.accumulate(np.ceil(np.maximum(0.0, m2a - 0.25 * v('a_cap_gallinero')) / 10.0) * 10.0)
    cap_a[0] = 0.0
    dc = np.diff(np.concatenate([[0.0], cap_c]))
    da = np.diff(np.concatenate([[0.0], cap_a]))
    f['UI12'] += dc * cm2 + da * 105.1
    f['ULG'] = f['ULG'] + (cap_c + cap_a) / 10000.0
    feed_mes = None
    if (rc is not None or ra is not None) and (not c.get('escala')):
        tot = np.zeros(300)
        if rc is not None:
            tot += rc['kg_gest'] + rc['kg_lact'] + rc['kg_crec'] + rc['kg_eng']
        if ra is not None:
            tot += ra['kg_pon'] + ra['kg_pol']
        feed_mes = pico(tot)
        cand = []
        if rc is not None:
            cand.append(1)
        if U.sum() > 0:
            cand.append(max(1, int(np.argmax(U > 0)) - 1))
        y1 = min(cand) if cand else None
        if G.get('granjas_sitio_viejo'):
            y1 = 1
        if y1 is not None:
            f['UI30'][y1] += 0.4 * 12000.0 + 0.3 * 6705.0 + 400.0
        else:
            feed_mes = np.zeros(NY)
        yp = c['sitio_pleno']
        if yp is None:
            yp = next((y for y in range(NY) if feed_mes[y] >= 3000.0), None)
        else:
            yp = yp - 2027
        if yp is not None and y1 is not None:
            yp = max(yp, y1)
            f['UI30'][yp] += 0.6 * 12000.0 + 0.7 * 6705.0
        elif y1 is None:
            yp = None
        c['_sitio_pleno'] = None if yp is None else 2027 + yp
    if c['sit2_mes'] is not None:
        f['UI30'][max(1, c['sit2_mes'] // 12 - 1)] += 30000.0
    if rb is not None and c.get('bov2'):
        A_ = c['_areas']
        b2 = c['bov2']
        lote, sec, corte = (A_['lote'], A_['sec'], A_['corte'])
        dl = np.diff(np.concatenate([[0.0], lote]))
        dsec = np.diff(np.concatenate([[0.0], sec]))
        dco = np.diff(np.concatenate([[0.0], corte]))
        f['UI10'] += dl * v('n_establecer') * b2.get('f_establecer', 1.0) + dsec * (v('b_ha_establecer') + v('b_ha_cerco')) + dco * v('b_corte_establecer')
        y_l = next((y for y in range(NY) if lote[y] > 0), None)
        if y_l is not None:
            f['UI10'][y_l] += v('n_reparacion') + v('n_agua') * b2.get('f_agua', 1.0)
            f['UI20'][y_l] += v('n_tranqueras')
            if b2.get('rotativo', True):
                f['UI8'][y_l] += v('n_division')
            f['UJO'][y_l] += v('n_agua_jor')
        f['UJO'] += (dl + dsec + dco) * v('b_ha_jor') + (lote + corte) * v('n_ha_mant')[0] + sec * v('b_ha_mant')[0]
        f['UCO'] += (lote + corte) * v('n_ha_mant')[1] + sec * v('b_ha_mant')[1]
        f['ULS'] = sec.copy()
        c['_lote_uso'] = (lote + corte).tolist()
        f['UI20'][1] += v('b_corral')
        ya = None if rb['cfg'].get('orientacion') == 'cria' else next((y for y in range(NY) if pico(rb['vacas_lact'])[y] >= 2.5), None)
        if ya is not None:
            f['UI20'][max(1, ya)] += v('b_sala_ordeno')
        if not (rb['cfg'].get('orientacion') == 'cria' and b2.get('ha_corte', 0.0) <= 0):
            f['UI8'][1] += v('b_picadora')
        if rb['cfg'].get('genetica') == 'rotacional':
            f['UCO'] += anual(rb['ia_gyr']) * (v('b_costo_ia_gyr') - v('b_costo_ia'))
    elif rb is not None:
        ha = rb['ha_pastura']
        uba = pico(rb['uba'])
        tope = max(rb.get('tope', uba.max()), 1e-06)
        area = np.minimum(ha, np.ceil(np.maximum(0.3 * ha, ha * np.minimum(1.0, uba / tope)) * 2) / 2.0)
        area[0] = min(ha, np.ceil(0.4 * ha * 2) / 2.0)
        area = np.maximum.accumulate(area)
        da = np.diff(np.concatenate([[0.0], area]))
        f['UI10'] += da * (v('b_ha_establecer') + v('b_ha_cerco'))
        f['UJO'] += da * v('b_ha_jor') + area * v('b_ha_mant')[0]
        f['UCO'] += area * v('b_ha_mant')[1]
        f['ULS'] = area
        f['UI20'][1] += v('b_corral')
        ya = None if rb['cfg'].get('orientacion') == 'cria' else next((y for y in range(NY) if pico(rb['vacas_lact'])[y] >= 2.5), None)
        if ya is not None:
            f['UI20'][max(1, ya)] += v('b_sala_ordeno')
        f['UI8'][1] += v('b_picadora')
    k_extra = {}
    q = c.get('queseria')
    if rb is not None and q and (q.get('desde') is not None):
        lq = rb['leche_queso']
        lb_q = lq / v('q_rend') * v('lb_kg')
        f['UQS'] += anual(lb_q)
        lotes = np.ceil(lq / q['lote_l'] - 1e-09)
        f['UJO'] += anual(lotes * v('q_jor_lote'))
        yq = q['desde'] - 2027
        f['UI10'][max(1, yq)] += q['inv']
        act = anual(lq) > 0
        f['UCO'] += anual(lq * v('q_insumos_l')) + act * (q['inv'] * v('q_mant') + v('q_permisos'))
        f['UAG'] += anual(lq * v('q_agua_l') / 1000.0) / 12.0
        k_extra['suero_gen'] = lq * (1 - 1.0 / v('q_rend'))
        k_extra['lotes'] = lotes
    if rc is not None and rb is not None and (c.get('suero') or c.get('leche_cerdos')):
        capm = (rc['crec'] * v('s_max_crec') + rc['eng'] * v('s_max_eng')) * v('dias_mes')
        sg = k_extra.get('suero_gen', np.zeros(300)) if c.get('suero') else np.zeros(300)
        su = np.minimum(sg, capm)
        lsob = rb['leche_sobrante'] if c.get('leche_cerdos') else np.zeros(300)
        lu = np.minimum(lsob, np.maximum(0.0, capm - su))
        kg = su / v('s_l_kg') + lu / v('s_leche_l_kg')
        tot_feed = rc['kg_crec'] + rc['kg_eng']
        kg = np.minimum(kg, 0.25 * tot_feed)
        w_c = np.where(capm > 0, rc['crec'] * v('s_max_crec') * v('dias_mes') / np.maximum(capm, 1e-09), 0.0)
        kgc, kge = (kg * w_c, kg * (1 - w_c))
        f['UMZ'] -= anual(kgc * dt['crec'][0] + kge * dt['eng'][0])
        f['UCO'] -= anual(kgc * dt['crec'][1] + kge * dt['eng'][1])
        f['UJO'] += anual((su + lu) / 100.0 * v('s_jor_100l'))
        yu = next((y for y in range(NY) if anual(su + lu)[y] > 0), None)
        if yu is not None:
            f['UI10'][max(1, yu)] += v('s_inv')
        k_extra.update(suero_usado=su, leche_cerdos=lu, kg_sustituido=kg, cap_suero=capm)
    src = copy.deepcopy(ORIGEN_A)
    pl = src['plan']
    nd = len(pl['b']['GUR'])
    b = pl['b']
    for a in ('POC', 'POB', 'CEC', 'CEK', 'CER', 'CEE', 'CEB', 'LEC', 'GAP', 'GAC', 'GAB', 'CHP', 'CHL', 'CHC', 'CHA'):
        if a == 'GAP' and c.get('gap_a'):
            continue
        if a in b:
            b[a] = [0.0] * nd
    for a in b:
        b[a] = list(b[a]) + [0.0] * (NY - len(b[a]))
    for a in UNIT:
        L_ = np.maximum(0.0, f[a]) if a not in ('UI12', 'UI6', 'UI8', 'UI10', 'UI20', 'UI30', 'UIAN', 'UIEQ', 'UIPL', 'UIEF', 'UIFR') else None
        if L_ is None:
            b[a] = [float(x) for x in f[a]]
        else:
            b[a] = [float(x) for x in np.diff(np.concatenate([[0.0], L_]))]
    if rc is not None and c['chorizo_desde'] is not None and (not c.get('escala')):
        y0 = max(c['chorizo_desde'], (c.get('cerdo_pie_hasta') or 2026) + 1) - 2027
        chp = np.zeros(NY)
        chp[y0:] = f['UPC'][y0:] * c['frac_chorizo'] / 1200.0
        chp = np.floor(chp * 10) / 10.0
        b['CHP'] = [float(x) for x in np.diff(np.concatenate([[0.0], chp]))]
    if rb is not None and c['quesera_desde'] is not None:
        yq = c['quesera_desde'] - 2027
        lq = anual(rb['leche_queso'])
        que = np.zeros(NY)
        que[yq:] = np.ceil(lq[yq:] / 10000.0 * 10) / 10.0
        b['QUE'] = [float(x) for x in np.diff(np.concatenate([[0.0], que]))]
    for k in ('SIT', 'CAM', 'MOL2', 'SALm', 'PIL', 'SIT2', 'MOL'):
        pl['fix'][k] = None
    if U.sum() > 0:
        b['POC'] = [float(x) for x in np.diff(np.concatenate([[0.0], U]))]
        yp_ = int(np.argmax(U > 0))
        pl['fix']['SALm'] = yp_
        pl['fix']['MOL2'] = yp_ if k_esc is None or k_esc['y_planta'] is None else None
    if c.get('escala') and k_esc is not None and (k_esc.get('chorizo') is not None):
        b['CHP'] = [float(x) for x in np.diff(np.concatenate([[0.0], k_esc['chorizo']]))]
    necesita_sala = U.sum() > 0 or any((float(x) > 0 for x in b.get('CHP', []))) or f['UPC'].sum() > 0
    if not necesita_sala and (not G.get('granjas_sitio_viejo')):
        pl['fix']['SALA'] = None
    pl['com']['cerdas_compradas'] = []
    if c.get('escala'):
        pl['granjas_nueva'] = True
    pl['com']['srv_fijo'] = {l: y - 2027 for l, y in c['srv_fijo'].items()}
    pl['com']['locales'] = {l: y - 2027 for l, y in c['locales'].items()}
    src['spec']['nombre'] = nombre
    src['spec']['tope'] = 1000000000.0
    out = dict(spec=src['spec'], plan=pl, origen=None, nombre=nombre)
    path = os.path.join(SALIDA, nombre + '.json')
    out['origen'] = path
    if guardar:
        path = os.path.join(SALIDA, '%s_%d.json' % (nombre, os.getpid()))
        out['origen'] = path
        json.dump(out, open(path, 'w'), default=float)
    return dict(path=path, cfg=c, demog=demog, flujos=f, extra=k_extra, esc=k_esc, cria=k_cria)

def evalua(cfg=None, nombre='C', E_extra=None, mods=None, politica=True, choques=None, demog=None):
    k = construye(cfg, nombre, demog=demog)
    M.PROPUESTAS['C']['plan'] = k['path']
    o = M.evalua('C', E_extra=E_extra, mods=mods, archivo=k['path'], politica=politica, choques=choques)
    o['_k'] = k
    return o

def corto(o):
    r = {kk: o.get(kk) for kk in ('ext', 'vancj', 'e20', 'bind', 'treg', 'evit', 'cobT', 'cob41', 'cob51', 'T41', 'T51', 'emp', 'prim', 'prims', 'madur', 'tir_mon', 'tir_inst', 'fallas')}
    return r
