import os
import numpy as np
from param_granjas import v
NM = 300

def simular(cfg=None, pe=None):
    c = dict(gallinas_obj=120, carne_mes=None, carne_casa=True, m_gallos=12, fundadores=0, m_fundadores=13, incubadoras_desde=12, cap_2027=v('a_cap_gallinero'), f_fert=1.0, f_inc=1.0, f_mort=1.0, f_postura=1.0, retraso_madurez=0, f_peso=1.0, f_ca=1.0, rampa=None)
    c.update(cfg or {})
    pe = np.full(25, 69.7) if pe is None else np.asarray(pe, float)
    z = lambda: np.zeros(NM)
    keys = ('gallinas', 'gallinas_criollas', 'gallos', 'pollas', 'pollos', 'pollitos', 'huevos', 'huevos_inc', 'huevos_mesa', 'nac', 'muertes', 'faena_pollos', 'faena_descarte', 'canal', 'kg_pon', 'kg_pol', 'jor', 'agua_m3', 'san', 'm2', 'compras_gallos', 'compras_pollitos', 'incubadoras', 'cap_inc', 'inc_nat', 'inc_art', 'valor', 'retenidas', 'demanda_huevos', 'demanda_pollo')
    r = {k: z() for k in keys}
    fert = v('a_fertilidad') * c['f_fert']
    hn, ha = (v('a_inc_nat') * c['f_inc'], v('a_inc_art') * c['f_inc'])
    mcr, mre, mad = (min(0.9, v(k) * c['f_mort']) for k in ('a_mort_cria', 'a_mort_rec', 'a_mort_adulta'))
    mad_m = int(round(v('a_madurez') / 4.345)) + c['retraso_madurez']
    sem_c = v('a_semanas_carne') / 4.345
    vida = v('a_vida_postura')
    gall = [[-6, float(v('a_gallinas0')), 'criolla']]
    gallos = float(v('a_gallos0'))
    otras = float(v('a_otras0'))
    r['faena_descarte'][0] += otras
    r['canal'][0] += otras * 1.4 * v('a_rend_canal')
    pollas = []
    crecimiento = []
    n_inc = 0
    ult_gallos = None
    if c['fundadores'] > 0:
        mf = c['m_fundadores']
        nf = c['fundadores']
        r['compras_pollitos'][mf] += nf
        pollas.append([mf + mad_m, 0.5 * nf * (1 - mcr) * (1 - mre)])
        crecimiento.append((mf, 0.5 * nf, 0.0))
        r['pollitos'][mf] += nf
    for m in range(NM):
        y = m // 12
        for g in gall:
            if g[1] <= 0:
                continue
            g[1] *= 1 - mad
            if g[2] != 'criolla' and m - g[0] >= vida or (g[2] == 'criolla' and m >= 12 + 36):
                r['faena_descarte'][m] += g[1]
                r['canal'][m] += g[1] * v('a_peso_descarte') * 0.7
                g[1] = 0.0
        for pl in pollas:
            if pl[0] == m and pl[1] > 0:
                gall.append([m, pl[1], 'mejorada'])
                pl[1] = 0.0
        H = sum((g[1] for g in gall))
        Hc = sum((g[1] for g in gall if g[2] == 'criolla'))
        r['gallinas'][m] = H
        r['gallinas_criollas'][m] = Hc
        need_g = int(np.ceil(v('a_gallos_por_gallina') * H - 1e-09)) if H > 0 else 0
        if m >= c['m_gallos'] and (ult_gallos is None or m - ult_gallos >= 12):
            if gallos > 0:
                r['canal'][m] += gallos * 2.8 * v('a_rend_canal')
                r['faena_descarte'][m] += gallos
            gallos = float(need_g)
            r['compras_gallos'][m] += need_g
            ult_gallos = m
        elif m >= c['m_gallos'] and gallos < need_g:
            r['compras_gallos'][m] += need_g - gallos
            gallos = float(need_g)
        r['gallos'][m] = gallos
        post = 0.0
        for g in gall:
            if g[1] <= 0:
                continue
            if g[2] == 'criolla':
                post += g[1] * v('a_postura_criolla') / 12.0
            elif m >= g[0]:
                post += g[1] * (v('a_postura_mej1') if m - g[0] < 12 else v('a_postura_mej2')) / 12.0
        post *= c['f_postura']
        r['huevos'][m] = post
        dh = pe[y] * v('a_huevos_pp') / 12.0
        r['demanda_huevos'][m] = dh
        dp = pe[y] * v('a_pollo_pp') / 12.0
        r['demanda_pollo'][m] = dp
        mo = m + mad_m
        obj = c['gallinas_obj'] if c['rampa'] is None else c['rampa'](mo)
        if m < 12:
            obj = min(obj, c['cap_2027'] * 0.8)
        proy = sum((g[1] * (1 - mad) ** mad_m for g in gall if g[2] == 'criolla' and mo < 12 + 36 or (g[2] != 'criolla' and mo - g[0] < vida)))
        proy += sum((pl[1] for pl in pollas if pl[0] >= m))
        falta_h = max(0.0, obj - proy)
        sobrev = (1 - mcr) * (1 - mre) * (1 - mad) ** max(0, mad_m - 3)
        hembras_nac = falta_h / sobrev if falta_h > 0 else 0.0
        pollitos_necesarios = 2.0 * hembras_nac
        if c['carne_mes'] is not None:
            carne = c['carne_mes'](m) if callable(c['carne_mes']) else c['carne_mes']
        elif c['carne_casa']:
            kg_ave = 0.5 * (v('a_peso_macho') + v('a_peso_hembra')) * c['f_peso'] * v('a_rend_canal')
            carne = dp / kg_ave
        else:
            carne = 0.0
        pollitos_carne = max(0.0, carne / ((1 - mcr) * (1 - mre)) - pollitos_necesarios)
        objetivo_pollitos = pollitos_necesarios + pollitos_carne
        cap_nat = v('a_clueca')['criolla'] * Hc + v('a_clueca')['mejorada'] * (H - Hc)
        if m < 12:
            vivos_coop = H + gallos + sum((pl[1] for pl in pollas if pl[0] > m)) + sum((n1 + n2 for mn, n1, n2 in crecimiento if m - mn < sem_c))
            espacio = max(0.0, c['cap_2027'] - vivos_coop)
            objetivo_pollitos = min(objetivo_pollitos, espacio)
        huevos_nec = objetivo_pollitos / (fert * hn) if objetivo_pollitos > 0 else 0.0
        inc_nat = min(huevos_nec, cap_nat, post)
        resto = huevos_nec - inc_nat
        inc_art = 0.0
        if resto > 0 and m >= c['incubadoras_desde'] and (gallos > 0):
            pollitos_rest = objetivo_pollitos - inc_nat * fert * hn
            h_art = min(pollitos_rest / (fert * ha), post - inc_nat)
            cap_u = v('a_incubadora')['huevos'] * v('a_inc_ciclos_mes')
            req = int(np.ceil(h_art / cap_u - 1e-09)) if h_art > 0 else 0
            if req > n_inc:
                r['incubadoras'][m] += req - n_inc
                n_inc = req
            inc_art = max(0.0, h_art)
        if m < 12 and gallos <= 0:
            inc_nat = 0.0
        r['cap_inc'][m] = n_inc * v('a_incubadora')['huevos'] * v('a_inc_ciclos_mes')
        r['inc_nat'][m] = inc_nat
        r['inc_art'][m] = inc_art
        inc = inc_nat + inc_art
        r['huevos_inc'][m] = inc
        r['huevos_mesa'][m] = max(0.0, post - inc)
        nac = inc_nat * fert * hn + inc_art * fert * ha
        r['nac'][m] += nac
        r['pollitos'][m] += nac
        hembras = 0.5 * nac
        reten = min(hembras, hembras_nac)
        r['retenidas'][m] += reten
        if reten > 0:
            pollas.append([m + mad_m, reten * sobrev])
        crecimiento.append((m, 0.5 * nac, hembras - reten))
        pollos_inv = 0.0
        for mn, nm, nh in crecimiento:
            edad = m - mn
            if edad < 0:
                continue
            s_ = 1 - mcr if edad >= 2 else 1.0
            s_ *= 1 - mre if edad >= sem_c else 1.0
            if edad < sem_c:
                pollos_inv += (nm + nh) * (1 - mcr if edad >= 2 else 1.0)
                pm, ph = (v('a_peso_macho') * c['f_peso'], v('a_peso_hembra') * c['f_peso'])
                kg = (nm * pm * v('a_ca_macho') + nh * ph * v('a_ca_hembra')) * c['f_ca'] / sem_c * (1 - mcr if edad >= 2 else 1.0)
                r['kg_pol'][m] += kg
                r['jor'][m] += (nm + nh) * v('a_jor_pollo') / sem_c
            if sem_c <= edad < sem_c + 1:
                nfae = (nm + nh) * (1 - mcr) * (1 - mre)
                r['faena_pollos'][m] += nfae
                r['canal'][m] += (nm * v('a_peso_macho') + nh * v('a_peso_hembra')) * c['f_peso'] * (1 - mcr) * (1 - mre) * v('a_rend_canal')
                r['muertes'][m] += nm + nh - nfae
        r['pollos'][m] = pollos_inv
        pinv = 0.0
        for pl in pollas:
            if pl[0] > m and pl[1] > 0:
                pinv += pl[1]
                r['kg_pol'][m] += pl[1] * v('a_kg_polla') / mad_m
                r['jor'][m] += pl[1] * v('a_jor_pollo') / mad_m
        r['pollas'][m] = pinv
        r['kg_pon'][m] += (H * v('a_kg_gallina') + gallos * v('a_kg_gallo')) / 12.0
        r['jor'][m] += (H + gallos) * v('a_jor_gallina') / 12.0 + inc * v('a_jor_inc') + (r['faena_pollos'][m] + r['faena_descarte'][m]) * v('a_jor_faena')
        r['san'][m] += nac * v('a_san_pollito') + (H + gallos) * v('a_san_gallina') / 12.0 + inc_art * v('a_usd_huevo_inc')
        r['agua_m3'][m] = ((H + gallos) * v('a_agua')['gallina'] + (pollos_inv + pinv) * v('a_agua')['pollo']) * 30.4 / 1000.0 * 1.2
        cria = sum((nm + nh for mn, nm, nh in crecimiento if 0 <= m - mn < 1))
        r['m2'][m] = (H + gallos) * v('a_m2')['gallina'] + max(0.0, pollos_inv - cria + pinv) * v('a_m2')['pollo'] + cria * v('a_m2')['cria']
        r['valor'][m] = H * 8.0 + gallos * v('a_precio_gallo') + (pollos_inv + pinv) * 3.0
    r['cfg'] = c
    return r

def anual(x):
    return np.asarray(x, float)[:NM].reshape(25, 12).sum(1)

def media_anual(x):
    return np.asarray(x, float)[:NM].reshape(25, 12).mean(1)
