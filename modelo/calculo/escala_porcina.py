import os
import datetime as dt
import numpy as np
from param_granjas import v
T0 = dt.date(2027, 1, 4)
FIN = dt.date(2051, 12, 31)
NW = (FIN - T0).days // 7 + 1
MES = np.array([((T0 + dt.timedelta(days=7 * w + 3)).year - 2027) * 12 + (T0 + dt.timedelta(days=7 * w + 3)).month - 1 for w in range(NW)])
MES = np.minimum(MES, 299)
NP = 7

def sem(anio, mes=1, dia=1):
    return max(0, (dt.date(anio, mes, dia) - T0).days // 7)

def mensual(x):
    out = np.zeros(300)
    np.add.at(out, MES, x)
    return out

def mensual_fin(x):
    out = np.zeros(300)
    out[MES] = x
    return out

def _rampa(w, w0, f0, largo):
    if w0 is None or w < w0:
        return f0
    return min(1.0, f0 + (1.0 - f0) * (w - w0) / max(1, largo))

def simular(cfg):
    c = dict(objetivo=280.0, rampa=None, inicio=sem(2028, 3), cada=4, lote_max=60.0, esparcir=4, gestantes=(), reposicion='compra', propia_desde=None, f_mat=0.08, serv_obj=None, anticipa=0, lechones=None, peso_venta=v('e_peso_venta'), f_conc=1.0, f_vivos=1.0, f_mort=1.0, aprendizaje=True, terminal=v('e_terminal'), brote=None, freno=None)
    c.update(cfg or {})
    lact = int(v('e_lactancia_sem'))
    rec, crec_s, eng = (int(v('e_rec_sem')), int(v('e_crec_sem')), int(v('e_eng_sem')))
    extra_kg = max(0.0, c['peso_venta'] - 100.0)
    eng_tot = eng + int(round(extra_kg / 7.0))
    gs = int(v('e_gest_sem'))
    conc_ia, conc_monta, parto = (v('c_concepcion_ia'), v('c_concepcion_monta'), v('c_parto'))
    vivos1, vivos = (v('c_vivos_p1'), v('c_vivos'))
    m_lac, m_rec, m_crec, m_eng = (v('c_mort_lact'), v('c_mort_rec'), v('c_mort_crec'), v('c_mort_eng'))
    mu = 1 - (1 - v('c_mort_cerda_anual')) ** (1 / 52.0)
    desc = v('e_desc_parto')
    ap = v('e_aprend')
    aclim = int(v('e_aclim_sem'))
    dev = int(v('e_dev_sem'))
    rp = c['rampa']

    def objetivo(ww):
        if rp is not None:
            o = float(np.interp(ww, [p[0] for p in rp], [p[1] for p in rp], left=0.0))
        else:
            o = c['objetivo'] if ww >= c['inicio'] else 0.0
        if c['freno'] is not None and ww >= c['freno'][0]:
            o = min(o, c['freno'][1])
        return o
    pool = np.zeros(NP)
    rot_pool = np.zeros(NP)
    gest = np.zeros((NP, gs + 1))
    gest_f = np.zeros((NP, gs + 1))
    gest_m = np.zeros((NP, gs + 1))
    gest_r = np.zeros((NP, gs + 1))
    lacn = np.zeros((NP, lact))
    gilt = np.zeros(40)
    gilt_r = np.zeros(40)
    pl = np.zeros(lact)
    pl_m = np.zeros(lact)
    nur = np.zeros(rec)
    nur_m = np.zeros(rec)
    gro = np.zeros(crec_s)
    gro_m = np.zeros(crec_s)
    fin = np.zeros(eng_tot)
    fin_m = np.zeros(eng_tot)
    K = ('cerdas_pool', 'cerdas_gest', 'cerdas_lact', 'primerizas', 'verracos', 'lech_lact', 'rec', 'crec', 'eng', 'servicios', 'serv_mat', 'partos', 'nacidos', 'destetados', 'muertes_lech', 'muertes_rec', 'muertes_eng', 'muertes_cerdas', 'vendidos', 'kg_vendidos', 'descartes', 'kg_descarte', 'kg_descarte_verr', 'primerizas_compradas', 'gestantes_compradas', 'lechones_comprados', 'lechones25_comprados', 'seleccionadas', 'verracos_comprados', 'serv_ia', 'kg_gest', 'kg_lact', 'kg_ds', 'kg_prim', 'kg_verr', 'kg_creep', 'kg_rec', 'kg_crec', 'kg_eng', 'agua_l', 'purin_l', 'n_kg', 'retornos', 'madres', 'rotacionales')
    r = {k: np.zeros(NW) for k in K}
    verr = 0.0
    verr_alta = []
    lech = c['lechones'] or {}
    gest_plan = {}
    for w_, n_, k0_ in c['gestantes']:
        gest_plan.setdefault(int(w_), []).append((float(n_), int(k0_)))
    w_serv0 = None
    for w in range(NW):
        lf = 1.0
        if c['aprendizaje']:
            lf = 0.0 if w_serv0 is None else min(1.0, (w - w_serv0) / float(v('e_aprend_sem')))
        f_conc = ap['concepcion'] + (1 - ap['concepcion']) * lf if c['aprendizaje'] else 1.0
        f_viv = ap['vivos'] + (1 - ap['vivos']) * lf if c['aprendizaje'] else 1.0
        f_m = ap['mort'] + (1 - ap['mort']) * lf if c['aprendizaje'] else 1.0
        brote = 1.0
        if c['brote'] is not None and c['brote'][0] <= w < c['brote'][0] + c['brote'][1]:
            brote = c['brote'][2]
        for n, k0 in gest_plan.get(w, []):
            gest[0, k0] += n
            gest_f[0, k0] += n * (1 - v('c_merma_prenada'))
            r['gestantes_compradas'][w] += n
        propia = c['reposicion'] == 'propia' and (c['propia_desde'] is None or w >= c['propia_desde'])
        serv = pool * v('e_celo_sem')
        if c.get('serv_obj') is not None:
            so = c['serv_obj']
            so = float(np.interp(w, [p[0] for p in so], [p[1] for p in so], left=0.0)) if isinstance(so, (list, tuple)) else float(so)
            if serv.sum() > so:
                quedan = so
                s2 = np.zeros(NP)
                for p in list(range(1, NP)) + [0]:
                    t = min(serv[p], quedan)
                    s2[p] = t
                    quedan -= t
                serv = s2
        rot_frac = np.where(pool > 1e-12, rot_pool / np.maximum(pool, 1e-12), 0.0)
        pool = pool - serv
        rot_pool = rot_pool - serv * rot_frac
        tot_serv = serv.sum()
        if tot_serv > 1e-09 and w_serv0 is None:
            w_serv0 = w
        mat_ok = c['reposicion'] == 'propia' and (c.get('mat_desde') is None or w >= c['mat_desde'])
        f_mat = c['f_mat'] if propia or mat_ok else 0.0
        r['servicios'][w] = tot_serv
        r['serv_mat'][w] = tot_serv * f_mat
        if c['terminal'] == 'verraco':
            nec = float(np.ceil(tot_serv * (1 - f_mat) / v('e_serv_verraco') - 1e-09)) + (1.0 if tot_serv > 0 else 0.0)
            if nec > verr:
                r['verracos_comprados'][w] += nec - verr
                verr_alta.append([w, nec - verr])
                verr = nec
            for it in verr_alta:
                if w - it[0] >= 104:
                    r['verracos_comprados'][w] += it[1]
                    r['kg_descarte_verr'][w] += it[1] * 230.0
                    it[0] = w
            r['serv_ia'][w] = tot_serv * f_mat
            conc = conc_monta * (1 - f_mat) + conc_ia * f_mat
        else:
            r['serv_ia'][w] = tot_serv
            conc = conc_ia
        conc = conc * f_conc * c['f_conc'] * (0.85 if brote > 1 else 1.0)
        far = gest[:, gs].copy()
        far_f = gest_f[:, gs].copy()
        far_m = gest_m[:, gs].copy()
        far_r = gest_r[:, gs].copy()
        muertes_c = gest.sum() * mu
        for a in (gest, gest_f, gest_m, gest_r):
            a[:, 1:] = a[:, :-1] * (1 - mu)
            a[:, 0] = 0.0
        far *= 1 - mu
        far_f *= 1 - mu
        far_m *= 1 - mu
        far_r *= 1 - mu
        gest[:, 0] = serv
        gest_f[:, 0] = serv
        gest_m[:, 0] = serv * f_mat
        gest_r[:, 0] = serv * rot_frac
        k = 3
        vac = gest[:, k] * (1 - conc)
        rvac = gest_r[:, k] * (1 - conc)
        for a in (gest, gest_f, gest_m, gest_r):
            a[:, k] *= conc
        r['retornos'][w] += vac.sum()
        dsc = vac * v('e_desc_repeticion')
        r['descartes'][w] += dsc.sum()
        r['kg_descarte'][w] += dsc.sum() * v('e_peso_cerda_desc')
        pool += vac - dsc
        rot_pool += rvac * (1 - v('e_desc_repeticion'))
        k = 10
        perd = gest[:, k] * (1 - parto)
        rperd = gest_r[:, k] * (1 - parto)
        for a in (gest, gest_f, gest_m, gest_r):
            a[:, k] *= parto
        pool += perd
        rot_pool += rperd
        r['partos'][w] = far.sum()
        nac = 0.0
        nac_m = 0.0
        for p in range(NP):
            if far[p] <= 1e-12:
                continue
            base = vivos1 if p == 0 else vivos
            fr_rot = far_r[p] / far[p]
            ba = base * (1 - fr_rot + fr_rot * v('e_vivos_rot'))
            nb = far_f[p] * ba * f_viv * c['f_vivos']
            nac += nb
            nac_m += nb * (far_m[p] / far[p])
        r['nacidos'][w] = nac
        muertes_c += lacn.sum() * mu
        destetadas = lacn[:, -1] * (1 - mu)
        lacn[:, 1:] = lacn[:, :-1] * (1 - mu)
        lacn[:, 0] = 0.0
        for p in range(NP):
            lacn[min(p + 1, NP - 1), 0] += far[p]
        for p in range(1, NP):
            d_ = destetadas[p] * desc.get(p, 1.0)
            r['descartes'][w] += d_
            r['kg_descarte'][w] += d_ * v('e_peso_cerda_desc')
            pool[p] += destetadas[p] - d_
        muertes_c += pool.sum() * mu
        pool *= 1 - mu
        rot_pool *= 1 - mu
        r['muertes_cerdas'][w] = muertes_c
        mortl = 1 - (1 - min(0.6, m_lac * c['f_mort'] * f_m * brote)) ** (1.0 / lact)
        dest = pl[-1] * (1 - mortl)
        dest_m = pl_m[-1] * (1 - mortl)
        r['muertes_lech'][w] = pl[:-1].sum() * mortl + pl[-1] * mortl
        pl[1:] = pl[:-1] * (1 - mortl)
        pl_m[1:] = pl_m[:-1] * (1 - mortl)
        pl[0] = nac
        pl_m[0] = nac_m
        r['destetados'][w] = dest
        mortr = 1 - (1 - min(0.5, m_rec * c['f_mort'] * f_m * brote)) ** (1.0 / rec)
        sale_r = nur[-1] * (1 - mortr)
        sale_rm = nur_m[-1] * (1 - mortr)
        r['muertes_rec'][w] = nur.sum() * mortr
        nur[1:] = nur[:-1] * (1 - mortr)
        nur_m[1:] = nur_m[:-1] * (1 - mortr)
        nur[0] = dest
        nur_m[0] = dest_m
        mortg = 1 - (1 - min(0.5, m_crec * c['f_mort'] * f_m * brote)) ** (1.0 / crec_s)
        sale_g = gro[-1] * (1 - mortg)
        sale_gm = gro_m[-1] * (1 - mortg)
        r['muertes_eng'][w] += gro.sum() * mortg
        gro[1:] = gro[:-1] * (1 - mortg)
        gro_m[1:] = gro_m[:-1] * (1 - mortg)
        gro[0] = sale_r
        gro_m[0] = sale_rm
        if lech and lech.get('desde', 0) <= w < lech.get('hasta', NW):
            modo = lech.get('modo', 'fijo')
            if modo == 'llenar':
                n = max(0.0, min(lech.get('max', 1000000000.0), lech['objetivo'] - sale_r))
            elif modo == 'fraccion':
                n = lech['frac'] * lech['objetivo']
            else:
                n = lech.get('n', 0.0)
            if lech.get('peso', 25) >= 20:
                r['lechones25_comprados'][w] += n
                gro[0] += n * (1 - (v('e_mort_comprado') - 1) * (m_crec + m_eng))
            else:
                r['lechones_comprados'][w] += n
                nur[0] += n * (1 - (v('e_mort_comprado') - 1) * (m_rec + m_crec + m_eng))
        morte = 1 - (1 - min(0.5, m_eng * c['f_mort'] * f_m * brote)) ** (1.0 / eng_tot)
        sale_f = fin[-1] * (1 - morte)
        sale_fm = fin_m[-1] * (1 - morte)
        r['muertes_eng'][w] += fin.sum() * morte
        fin[1:] = fin[:-1] * (1 - morte)
        fin_m[1:] = fin_m[:-1] * (1 - morte)
        fin[0] = sale_g
        fin_m[0] = sale_gm
        en_rep = pool.sum() + gest.sum() + lacn.sum()

        def esperados(H):
            e_ = 0.0
            if H <= 0:
                return 0.0
            for p in range(NP):
                dp = desc.get(min(p + 1, NP - 1), 1.0) if p + 1 < NP else 1.0
                e_ += lacn[p].sum() * desc.get(p, 1.0) if p >= 1 else 0.0
                for kk in range(gs + 1):
                    if gs - kk + lact <= H:
                        e_ += gest[p, kk] * dp
            return e_
        H = int(c.get('anticipa', 0))
        sel = 0.0
        if propia:
            disp = sale_fm * 0.5 * v('e_sel_primeriza')
            falta = max(0.0, objetivo(w + dev) - (en_rep - esperados(H + dev)) - gilt.sum())
            sel = min(disp, falta, c.get('sel_max', 1000000000.0))
            gilt[dev] += sel
            gilt_r[dev] += sel
        r['seleccionadas'][w] = sel
        vend = sale_f - sel
        r['vendidos'][w] = vend
        r['kg_vendidos'][w] = vend * c['peso_venta']
        if w >= c['inicio'] and (w - c['inicio']) % c['cada'] == 0:
            falta = objetivo(w + aclim) - (en_rep - esperados(H)) - gilt.sum()
            n = max(0.0, min(c['lote_max'], falta))
            if n > 0.01:
                e = max(1, int(c['esparcir']))
                for i in range(e):
                    gilt[aclim + i] += n / e
                r['primerizas_compradas'][w] += n
        listos = gilt[0]
        listos_r = gilt_r[0]
        gilt[:-1] = gilt[1:]
        gilt[-1] = 0.0
        gilt_r[:-1] = gilt_r[1:]
        gilt_r[-1] = 0.0
        pool[0] += listos
        rot_pool[0] += listos_r
        cg, cl, cp = (gest.sum(), lacn.sum(), pool.sum())
        r['cerdas_pool'][w] = cp
        r['cerdas_gest'][w] = cg
        r['cerdas_lact'][w] = cl
        r['madres'][w] = cp + cg + cl
        r['rotacionales'][w] = rot_pool.sum() + gest_r.sum()
        r['primerizas'][w] = gilt.sum()
        r['verracos'][w] = verr
        r['lech_lact'][w] = pl.sum()
        r['rec'][w] = nur.sum()
        r['crec'][w] = gro.sum()
        r['eng'][w] = fin.sum()
        r['kg_gest'][w] = cg * v('c_kg_gest') * 7
        r['kg_lact'][w] = cl * v('c_kg_lact') * 7
        r['kg_ds'][w] = cp * v('c_kg_ds') * 7
        r['kg_prim'][w] = gilt.sum() * v('c_kg_primeriza') * 7
        r['kg_verr'][w] = verr * v('c_kg_verraco') * 7
        r['kg_creep'][w] = dest * v('c_kg_creep')
        r['kg_rec'][w] = nur.sum() * v('c_kg_rec') / rec
        r['kg_crec'][w] = gro.sum() * v('c_kg_crec') / crec_s
        r['kg_eng'][w] = fin.sum() * (v('c_kg_eng') + extra_kg * v('e_eng_extra_kg')) / eng_tot
        ag = v('c_agua')
        r['agua_l'][w] = 7 * (cg * ag['cerda'] + cl * ag['lact'] + cp * ag['cerda'] + gilt.sum() * ag['primeriza'] + verr * ag['verraco'] + nur.sum() * ag['rec'] + gro.sum() * ag['crec'] + fin.sum() * ag['eng']) * (1 + v('c_agua_limpieza'))
        ef = v('e_efl_l')
        r['purin_l'][w] = 7 * ((cg + cp) * ef['cerda'] + cl * ef['lact'] + gilt.sum() * ef['primeriza'] + verr * ef['verraco'] + nur.sum() * ef['rec'] + gro.sum() * ef['crec'] + fin.sum() * ef['eng'])
        nn = v('e_n_plaza')
        r['n_kg'][w] = ((cg + cp + cl) * nn['cerda'] + gilt.sum() * nn['primeriza'] + verr * nn['verraco'] + nur.sum() * nn['rec'] + gro.sum() * nn['crec'] + fin.sum() * nn['eng']) / 52.0
    r['cfg'] = c
    r['eng_sem'] = eng_tot
    return r

def instalaciones(r):
    g = v('e_giro')
    plazas = dict(cerda=(r['cerdas_gest'] + r['cerdas_pool']) * g['cerda'], parto=(r['cerdas_lact'] + r['partos']) * g['parto'], primeriza=r['primerizas'] * g['primeriza'], verraco=r['verracos'] * g['verraco'], rec=r['rec'] * g['rec'], crec=r['crec'] * g['crec'], eng=r['eng'] * g['eng'])
    mod = v('e_modulo')
    obra = int(v('e_obra_sem'))
    altas = {}
    cap = {}
    for k, req in plazas.items():
        need = np.maximum.accumulate(req[::-1])[::-1]
        built = np.zeros(NW)
        actual = 0.0
        alta = np.zeros(NW)
        for w in range(NW):
            look = req[w:min(NW, w + 2)].max() if w < NW else 0.0
            if look > actual + 1e-09:
                n_mod = int(np.ceil((look - actual) / mod[k] - 1e-09))
                actual += n_mod * mod[k]
                alta[w] += n_mod * mod[k]
            built[w] = actual
        cap[k] = built
        altas[k] = alta
    return (plazas, cap, altas)

def m2(cap):
    cm = v('c_m2')
    circ = v('c_m2_circ')
    return sum((cap[k] * cm[k] * circ for k in cap))

def logro(r, meta=100.0, tol=0.95, ventana=4, hasta=2036):
    x = r['vendidos']
    mm = np.convolve(x, np.ones(ventana) / ventana, mode='full')[:NW]
    wf = sem(hasta, 1)
    ok = (mm >= meta - 1e-06) & (x >= meta * tol - 1e-06)
    w_ok = None
    for w in range(sem(2028, 1), wf):
        if ok[w:wf].all():
            w_ok = w
            break
    a30 = MES // 12 == 3
    w30 = sem(2030, 1)
    v30 = float(x[a30].sum())
    return dict(sem_logro=w_ok, fecha=None if w_ok is None else str(T0 + dt.timedelta(days=7 * w_ok)), ventas_2030=v30, min_sem_2030=float(x[a30].min()), media_2031=float(x[MES // 12 == 4].mean()), cumple2030=bool(w_ok is not None and w_ok <= w30 and (v30 >= 52 * meta - 1e-06)), min_post=float(x[w30:wf].min()), mm_min_post=float(mm[w30:wf].min()))
