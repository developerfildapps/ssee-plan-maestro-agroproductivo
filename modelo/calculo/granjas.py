import os
import os, sys, json, copy
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
None
None
import modelo as M
import porcinos as CE, aves_nucleo as AV
import escala_porcina as ES, granja_porcina as GJ
import cria_bovina as BC
from param_granjas import v, P
S = M.S
G = S.G
NY = 25
ORIGEN_A = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'datos', 'plan_A_h20.json')))
SALIDA = os.path.join(AQUI, 'salidas', 'planes')
os.makedirs(SALIDA, exist_ok=True)
UNIT = {'UMZ': dict(n='Maíz para la ración pecuaria de C', u='kg', maiz=1.0), 'UCO': dict(n='Costos pecuarios de C sin maíz', u='USD', cost=1.0), 'UJO': dict(n='Jornales pecuarios de C', u='jornal', jor=1.0), 'UAG': dict(n='Agua pecuaria de C', u='m³ por mes', agua=1.0), 'UPC': dict(n='Carne de cerdo de C', u='kg', out=dict(cerdo=1.0)), 'UPH': dict(n='Huevos de mesa de C', u='cubeta', out=dict(huevo=1.0)), 'UPP': dict(n='Carne de ave de C', u='kg', out=dict(pollo=1.0)), 'UPG': dict(n='Venta de terneros y descarte de C', u='USD', out=dict(ganado=1.0)), 'ULG': dict(n='Techo de granjas de C', u='ha', land=('GRJ', 1.0)), 'UI12': dict(n='Instalaciones de cerdos y aves de C', u='USD', inv=1.0, vida=12, repo=0.6, invj=10.0 / 1540.66), 'UI6': dict(n='Incubadoras de C', u='USD', inv=1.0, vida=6, repo=1.0), 'UI8': dict(n='Potreros con cerca eléctrica de C', u='USD', inv=1.0, vida=8, repo=1.0), 'UI10': dict(n='Pasturas, reparación del alambrado y bebedero de C', u='USD', inv=1.0, vida=10, repo=0.5), 'UI20': dict(n='Corral, manga y tranqueras de C', u='USD', inv=1.0, vida=20, repo=0.7), 'UI30': dict(n='Sitio de granjas y acceso de C', u='USD', inv=1.0, vida=30, repo=0.7), 'UIAN': dict(n='Animales fundadores de C', u='USD', inv=1.0, vida=99, repo=0.0)}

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
        C17.P['cap_ori'] = dict(C17.P['cap_ori'] or {}, cerdo_pie=v('c_pie_cap'))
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
registra()
_A_CARGADO = M.carga('A')
DIETA = {}

def dietas():
    if DIETA:
        return DIETA
    cur = G['dietas_cerdos']
    for k, kk in (('gest', 'gestacion'), ('crec', 'crecimiento'), ('eng', 'terminacion')):
        b = cur[kk]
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
CFG0 = dict(cerdos=dict(m_compra=15, prenada=False, servicio='mixto', madres1=7, madres2=12), pollos=dict(inicio=None, secciones=(1, 2, 3), cada=2, fuente='ps', max_unidades=604.5), aves=dict(gallinas_obj=120), aves_activo=True, cerdos_activo=True, chorizo_desde=2037, frac_chorizo=0.8, cerdo_pie_hasta=2036, srv_fijo={'PPG': 2036, 'JIP': 2037, 'PAJ': 2037}, locales={'JIP': 2037}, sit2_mes=None, sitio_pleno=None, pollos_mercado=None, gap_a=False, escala=None, cria=None)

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
    cal = []
    for y_ in range(NY):
        if dm[y_] > 1e-09 and cc.get('cal_pastura'):
            cal.append(('UI10', y_, float(dm[y_] * v('n_establecer')), 'pastura', cc['cal_pastura']))
    obras = cc.get('obras', {})
    cuenta = dict(reparacion='UI10', agua='UI10', corral='UI20', tranqueras='UI20', division='UI8')
    for k_, (anio, usd_) in obras.items():
        y_ = anio - 2027
        f[cuenta[k_]][y_] += usd_
        if (cc.get('cal_obras') or {}).get(k_):
            cal.append((cuenta[k_], y_, float(usd_), k_, cc['cal_obras'][k_]))
    if y_fr is not None:
        m_fr = int(np.argmax(np.asarray(r['faena_novillo']) + np.asarray(r['faena_vaquillona']) + np.asarray(r['faena_vaca']) > 1e-06))
        cal.append(('UIFR', y_fr, float(a['freezer_usd']), 'freezer', [((m_fr - 1) // 12 - y_fr, (m_fr - 1) % 12 + 1, 'Compra e instalación del freezer')]))
    f['UIAN'] += A(r['toro_compra']) * a['toro_usd']
    tc = np.asarray(r['toro_compra'])
    for m_ in np.nonzero(tc > 1e-09)[0]:
        cal.append(('UIAN', int(m_) // 12, float(tc[m_] * a['toro_usd']), 'toro', [(0, int(m_) % 12 + 1, 'Compra del toro')]))
    return dict(r=r, faenas=faenas, usd=usd, jor=jor, cal=cal)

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
    rc, ra = (demog['cerdos'], demog['aves'])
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
        cal_cerdos = [('UIAN', int(m_) // 12, float(rc['compras_cerdas'][m_] * pr), 'cerda', [(0, int(m_) % 12 + 1, 'Compra de la cerda')]) for m_ in np.nonzero(np.asarray(rc['compras_cerdas']) > 1e-09)[0]]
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
        mi_ = np.asarray(ra['inc_art'])
        cal_aves = [('UI6', int(m_) // 12, float(ra['incubadoras'][m_] * v('a_incubadora')['usd']), 'incubadora', [((int(np.argmax(mi_[m_:] > 1e-06)) + int(m_) - 1) // 12 - int(m_) // 12, (int(np.argmax(mi_[m_:] > 1e-06)) + int(m_) - 1) % 12 + 1, 'Compra y prueba de la incubadora')]) for m_ in np.nonzero(np.asarray(ra['incubadoras']) > 1e-09)[0]]
    else:
        G['granjas_aves'] = False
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
    cal_ = (cal_cerdos if rc is not None else []) + (cal_aves if ra is not None else []) + (k_cria['cal'] if k_cria else [])
    G['granjas_cal'] = {}
    for u_, y_, w_, k_, fases in (cal_ if c.get('calendario_pagos', True) else []):
        if w_ <= 1e-09 or not (0 <= y_ < NY):
            continue
        G['granjas_cal'].setdefault((u_, y_), []).append((tuple((ry * 12 + mm - 1 for ry, mm, _ in fases)), w_, k_))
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
    ys2 = c['sit2_mes'] // 12 if c.get('sit2_mes') is not None and (not c.get('escala')) else None
    cap_c1 = cap_c.copy()
    if ys2 is not None and 1 <= ys2 < NY:
        cap_c1[ys2:] = cap_c[ys2 - 1]
    cap_c2 = cap_c - cap_c1
    f['ULG'] = f['ULG'] + (cap_c1 + cap_a) / 10000.0
    f['ULG2'] = f['ULG2'] + cap_c2 / 10000.0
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
    k_extra = {}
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
