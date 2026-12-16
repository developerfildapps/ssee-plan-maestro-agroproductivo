import os
import numpy as np
from param_granjas import v
NM = 300

class Vaca:
    __slots__ = ('w', 'tipo', 'proximo', 'partos', 'alta')

    def __init__(s, w, tipo, proximo, alta, partos=0):
        s.w, s.tipo, s.proximo, s.alta, s.partos = (w, tipo, proximo, alta, partos)

def simular(cfg=None, pe=None):
    c = dict(fundadores=0, m_fundadores=14, ha_pastura=None, ha_corte=0.0, tope_uba=None, mes_propio=12, f_pasto=1.0, f_intervalo=1.0, f_leche=1.0, f_mort=1.0, retraso_parto=0, quesera_desde=None, leche_venta=False, rastrojo_ha=1.65, ensilar=True, retener=True, orientacion='doble', aprovecha_desde=24, genetica='f1', ofe_serie=None, f_lact=1.0, l_extra=0.0, queso_cap=0.0, m_fundadores_tipo='cebu', f_prenez=1.0)
    c.update(cfg or {})
    if c.get('ensilar') == 'necesidad' and (not c.get('_pase')):
        r1 = simular(dict(c, ensilar=False, _pase=1), pe)
        d1 = np.asarray(r1['deficit'])[:NM].reshape(25, 12)
        need = d1.sum(1) * 1.1
        return simular(dict(c, ensilar=True, silo_need=list(need), _pase=2), pe)
    pe = np.full(25, 69.7) if pe is None else np.asarray(pe, float)
    z = lambda: np.zeros(NM)
    keys = ('vacas', 'vacas_lact', 'vacas_secas', 'vaquillonas', 'recria', 'terneros', 'nac', 'destetes', 'muertes', 'ventas_terneros', 'ventas_vaquillonas', 'descarte', 'compras', 'servicios_ia', 'leche', 'leche_casa', 'leche_queso', 'leche_venta', 'leche_sobrante', 'demanda_leche', 'uba', 'ms_dem', 'ms_pasto', 'ms_ensilado', 'ms_silo_uso', 'ms_rastrojo', 'deficit', 'silo_stock', 'jor', 'agua_m3', 'san', 'usd_ventas', 'kg_maiz', 'valor', 'leche_bruta', 'leche_ternero', 'leche_merma', 'ms_diferido', 'vacas_productivas', 'vientres', 'bovinos', 'ia_gyr', 'vacas_f1', 'vacas_rot', 'vacas_cebu')
    r = {k: z() for k in keys}
    ms = v('b_ms')
    mort_m = 1 - (1 - v('b_mort_anual') * c['f_mort']) ** (1 / 12.0)
    mort_t = v('b_mort_ternero') * c['f_mort']
    afc = v('b_edad_primer_parto') + c['retraso_parto']
    vacas = []
    for i, mp in enumerate(v('b_parto0')[:v('b_vacas0')]):
        vacas.append(Vaca(1.0, 'cebu', mp, -24, 0))
    if c['fundadores'] > 0:
        r['compras'][c['m_fundadores']] += c['fundadores']
        for k in range(int(c['fundadores'])):
            vacas.append(Vaca(1.0, c['m_fundadores_tipo'], c['m_fundadores'] + 3 + k % 3, c['m_fundadores'], 0))
    hembras = []
    guardados = [0.0]
    novillos = []
    machos = []
    ha_p = c['ha_pastura'] if c['ha_pastura'] is not None else v('b_sec_libre') * v('b_sec_util')
    prod_ha = v('b_pasto_ms') * c['f_pasto']
    silo = 0.0
    lact_dias = {'cebu': v('b_lact_cebu'), 'f1': v('b_lact_f1'), 'rot': v('b_lact_rot')}
    interv = {'cebu': v('b_intervalo_cebu') * c['f_intervalo'], 'f1': v('b_intervalo_f1') * c['f_intervalo'], 'rot': v('b_intervalo_rot') * c['f_intervalo']}
    lp, lw = v('b_peso_destete')
    if c['orientacion'] == 'cria':
        lp, lw = (lp * 1.1, lw * 1.1)
    lb = v('lb_kg')
    for m in range(NM):
        y, mm = divmod(m, 12)
        for vc in vacas:
            if vc.w <= 0:
                continue
            vc.w *= 1 - mort_m
            if int(round(vc.proximo)) == m:
                n = vc.w
                r['nac'][m] += n
                if c['genetica'] == 'cebu':
                    tipo_cria = 'cebu'
                elif c['genetica'] == 'rotacional':
                    if vc.partos == 0 and vc.tipo == 'cebu' or m < 12:
                        tipo_cria = 'cebu'
                    elif vc.tipo == 'cebu':
                        tipo_cria = 'f1'
                    else:
                        tipo_cria = 'rot'
                else:
                    tipo_cria = 'cebu' if vc.partos == 0 and vc.tipo == 'cebu' or m < 12 else 'f1'
                hembras.append([m, 0.5 * n, tipo_cria])
                machos.append([m, 0.5 * n])
                vc.partos += 1
                vc.proximo = m + interv[vc.tipo] / c['f_prenez']
                r['servicios_ia'][min(NM - 1, m + 3)] += n * v('b_servicios_preñez') / c['f_prenez']
                if c['genetica'] == 'rotacional' and vc.tipo == 'f1':
                    r['ia_gyr'][min(NM - 1, m + 3)] += n * v('b_servicios_preñez') / c['f_prenez']
                if vc.partos >= v('b_partos_vida'):
                    vc.proximo = 2 * 10 ** 6 + m
        lact = 0.0
        litros = 0.0
        lact_extra = 0.0
        prod_n = 0.0
        tipos_n = {'cebu': 0.0, 'f1': 0.0, 'rot': 0.0}
        for vc in vacas:
            if vc.w <= 0 or vc.partos == 0:
                continue
            ult = vc.proximo - interv[vc.tipo] if vc.proximo < 10 ** 5 else vc.proximo - 2 * 10 ** 6 if vc.proximo >= 2 * 10 ** 6 else None
            if ult is None:
                continue
            ld, dias = lact_dias[vc.tipo]
            meses_l = dias / 30.4
            edad_l = m - ult
            prod_n += vc.w
            if 0.5 <= edad_l < 0.5 + meses_l:
                lact += vc.w
                ld_ef = (ld * c['f_lact'] + (c['l_extra'] if vc.tipo != 'cebu' else 0.0)) * c['f_leche']
                lact_extra += vc.w * max(0.0, ld_ef - ld)
                if c['orientacion'] != 'cria' and m >= c['aprovecha_desde']:
                    litros += vc.w * ld_ef * 30.4
                    r['leche_ternero'][m] += vc.w * v('b_ternero_l') * 30.4
        for vc in vacas:
            if vc.w > 0 and vc.proximo >= 2 * 10 ** 6 and (m - (vc.proximo - 2 * 10 ** 6) >= v('b_destete')):
                r['descarte'][m] += vc.w
                r['usd_ventas'][m] += vc.w * v('b_peso_vaca') * lb * v('b_precio_descarte')
                vc.w = 0.0
        nv = sum((vc.w for vc in vacas))
        for vc in vacas:
            if vc.w > 0:
                tipos_n[vc.tipo] = tipos_n.get(vc.tipo, 0.0) + vc.w
        r['vacas_f1'][m], r['vacas_rot'][m], r['vacas_cebu'][m] = (tipos_n.get('f1', 0.0), tipos_n.get('rot', 0.0), tipos_n.get('cebu', 0.0))
        r['vacas_productivas'][m] = prod_n
        r['vacas'][m] = nv
        r['vacas_lact'][m] = lact
        r['vacas_secas'][m] = nv - lact
        ter = 0.0
        recr = 0.0
        vaq = 0.0
        tope = c['tope_uba']
        uba_ahora = r['uba'][m - 1] if m > 0 else nv
        for h in hembras:
            edad = m - h[0]
            if edad < 0 or h[1] <= 0:
                continue
            if edad < v('b_destete'):
                ter += h[1]
            elif edad == v('b_destete'):
                h[1] *= 1 - mort_t
                r['destetes'][m] += h[1]
                vende = m >= c['aprovecha_desde'] and (not c['retener'] or (tope is not None and uba_ahora + 0.6 * h[1] > tope))
                if vende:
                    r['ventas_vaquillonas'][m] += h[1]
                    r['usd_ventas'][m] += h[1] * lw * lb * v('b_precio_ternero')
                    h[1] = 0.0
                else:
                    recr += h[1]
            elif edad < afc - 9:
                h[1] *= 1 - mort_m
                if edad < 18:
                    recr += h[1]
                else:
                    vaq += h[1]
            elif edad == afc - 9:
                if tope is not None and uba_ahora + 0.4 * h[1] > tope:
                    r['ventas_vaquillonas'][m] += h[1]
                    r['usd_ventas'][m] += h[1] * 330 * lb * v('b_precio_ternero')
                else:
                    vacas.append(Vaca(h[1], h[2], m + 9, m, 0))
                    r['servicios_ia'][m] += h[1] * v('b_servicios_preñez')
                h[1] = 0.0
        for nv_ in novillos:
            if nv_[1] <= 0:
                continue
            nv_[1] *= 1 - mort_m
            meses_r = m - nv_[0]
            if meses_r >= c.get('machos_meses', 8) - v('b_destete'):
                peso = lp + 0.4 * 30.4 * meses_r
                r['ventas_terneros'][m] += nv_[1]
                r['usd_ventas'][m] += nv_[1] * peso * lb * v('b_precio_descarte')
                nv_[1] = 0.0
            else:
                recr += nv_[1] if meses_r < 10 else 0.0
                vaq += nv_[1] if meses_r >= 10 else 0.0
        if guardados[0] > 0:
            guardados[0] *= 1 - mort_m
            if m >= c['aprovecha_desde']:
                r['ventas_terneros'][m] += guardados[0]
                r['usd_ventas'][m] += guardados[0] * lp * lb * v('b_precio_ternero')
                guardados[0] = 0.0
            else:
                recr += guardados[0]
        for mc_ in machos:
            edad = m - mc_[0]
            if edad < 0 or mc_[1] <= 0:
                continue
            if edad < v('b_destete'):
                ter += mc_[1]
            elif edad == v('b_destete'):
                mc_[1] *= 1 - mort_t
                r['destetes'][m] += mc_[1]
                if c.get('machos_meses', 8) > v('b_destete') and m >= c['aprovecha_desde']:
                    novillos.append([m, mc_[1]])
                    recr += mc_[1]
                elif m < c['aprovecha_desde']:
                    guardados[0] += mc_[1]
                    recr += mc_[1]
                else:
                    r['ventas_terneros'][m] += mc_[1]
                    r['usd_ventas'][m] += mc_[1] * lp * lb * v('b_precio_ternero')
                mc_[1] = 0.0
        r['terneros'][m] = ter
        r['recria'][m] = recr
        r['vaquillonas'][m] = vaq
        nov = v('o_ovinos')
        uba = nv + 0.6 * vaq + 0.4 * recr + 0.2 * ter + 0.15 * nov
        r['uba'][m] = uba
        dem = pe[y] * v('b_leche_casa') / 12.0
        r['demanda_leche'][m] = dem
        r['leche'][m] = litros
        r['leche_merma'][m] = litros * v('b_merma_l') / (1 - v('b_merma_l'))
        r['leche_bruta'][m] = litros + r['leche_merma'][m] + r['leche_ternero'][m]
        casa = min(litros, dem)
        r['leche_casa'][m] = casa
        resto = litros - casa
        if c['quesera_desde'] is not None and m >= c['quesera_desde']:
            qc = c['queso_cap'][m] if hasattr(c['queso_cap'], '__len__') else c['queso_cap']
            q = min(resto, qc)
            r['leche_queso'][m] = q
            resto -= q
        if c['leche_venta']:
            r['leche_venta'][m] = resto
        else:
            r['leche_sobrante'][m] = resto
        dm = (lact * ms['lact'] + lact_extra * v('b_ms_extra_l') + (nv - lact) * ms['vaca'] + vaq * ms['vaquillona'] + recr * ms['recria'] + ter * ms['ternero'] + nov * ms['ovino']) * 30.4
        r['vientres'][m] = nv + vaq
        r['bovinos'][m] = nv + vaq + recr + ter
        r['ms_dem'][m] = dm
        if m < c['mes_propio']:
            r['ms_pasto'][m] = dm
            continue
        if c.get('ofe_serie') is not None:
            oferta = c['ofe_serie'][y] * prod_ha * v('b_pasto_mes')[mm]
        else:
            ha_m = c['ha_serie'][y] if c.get('ha_serie') is not None else ha_p
            oferta = ha_m * prod_ha * v('b_pasto_mes')[mm] * v('b_aprovechamiento')
        hc = c['ha_corte'][y] if hasattr(c['ha_corte'], '__len__') else c['ha_corte']
        oferta += hc * v('b_corte_ms') * c['f_pasto'] * v('b_pasto_mes')[mm] * 0.8
        if mm == 0:
            silo = 0.0
        if mm in (5, 6):
            silo += c['rastrojo_ha'] * v('b_rastrojo') / 2.0
            r['ms_rastrojo'][m] += c['rastrojo_ha'] * v('b_rastrojo') / 2.0
        if mm == 0:
            ens_y = 0.0
        if oferta >= dm:
            r['ms_pasto'][m] = dm
            ex = (oferta - dm) / v('b_aprovechamiento') * 0.6 if c['ensilar'] else 0.0
            perd = v('n_perdida_pie') if c.get('reserva') == 'pie' else v('b_ensilaje_perdida')
            if c.get('reserva') == 'pie' and c['ensilar']:
                ex = (oferta - dm) / v('b_aprovechamiento') * 0.8
            if c.get('silo_need') is not None:
                ex = min(ex, max(0.0, c['silo_need'][y] - ens_y) / (1 - perd))
            ens_y += ex * (1 - perd)
            ens = ex * (1 - perd)
            if c.get('reserva') == 'pie':
                r['ms_diferido'][m] = ex
            else:
                r['ms_ensilado'][m] = ex
            silo += ens
        else:
            r['ms_pasto'][m] = oferta
            falta = dm - oferta
            uso = min(falta, silo)
            silo -= uso
            r['ms_silo_uso'][m] = uso
            r['deficit'][m] = falta - uso
        r['silo_stock'][m] = silo
    hay = r['uba'] > 0.05
    ordena = (np.arange(NM) >= c['aprovecha_desde']) * (0.0 if c['orientacion'] == 'cria' else 1.0)
    r['ordena'] = ordena
    r['jor'] += hay * v('b_jor_fijo') * 30.4 + r['vacas'] * v('b_jor_vaca') / 12.0 + ordena * r['vacas_lact'] * v('b_jor_ordeño') * 30.4
    r['jor'] += r['ms_ensilado'] * v('b_ensilaje_jor') + r['ms_rastrojo'] * v('b_rastrojo_jor') + v('o_jor') / 12.0
    if c.get('reserva') == 'pie':
        r['san'] += r['ms_silo_uso'] * v('n_supl_pie')
    r['san'] += r['uba'] * (v('b_san') + v('b_sal')) / 12.0 + r['ms_ensilado'] * v('b_ensilaje_usd') + v('o_ovinos') * v('o_san') / 12.0 + r['servicios_ia'] * v('b_costo_ia')
    ag = v('b_agua')
    r['agua_m3'] = ((r['vacas'] - r['vacas_lact']) * ag['vaca'] + r['vacas_lact'] * ag['lact'] + (r['vaquillonas'] + r['recria']) * ag['vaquillona'] + r['terneros'] * ag['ternero'] + v('o_ovinos') * ag['ovino'] + (r['vacas_lact'] > 0.05) * ordena * v('b_agua_ordeño')) * 30.4 / 1000.0
    r['valor'] = r['vacas'] * v('b_precio_vientre') + r['vaquillonas'] * 330 * lb * v('b_precio_ternero') + r['recria'] * 220 * lb * v('b_precio_ternero') + r['terneros'] * 90 * lb * v('b_precio_ternero')
    r['ha_pastura'] = ha_p
    r['cfg'] = c
    return r

def anual(x):
    return np.asarray(x, float)[:NM].reshape(25, 12).sum(1)

def media_anual(x):
    return np.asarray(x, float)[:NM].reshape(25, 12).mean(1)
