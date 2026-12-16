import os
import numpy as np
import escala_porcina as E
from param_granjas import v
NY = 25

def anual(x):
    return np.asarray(x, float)[:300].reshape(25, 12).sum(1)

def sem_a_mes(x):
    return E.mensual(x)

def _gasto_obra(alta, costo_unit, obra, w_min):
    g = np.zeros(E.NW)
    primera = None
    for w in np.nonzero(alta > 0)[0]:
        c = alta[w] * costo_unit
        a = max(0, w - obra)
        n = max(1, w - a)
        g[a:a + n] += c / n
        primera = a if primera is None else min(primera, a)
    return (g, primera)

def evaluar(r, cfg=None, poc_m2=None, p_maiz=None, dieta=None):
    c = dict(planta='auto', prima=v('e_prima_balanceado'), f_precio=1.0, f_alim=1.0, f_lechon=1.0, f_vientre=1.0, f_inv=1.0, jor_aprobado=False, san_aprobado=False, cobro_sem=v('e_cobro_sem'), pago_sem=v('e_pago_sem'), cap_local=v('c_pie_cap'), precio_m=v('e_precio_pie_m'), tope_techo=True, demanda_max=None)
    c.update(cfg or {})
    p_maiz = 0.4085165718285782 if p_maiz is None else p_maiz
    dieta = dieta or {}
    NW = E.NW
    obra = int(v('e_obra_sem'))
    out = {}
    plazas, cap, altas = E.instalaciones(r)
    cm2, circ, usd_m2, eq = (v('c_m2'), v('c_m2_circ'), v('e_m2_usd') * c['f_inv'] * c.get('f_galpon', 1.0), v('e_eq'))
    g_galpon = np.zeros(NW)
    g_equipo = np.zeros(NW)
    w_obra0 = None
    for k in altas:
        gg, p0 = _gasto_obra(altas[k], cm2[k] * circ * usd_m2, obra, 0)
        ge, _ = _gasto_obra(altas[k], eq[k] * c['f_inv'], obra, 0)
        g_galpon += gg
        g_equipo += ge
        if p0 is not None:
            w_obra0 = p0 if w_obra0 is None else min(w_obra0, p0)
    m2_pig = E.m2(cap)
    feed = sum((r[k] for k in ('kg_gest', 'kg_lact', 'kg_ds', 'kg_prim', 'kg_verr', 'kg_rec', 'kg_crec', 'kg_eng')))
    feed_m = E.mensual(feed)
    pl = v('e_planta')
    if c['planta'] == 'auto':
        idx = np.nonzero(feed_m >= pl['t_mes'] * 1000.0)[0]
        mes_planta = int(idx[0]) if len(idx) else None
    elif c['planta'] is None:
        mes_planta = None
    else:
        mes_planta = int(c['planta'])
    w_planta = None if mes_planta is None else int(np.argmax(E.MES >= mes_planta))
    g_planta = np.zeros(NW)
    m2_planta = np.zeros(NW)
    if w_planta is not None:
        a = max(0, w_planta - obra)
        g_planta[a:w_planta] += (pl['equipo'] + pl['galpon'] + pl['silos']) * c['f_inv'] / max(1, w_planta - a)
        m2_planta[w_planta:] = 100.0
    trh = v('e_trh')
    purin_d = r['purin_l'] / 7.0 / 1000.0
    req_v = np.maximum.accumulate(purin_d) * (trh[0] + trh[1])
    paso = max(50.0, 0.25 * req_v.max())
    alta_e = np.zeros(NW)
    actual = 0.0
    for w in range(NW):
        look = req_v[w:min(NW, w + 2)].max()
        if look > actual + 1e-09:
            n = np.ceil((look - actual) / paso - 1e-09)
            actual += n * paso
            alta_e[w] += n * paso
    usd_m3 = (v('e_biodig_usd') * trh[0] + v('e_laguna_usd') * trh[1]) / (trh[0] + trh[1]) * c['f_inv']
    g_efl, _ = _gasto_obra(alta_e, usd_m3, obra, 0)
    techo = v('e_techo')
    m2_tot = m2_pig + m2_planta
    poc = np.zeros(NW) if poc_m2 is None else np.asarray(poc_m2, float)[np.minimum(E.MES // 12, 24)]
    cap_grj = techo['GRJ'] - poc
    uso_grj = np.minimum(m2_tot, np.maximum(0.0, cap_grj))
    uso_gr2 = np.maximum(0.0, m2_tot - uso_grj)
    exceso = np.maximum(0.0, uso_gr2 - techo['GR2'])
    g_sitio = np.zeros(NW)
    if w_obra0 is not None:
        a = max(0, w_obra0 - obra)
        g_sitio[a:w_obra0 + 1] += (v('e_sitio_grj') + 6705.0) * c['f_inv'] / max(1, w_obra0 + 1 - a)
    w_gr2 = None
    idx = np.nonzero(uso_gr2 > 0)[0]
    if len(idx):
        w_gr2 = int(idx[0])
        a = max(0, w_gr2 - obra - 4)
        g_sitio[a:w_gr2] += v('e_sitio_gr2') * c['f_inv'] / max(1, w_gr2 - a)
    g_lic = np.zeros(NW)
    if w_obra0 is not None:
        wl = max(0, w_obra0 - 26)
        g_lic[wl] = v('e_licencia')
    pv = v('e_precio_primeriza') * c['f_vientre']
    madres = r['madres']
    obj = r['cfg']['objetivo'] if r['cfg'].get('rampa') is None else max((p[1] for p in r['cfg']['rampa']))
    w_llega = next((w for w in range(NW) if madres[w] >= 0.95 * obj), NW)
    comp = r['primerizas_compradas'] * pv
    fund = np.where(np.arange(NW) <= w_llega, comp, 0.0) + r['gestantes_compradas'] * pv * (1 + v('e_extra_gestante'))
    repo = np.where(np.arange(NW) > w_llega, comp, 0.0)
    lech = (r['lechones_comprados'] * v('e_precio_lechon') + r['lechones25_comprados'] * v('e_precio_lechon25')) * c['f_lechon']
    verr = r['verracos_comprados'] * v('c_precio_verraco_duroc') * c['f_vientre']
    dt = dieta
    grp = dict(gest=r['kg_gest'] + r['kg_ds'] + r['kg_prim'] + r['kg_verr'], crec=r['kg_lact'] + r['kg_rec'] + r['kg_crec'], eng=r['kg_eng'])
    mz = sum((grp[k] * dt[k][0] for k in grp))
    resto = sum((grp[k] * dt[k][1] for k in grp)) * c['f_alim']
    valor_mz = mz * p_maiz * c['f_alim']
    creep = r['kg_creep'] * v('c_usd_creep') * c['f_alim']
    con_planta = np.zeros(NW, bool) if w_planta is None else np.arange(NW) >= w_planta
    alim_compra = np.where(con_planta, 0.0, (valor_mz + resto) * (1 + c['prima']))
    mz_motor = np.where(con_planta, mz, 0.0)
    resto_motor = np.where(con_planta, resto, 0.0)
    pig_prod = r['destetados'] + r['lechones_comprados'] + r['lechones25_comprados']
    rep = madres + r['primerizas'] + r['verracos']
    activo = madres >= 50
    if c['san_aprobado']:
        san = r['vendidos'] * v('c_san_cerdo') + rep * v('c_san_repr') / 52.0
    else:
        san = r['vendidos'] * v('e_san_cerdo') + rep * v('e_san_cerda') / 52.0 + activo * v('e_vet_fijo') / 52.0
    energia = r['vendidos'] * v('e_energia_cerdo')
    ia = r['serv_ia'] * (v('c_ia_dosis_servicio') * v('c_ia_dosis_precio') + v('c_ia_insumos') + v('c_ia_transporte'))
    capex_ac = np.cumsum(g_galpon + g_equipo + g_planta + g_efl)
    mant = capex_ac * v('e_mant') / 52.0
    efl_op = r['vendidos'] * 0.5
    w_s0 = next((w for w in range(NW) if r['servicios'][w] > 0), None)
    apr = np.ones(NW)
    if w_s0 is not None:
        apr[w_s0:w_s0 + 52] = v('e_jor_aprend')
    if c['jor_aprobado']:
        jor = madres * v('c_jor_cerda') / 52.0 + pig_prod * v('c_jor_cerdo') + (r['primerizas'] + r['verracos']) * v('c_jor_otro') / 52.0 + r['serv_ia'] * v('c_jor_ia') + np.where(con_planta, feed / 1000.0 * v('c_jor_t_alim'), 0.0)
    else:
        jor = (madres * v('e_jor_cerda') / 52.0 + pig_prod * v('e_jor_cerdo') + r['serv_ia'] * v('c_jor_ia') + np.where(con_planta, feed / 1000.0 * v('c_jor_t_alim'), 0.0) + activo * v('e_jor_fijo') / 52.0) * apr
    kg_mercado = r['kg_vendidos']
    kg_desc_eq = (r['kg_descarte'] + r['kg_descarte_verr']) * v('e_descarte_f')
    kg_tot = kg_mercado + kg_desc_eq
    kg_y = anual(E.mensual(kg_tot))
    loc_y = np.minimum(kg_y, c['cap_local'])
    may_y = kg_y - loc_y
    if c['demanda_max'] is not None:
        may_y = np.minimum(may_y, c['demanda_max'])
    precio_loc = v('c_valor_lb') * v('lb_kg') * c['f_precio']
    precio_m = c['precio_m'] * v('lb_kg') * c['f_precio']
    agua_m = E.mensual(r['agua_l']) / 1000.0
    n_y = anual(E.mensual(r['n_kg'])) * (1 - v('e_n_perdida'))
    ha_n = n_y / v('e_n_ha')
    val = madres * pv + r['primerizas'] * pv + r['verracos'] * v('c_precio_verraco_duroc') + r['lech_lact'] * 15.0 + r['rec'] * v('e_precio_lechon') + r['crec'] * 110.0 + r['eng'] * 170.0
    M = lambda x: E.mensual(x)
    out['m'] = dict(galpon=M(g_galpon), equipo=M(g_equipo), planta=M(g_planta), efluentes=M(g_efl), sitio=M(g_sitio), licencia=M(g_lic), fundadores=M(fund), reposicion=M(repo), lechones=M(lech), verracos=M(verr), mz=M(mz_motor), resto=M(resto_motor), alim_compra=M(alim_compra), creep=M(creep), san=M(san), energia=M(energia), ia=M(ia), mant=M(mant), efl_op=M(efl_op), jor=M(jor), kg_mercado=M(kg_mercado), kg_desc_eq=M(kg_desc_eq), agua=agua_m, vendidos=M(r['vendidos']), valor_mz=M(np.where(con_planta, valor_mz, 0.0)))
    out['y'] = dict(kg_loc=loc_y, kg_may=may_y, n_kg=n_y, ha_n=ha_n, precio_loc=precio_loc, precio_m=precio_m)
    out['sem'] = dict(m2=m2_tot, uso_grj=uso_grj, uso_gr2=uso_gr2, exceso=exceso, cap_grj=cap_grj, valor=val, plazas=plazas, cap=cap, req_efl=req_v, alta_efl=alta_e)
    out['hitos'] = dict(w_obra0=w_obra0, w_planta=w_planta, w_gr2=w_gr2, w_llega=w_llega, mes_planta=mes_planta, exceso_m2=float(exceso.max()), m2_max=float(m2_tot.max()))
    return out
