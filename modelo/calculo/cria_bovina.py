import os
import numpy as np
from param_granjas import v
NM = 300
NY = 25
LBK = 2.20462
BASE = dict(gest=9, post_parto=3, edad_servicio=21, perdida_prenez=0.05, p_conc=dict(ia=0.45 * 0.42, monta=0.19, toro=0.19), mort_ternero=v('b_mort_ternero'), mort_joven=0.03, mort_adulto=v('b_mort_anual'), destete=v('b_destete'), peso_dest=(v('b_peso_destete')[0] * v('b_cria_peso'), v('b_peso_destete')[1] * v('b_cria_peso')), gdp=(0.3, 0.25), peso_vaca=v('b_peso_vaca'), peso_toro=600.0, edad_descarte=144, vacia_max=24, canal_joven=0.5, canal_vaca=0.46, oreo=0.98, carne_canal=0.7, conservacion=0.97, ms_pct=0.025, ms_ternero=v('b_ms')['ternero'], ms_lact_extra=v('b_ms')['lact'] - v('b_ms')['vaca'], agua=v('b_agua'), ia_usd=v('b_costo_ia'), deteccion=0.42, monta_usd=60.0, toro_usd=v('e_toro_usd'), toro_anios=4, san=v('b_san'), sal=v('b_sal'), faena=dict(camal=25.0, transporte=40.0, retorno=15.0, desposte=40.0, empaque=10.0), freezer_usd=700.0, freezer_kwh_dia=1.2, kwh_usd=0.1, freezer_kg=250.0, precio_joven=v('b_precio_ternero'), precio_adulto=v('b_precio_descarte'), supl_diferido=v('n_supl_pie'), perdida_diferido=v('n_perdida_pie'), compra_ms=0.35, silo_usd=v('b_ensilaje_usd'), silo_perdida=v('b_ensilaje_perdida'), silo_jor=v('b_ensilaje_jor'), jor_fijo=v('b_jor_fijo'), jor_vaca=v('b_jor_vaca'), jor_ha=v('n_ha_mant')[0], usd_ha=v('n_ha_mant')[1], jor_establecer=v('b_ha_jor'), jor_faena=1.0, ha_lote=v('n_ha_lote'), util=v('n_util'), prod_actual=4000.0, prod_mejorada=v('b_pasto_ms'), pasto_mes=v('b_pasto_mes'), aprov=0.45, aprov_rot=v('b_aprovechamiento'), kg_persona=7.0, precio_carne=3.5 * LBK)
POL = dict(machos='carne', faena_min=26, faena_max=40, hembras_obj=None, sobrantes='carne', sobrante_faena=24, descarte='carne', repro='ia', toro_desde=None, stock_meses=1.0, mejora=(), rotativo_desde=None, reserva='diferido', silo_max=0.0, crias='HM', edad_crias=-2, vacas_edad=36)

def personas_mes():
    import granjas as GR
    pers = np.asarray(GR.S.personas(), float)[:NY]
    vac = (GR.G.get('demo') or {}).get('mes_vacaciones', 1) if GR.G.get('demo') else None
    return (pers, vac)

def peso(a, edad, sexo, castrado=True):
    if edad < 0:
        return 0.0
    pd = a['peso_dest'][0 if sexo == 'M' else 1]
    if edad <= a['destete']:
        return 30.0 + (pd - 30.0) * edad / a['destete']
    g = a['gdp'][0 if sexo == 'M' else 1] * 30.4
    w = pd + g * (edad - a['destete'])
    tope = a['peso_toro'] if sexo == 'M' else a['peso_vaca']
    return min(w, tope)

def oferta(a, pol):
    util_ha = a['ha_lote'] * a['util']
    mej = np.zeros(NY)
    for y, ha in pol['mejora']:
        mej[y - 2027:] = min(util_ha, ha)
    ofe = np.zeros(NM)
    for m in range(NM):
        y = m // 12
        ha_m = mej[y - 1] if y >= 1 else 0.0
        ap = a['aprov_rot'] if pol['rotativo_desde'] is not None and y >= pol['rotativo_desde'] - 2027 else a['aprov']
        anual = ha_m * a['prod_mejorada'] + (util_ha - ha_m) * a['prod_actual']
        ofe[m] = anual * a['pasto_mes'][m % 12] * ap
    return (ofe, mej, util_ha)

def capacidad_uba(a, pol, y):
    ofe, mej, util_ha = oferta(a, pol)
    o = ofe[12 * y:12 * y + 12]
    if len(o) < 12:
        o = ofe[-12:]
    dem1 = a['peso_vaca'] * a['ms_pct'] * 30.4
    keep = 1 - a['perdida_diferido']
    keep_s = 1 - a['silo_perdida']
    silo_max = pol.get('silo_max', 0.0) if pol.get('reserva') == 'silo' else 0.0
    lo, hi = (0.0, 60.0)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        st = 0.0
        ok = True
        for _rep in range(2):
            cupo = silo_max
            for k in range(12):
                s = o[k] - mid * dem1
                if s >= 0:
                    e = min(s, cupo)
                    cupo -= e
                    st += e * keep_s + (s - e) * keep
                else:
                    st += s
                    if st < -1e-06:
                        ok = False
                        st = 0.0
        if ok:
            lo = mid
        else:
            hi = mid
    return lo

def simular(par=None, pol=None, R=300, semilla=1, detalle=False):
    a = dict(BASE)
    a.update(par or {})
    p = dict(POL)
    p.update(pol or {})
    rng = np.random.default_rng(semilla)
    pers, vac = personas_mes()
    dem_mes = np.zeros(NM)
    for m in range(NM):
        y = m // 12
        dem_mes[m] = 0.0 if vac is not None and m % 12 == vac - 1 else a['kg_persona'] * pers[y] / 12.0
    ofe, mej, util_ha = oferta(a, p)
    cap = np.array([capacidad_uba(a, p, y) for y in range(NY)])
    K = ('vacas', 'vaquillonas', 'terneros', 'recria_h', 'novillos', 'toros', 'uba', 'nac_m', 'nac_h', 'muertes', 'concepciones', 'partos', 'destetes', 'retenidas', 'faena_novillo', 'faena_vaquillona', 'faena_vaca', 'carne_prod', 'carne_cons', 'carne_stock', 'demanda', 'faltante', 'venta_cab', 'venta_kg', 'venta_usd', 'venta_destete', 'venta_recria', 'venta_novillo', 'venta_vaca', 'servicios_ia', 'montas', 'ms_dem', 'ms_ofe', 'ms_diferido', 'ms_comprada', 'supl_usd', 'valor', 'agua_m3', 'stock_ini', 'hembras_rep', 'vacias', 'prenadas', 'toro_compra', 'toro_venta', 'ensilado', 'int_sum', 'int_n', 'venta_ajuste')
    acc = {k: np.zeros((R, NM)) for k in K}
    for r in range(R):
        animales = []
        for i in range(2):
            animales.append(dict(t='vaca', s='H', nac=-p['vacas_edad'], prenez=None, ult_parto=p['edad_crias'], partos=1, cria=None, descarte=False, espera=0))
        cr = p['crias']
        for i in range(2):
            if cr == 'azar':
                sx = 'M' if rng.random() < 0.5 else 'H'
            else:
                sx = cr[i]
            animales.append(dict(t='ternero', s=sx, nac=p['edad_crias'], madre=i, destino=None))
        stock = 0.0
        diferido = 0.0
        silo = 0.0
        cupo_silo = 0.0
        toro_comp = None
        for m in range(NM):
            y = m // 12
            acc['stock_ini'][r, m] = len(animales)
            vivos = []
            for an in animales:
                edad = m - an['nac']
                if an['t'] == 'ternero':
                    q = 1 - (1 - a['mort_ternero']) ** (1 / a['destete'])
                elif an['t'] in ('vaca', 'toro') or edad >= 30:
                    q = 1 - (1 - a['mort_adulto']) ** (1 / 12)
                else:
                    q = 1 - (1 - a['mort_joven']) ** (1 / 12)
                if rng.random() < q:
                    acc['muertes'][r, m] += 1
                    continue
                vivos.append(an)
            animales = vivos
            nuevos = []
            for an in animales:
                if an['t'] in ('vaca', 'vaquillona') and an.get('prenez') is not None:
                    an['prenez'] += 1
                    if an['prenez'] == 4 and rng.random() < a['perdida_prenez']:
                        an['prenez'] = None
                        continue
                    if an['prenez'] >= a['gest']:
                        an['prenez'] = None
                        if an.get('partos', 0) >= 1 and an.get('ult_parto') is not None:
                            acc['int_sum'][r, m] += m - an['ult_parto']
                            acc['int_n'][r, m] += 1
                        an['t'] = 'vaca'
                        an['ult_parto'] = m
                        an['partos'] = an.get('partos', 0) + 1
                        sx = 'M' if rng.random() < 0.5 else 'H'
                        acc['partos'][r, m] += 1
                        acc['nac_m' if sx == 'M' else 'nac_h'][r, m] += 1
                        nuevos.append(dict(t='ternero', s=sx, nac=m, destino=None))
            animales += nuevos
            n_hem = sum((1 for an in animales if an['t'] in ('vaca', 'vaquillona') or (an['t'] == 'recria_h' and an.get('rep'))))
            uba_now = sum((peso(a, m - an['nac'], an['s']) for an in animales)) / a['peso_vaca']
            cap_fut = cap[min(NY - 1, y + p.get('anticipo', 2))]
            if p.get('proyeccion'):
                uba_now = sum((peso(a, m - an['nac'] + 12, an['s']) for an in animales)) / a['peso_vaca']
            for an in animales:
                if an['t'] == 'ternero' and m - an['nac'] >= a['destete']:
                    acc['destetes'][r, m] += 1
                    w = peso(a, m - an['nac'], an['s'])
                    if an['s'] == 'H':
                        obj = p['hembras_obj'] if p['hembras_obj'] is not None else 99
                        if n_hem < obj and uba_now < cap_fut:
                            an['t'] = 'recria_h'
                            an['rep'] = True
                            n_hem += 1
                            acc['retenidas'][r, m] += 1
                        elif p['sobrantes'] == 'carne' and uba_now < cap_fut:
                            an['t'] = 'recria_h'
                            an['rep'] = False
                        elif p['sobrantes'] == 'recria' and uba_now < cap_fut:
                            an['t'] = 'recria_h'
                            an['rep'] = False
                            an['venta_edad'] = 18
                        else:
                            an['t'] = 'vendido'
                            acc['venta_destete'][r, m] += 1
                            acc['venta_cab'][r, m] += 1
                            acc['venta_kg'][r, m] += w
                            acc['venta_usd'][r, m] += w * LBK * a['precio_joven']
                    elif p['machos'] == 'carne' and uba_now < cap_fut:
                        an['t'] = 'novillo'
                    else:
                        an['t'] = 'vendido'
                        acc['venta_destete'][r, m] += 1
                        acc['venta_cab'][r, m] += 1
                        acc['venta_kg'][r, m] += w
                        acc['venta_usd'][r, m] += w * LBK * a['precio_joven']
            animales = [an for an in animales if an['t'] != 'vendido']
            if p.get('ajuste', True):
                uba_now = sum((peso(a, m - an['nac'], an['s']) for an in animales)) / a['peso_vaca']
                cand = sorted([an for an in animales if an['t'] == 'novillo' or (an['t'] == 'recria_h' and (not an.get('rep')))], key=lambda z: -z['nac'])
                cand += sorted([an for an in animales if an['t'] == 'recria_h' and an.get('rep')], key=lambda z: -z['nac'])
                cand += sorted([an for an in animales if an['t'] == 'vaquillona' and an.get('prenez') is None], key=lambda z: -z['nac'])
                while uba_now > cap[y] and cand:
                    an = cand.pop(0)
                    w = peso(a, m - an['nac'], an['s'])
                    an['t'] = 'vendido'
                    uba_now -= w / a['peso_vaca']
                    acc['venta_ajuste'][r, m] += 1
                    acc['venta_cab'][r, m] += 1
                    acc['venta_kg'][r, m] += w
                    acc['venta_usd'][r, m] += w * LBK * a['precio_joven']
                animales = [an for an in animales if an['t'] != 'vendido']
            for an in animales:
                edad = m - an['nac']
                if an['t'] == 'recria_h':
                    if an.get('rep') and edad >= a['edad_servicio']:
                        an['t'] = 'vaquillona'
                        an['prenez'] = None
                    elif not an.get('rep') and an.get('venta_edad') and (edad >= an['venta_edad']):
                        w = peso(a, edad, 'H')
                        an['t'] = 'vendido'
                        acc['venta_recria'][r, m] += 1
                        acc['venta_cab'][r, m] += 1
                        acc['venta_kg'][r, m] += w
                        acc['venta_usd'][r, m] += w * LBK * a['precio_joven']
            animales = [an for an in animales if an['t'] != 'vendido']
            n_vacas = sum((1 for an in animales if an['t'] in ('vaca', 'vaquillona')))
            metodo = p['repro']
            if isinstance(metodo, (list, tuple)):
                mt = metodo[0][1]
                for desde, mm in metodo:
                    if 2027 + y >= desde:
                        mt = mm
                metodo = mt
            if p['toro_desde'] is not None and n_vacas >= p['toro_desde']:
                metodo = 'toro'
                if toro_comp is None or m - toro_comp >= 12 * a['toro_anios']:
                    if toro_comp is not None:
                        acc['toro_venta'][r, m] += 1
                    toro_comp = m
                    acc['toro_compra'][r, m] += 1
            pc = a['p_conc'][metodo]
            for an in animales:
                if an['t'] == 'vaca' and an.get('prenez') is None and (not an.get('descarte')):
                    if m - an['ult_parto'] >= a['post_parto']:
                        if metodo == 'ia':
                            if rng.random() < a['deteccion']:
                                acc['servicios_ia'][r, m] += 1
                                if rng.random() < pc / a['deteccion']:
                                    an['prenez'] = 0
                                    acc['concepciones'][r, m] += 1
                        elif rng.random() < pc:
                            an['prenez'] = 0
                            acc['concepciones'][r, m] += 1
                            acc['montas'][r, m] += 1 if metodo == 'monta' else 0
                elif an['t'] == 'vaquillona' and an.get('prenez') is None:
                    if metodo == 'ia':
                        if rng.random() < a['deteccion']:
                            acc['servicios_ia'][r, m] += 1
                            if rng.random() < pc / a['deteccion']:
                                an['prenez'] = 0
                                acc['concepciones'][r, m] += 1
                    elif rng.random() < pc:
                        an['prenez'] = 0
                        acc['concepciones'][r, m] += 1
                        acc['montas'][r, m] += 1 if metodo == 'monta' else 0
            for an in animales:
                if an['t'] == 'vaca' and (not an.get('descarte')) and (an.get('prenez') is None):
                    edad = m - an['nac']
                    if edad >= p.get('edad_descarte', a['edad_descarte']) or m - an['ult_parto'] >= a['vacia_max']:
                        if m - an['ult_parto'] >= a['destete']:
                            an['descarte'] = True
                            an['espera'] = 0
            d_m = dem_mes[m]
            d_next = dem_mes[min(NM - 1, m + 1)] if d_m == 0 else d_m
            if stock < p['stock_meses'] * d_next + d_m:
                cand = []
                for an in animales:
                    edad = m - an['nac']
                    if an['t'] == 'vaca' and an.get('descarte'):
                        if p['descarte'] == 'carne':
                            cand.append((0, -edad, an))
                    elif an['t'] == 'novillo' and edad >= p['faena_min']:
                        cand.append((1, -edad, an))
                    elif an['t'] == 'recria_h' and (not an.get('rep')) and (not an.get('venta_edad')) and (edad >= p['sobrante_faena']):
                        cand.append((2, -edad, an))
                if cand:
                    cand.sort(key=lambda t: (t[0], t[1]))
                    an = cand[0][2]
                    edad = m - an['nac']
                    w = peso(a, edad, an['s']) if an['t'] != 'vaca' else a['peso_vaca']
                    rc = a['canal_vaca'] if an['t'] == 'vaca' else a['canal_joven']
                    kg = w * rc * a['oreo'] * a['carne_canal'] * a['conservacion']
                    if stock + kg <= a['freezer_kg'] + d_m + 1e-09:
                        stock += kg
                        acc['carne_prod'][r, m] += kg
                        acc['faena_vaca' if an['t'] == 'vaca' else 'faena_novillo' if an['t'] == 'novillo' else 'faena_vaquillona'][r, m] += 1
                        an['t'] = 'faenado'
            animales = [an for an in animales if an['t'] != 'faenado']
            for an in animales:
                edad = m - an['nac']
                vender = False
                if an['t'] == 'novillo' and edad >= p['faena_max']:
                    vender = True
                    key = 'venta_novillo'
                elif an['t'] == 'vaca' and an.get('descarte'):
                    an['espera'] += 1
                    if p['descarte'] == 'venta' or an['espera'] > 6:
                        vender = True
                        key = 'venta_vaca'
                elif an['t'] == 'recria_h' and (not an.get('rep')) and (not an.get('venta_edad')) and (edad >= p['faena_max']):
                    vender = True
                    key = 'venta_recria'
                if vender:
                    w = peso(a, edad, an['s']) if an['t'] != 'vaca' else a['peso_vaca']
                    pr = a['precio_adulto'] if an['t'] == 'vaca' else a['precio_joven'] * 0.92
                    acc[key][r, m] += 1
                    acc['venta_cab'][r, m] += 1
                    acc['venta_kg'][r, m] += w
                    acc['venta_usd'][r, m] += w * LBK * pr
                    an['t'] = 'vendido'
            animales = [an for an in animales if an['t'] != 'vendido']
            cons = min(stock, d_m)
            stock -= cons
            acc['carne_cons'][r, m] = cons
            acc['demanda'][r, m] = d_m
            acc['faltante'][r, m] = d_m - cons
            acc['carne_stock'][r, m] = stock
            msd = 0.0
            uba = 0.0
            agua = 0.0
            val = 0.0
            for an in animales:
                edad = m - an['nac']
                if an['t'] == 'ternero':
                    msd += a['ms_ternero'] * 30.4
                    agua += a['agua']['ternero'] * 30.4
                    w = peso(a, edad, an['s'])
                    val += w * LBK * a['precio_joven']
                    uba += w / a['peso_vaca']
                    continue
                w = a['peso_vaca'] if an['t'] == 'vaca' else peso(a, edad, an['s'])
                lact = an['t'] == 'vaca' and m - an.get('ult_parto', -99) < a['destete']
                msd += (w * a['ms_pct'] + (a['ms_lact_extra'] if lact else 0.0)) * 30.4
                agua += (a['agua']['lact'] if lact else a['agua']['vaca'] if an['t'] == 'vaca' else a['agua']['vaquillona']) * 30.4
                uba += w / a['peso_vaca']
                val += w * LBK * (a['precio_adulto'] if an['t'] == 'vaca' else a['precio_joven'])
            if toro_comp is not None:
                msd += a['peso_toro'] * a['ms_pct'] * 30.4
                uba += a['peso_toro'] / a['peso_vaca']
                agua += a['agua']['vaca'] * 30.4
            o = ofe[m]
            s = o - msd
            comprada = 0.0
            supl = 0.0
            if m % 12 == 0:
                cupo_silo = p['silo_max'] if p['reserva'] == 'silo' else 0.0
            if s >= 0:
                e = min(s, cupo_silo)
                cupo_silo -= e
                silo += e * (1 - a['silo_perdida'])
                acc['ensilado'][r, m] = e
                diferido += (s - e) * (1 - a['perdida_diferido'])
            else:
                usa = min(diferido, -s)
                diferido -= usa
                supl += usa * a['supl_diferido']
                falta = -s - usa
                us2 = min(silo, falta)
                silo -= us2
                comprada = falta - us2
            acc['ms_dem'][r, m] = msd
            acc['ms_ofe'][r, m] = o
            acc['ms_diferido'][r, m] = diferido
            acc['ms_comprada'][r, m] = comprada
            acc['supl_usd'][r, m] = supl + comprada * a['compra_ms']
            acc['uba'][r, m] = uba
            acc['agua_m3'][r, m] = agua / 1000.0
            acc['valor'][r, m] = val
            for an in animales:
                t = an['t']
                if t == 'vaca':
                    acc['vacas'][r, m] += 1
                    acc['prenadas'][r, m] += an.get('prenez') is not None
                    acc['vacias'][r, m] += an.get('prenez') is None
                elif t == 'vaquillona':
                    acc['vaquillonas'][r, m] += 1
                    acc['prenadas'][r, m] += an.get('prenez') is not None
                elif t == 'ternero':
                    acc['terneros'][r, m] += 1
                elif t == 'recria_h':
                    acc['recria_h'][r, m] += 1
                    acc['hembras_rep'][r, m] += 1 if an.get('rep') else 0
                elif t == 'novillo':
                    acc['novillos'][r, m] += 1
            acc['toros'][r, m] = 1 if toro_comp is not None else 0
    out = {k: acc[k].mean(0) for k in K}
    out['cap_uba'] = cap
    out['mejora_ha'] = mej
    out['util_ha'] = util_ha
    out['oferta'] = ofe
    out['R'] = R
    out['par'] = a
    out['pol'] = p
    if detalle:
        out['rep'] = acc
    return out

def anual(x):
    return np.asarray(x, float)[:NM].reshape(NY, 12).sum(1)

def fin_anio(x):
    return np.asarray(x, float)[11:NM:12]

def resumen(o):
    A = anual
    dem = A(o['demanda'])
    cons = A(o['carne_cons'])
    return dict(auto=cons / np.maximum(dem, 1e-09), cons=cons, dem=dem, vacas=fin_anio(o['vacas']), uba=np.asarray(o['uba']).reshape(NY, 12).mean(1), ventas=A(o['venta_usd']), comprada=A(o['ms_comprada']), cap=o['cap_uba'])
