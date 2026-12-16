import os
import numpy as np
from param_granjas import v
NM = 300
DM = v('dias_mes')
CAT = ('cerda_gest', 'cerda_lact', 'cerda_ds', 'primeriza', 'verraco', 'lact', 'rec', 'crec', 'eng')

def _dias(a, b):
    out = []
    a = max(a, 0.0)
    if b <= a:
        return out
    m = int(a // DM)
    while a < b and m < NM:
        fin = min(b, (m + 1) * DM)
        out.append((m, fin - a))
        a = fin
        m += 1
    return out

def _mes(t):
    m = int(t // DM)
    return m if 0 <= m < NM else None

class Cerda:
    __slots__ = ('id', 'w', 'paridad', 'padre', 'origen', 't_alta', 'madre', 'raza', 'anc', 'raza_padre', 'servicios', 'partos', 'desc', 't_baja', 'origen0')

    def __init__(s, i, padre, origen, t_alta, w=1.0, paridad=0, madre=None, raza=None, anc=None, raza_padre=None):
        s.id, s.padre, s.origen, s.t_alta, s.w, s.paridad = (i, padre, origen, t_alta, w, paridad)
        s.origen0 = origen
        s.madre, s.raza, s.anc, s.raza_padre = (madre, dict(raza or {}), set(anc or ()), raza_padre)
        s.servicios, s.partos, s.desc, s.t_baja = (0, 0, 0.0, None)

def mezcla(a, b):
    k = set(a) | set(b)
    return {x: 0.5 * a.get(x, 0.0) + 0.5 * b.get(x, 0.0) for x in k}

def simular(cfg=None):
    c = dict(m_compra=15, prenada=False, servicio='mixto', min_verraco=4, objetivo=None, mes_sitio2=None, madres1=v('c_madres_traspatio'), cerdos1=v('c_cerdos_traspatio'), madres2=12, cerdos2=160, f_vivos=1.0, f_mort=1.0, f_concepcion=1.0, retraso=0.0, sel=0.8, horizonte=NM, genetica='mixto', umbral_verraco=3, donantes=4, fallo_fundadora=False, ia_nuevo=False)
    c.update(cfg or {})
    z = lambda: np.zeros(NM)
    r = {k: z() for k in CAT}
    for k in ('nac', 'destetados', 'faenados', 'descarte_cerdas', 'descarte_verracos', 'muertes', 'retenidas', 'compras_cerdas', 'compras_verracos', 'servicios_monta', 'servicios_ia', 'canal', 'kg_gest', 'kg_lact', 'kg_creep', 'kg_crec', 'kg_eng', 'jor', 'agua_m3', 'san', 'madres', 'madres_sitio2', 'cerdos_total', 'valor', 'm2', 'servicios_maternal', 'servicios_terminal', 'dosis_ia', 'nac_maternal', 'nac_terminal'):
        r[k] = z()
    vivos = lambda par: (v('c_vivos_p1') if par == 0 else v('c_vivos')) * c['f_vivos']
    ml = min(0.95, v('c_mort_lact') * c['f_mort'])
    mr, mc, me = (min(0.9, v(k) * c['f_mort']) for k in ('c_mort_rec', 'c_mort_crec', 'c_mort_eng'))
    haz = v('c_mort_cerda_anual') * c['f_mort']
    gest, lac, ds = (v('c_gestacion'), v('c_lactancia'), v('c_destete_servicio') + c['retraso'])
    e_rec, e_crec, e_fae, e_serv = (v('c_edad_rec'), v('c_edad_crec'), v('c_edad_faena'), v('c_edad_servicio'))
    verr = []
    cerdas = []
    eventos = []
    nid = [0]

    def nuevo_id():
        nid[0] += 1
        return nid[0]

    def objetivo(t):
        m = _mes(t)
        if c['objetivo'] is not None:
            o = c['objetivo'](m if m is not None else NM - 1)
        else:
            o = c['madres1'] + (c['madres2'] if c['mes_sitio2'] is not None and m is not None and (m >= c['mes_sitio2']) else 0)
        cap = c['madres1'] + (c['madres2'] if c['mes_sitio2'] is not None and m is not None and (m >= c['mes_sitio2']) else 0)
        return min(o, cap)

    def verraco_en(t):
        for i, a, b in verr:
            if a <= t < b:
                return i
        return None
    t0 = c['m_compra'] * DM
    s0 = Cerda(nuevo_id(), 'externo', 'compra', t0, raza={'L': 0.5, 'Y': 0.5}, raza_padre='Y', anc={'fund_madre', 'fund_padre'})
    cerdas.append(s0)
    registro = [s0]
    eventos_fallo = []
    m0 = _mes(t0)
    r['compras_cerdas'][m0] += 1
    if c['fallo_fundadora']:
        tf = t0 + 21.0 + 3 * 21.0
        s0.origen = 'baja'
        s0.t_baja = tf
        mf = _mes(tf)
        r['descarte_cerdas'][mf] += 1
        r['canal'][mf] += v('c_canal_descarte') * 0.8
        reproductor_dias0 = (t0, tf)
        t0 = tf + 30.0
        s0 = Cerda(nuevo_id(), 'externo', 'compra', t0, raza={'L': 0.5, 'Y': 0.5}, raza_padre='Y', anc={'fund2_madre', 'fund2_padre'})
        cerdas.append(s0)
        registro.append(s0)
        r['compras_cerdas'][_mes(t0)] += 1
        eventos_fallo.append(reproductor_dias0)
    if c['prenada']:
        eventos.append((t0 + 55.0, 'parto', (s0, 1.0 - v('c_merma_prenada'), 'externo')))
    else:
        eventos.append((t0 + 21.0, 'servicio', s0))

    def agrega_animal_dias(cat, a, b, n):
        for m, d in _dias(a, b):
            r[cat][m] += n * d / DM

    def reproductor_dias(cerda, cat, a, b):
        for m, d in _dias(a, b):
            f = cerda.w * (1 - haz) ** ((m * DM - cerda.t_alta) / 365.0 if m * DM > cerda.t_alta else 0.0)
            r[cat][m] += f * d / DM

    def peso_vivo(cerda, t):
        return cerda.w * (1 - haz) ** max(0.0, (t - cerda.t_alta) / 365.0)
    ciclo = gest + lac + ds + 21.0 * (1 - v('c_concepcion_monta')) / v('c_concepcion_monta')

    def madres_esperadas(t, horizonte_t):
        n = 0.0
        for s in cerdas:
            if s.origen == 'baja':
                continue
            partos_mas = max(0.0, (horizonte_t - t) / ciclo)
            if s.paridad + partos_mas > v('c_partos_vida') + 0.5:
                continue
            n += peso_vivo(s, horizonte_t)
        return n
    donantes = {}

    def donante(raza, s):
        lst = donantes.setdefault(raza, ['%s%d' % (raza, i + 1) for i in range(c['donantes'])])
        for d_ in lst:
            if d_ not in s.anc and d_ != s.padre:
                return d_
        nuevo = '%s%d' % (raza, len(lst) + 1)
        lst.append(nuevo)
        return nuevo
    pend_mat = []

    def necesita_reposicion(t):
        th = t + gest + lac + e_serv + 30.0
        prev = madres_esperadas(t, th) + sum((o[0] for tt, k, o in eventos if k == 'alta_primeriza'))
        esperadas_lit = sum((1 for tp in pend_mat if tp > t)) * vivos(1) * (1 - ml) * 0.5 * (1 - mr) * (1 - mc) * (1 - me) * c['sel']
        return prev + esperadas_lit < objetivo(th) - 0.25

    def servicio(t, s):
        nonlocal verr
        if c['horizonte'] is not None and t >= c['horizonte'] * DM:
            return
        if s.origen == 'baja':
            return
        madres_ahora = sum((peso_vivo(x, t) for x in cerdas if x.origen != 'baja'))
        mm = _mes(t)
        s.servicios += 1
        if c['genetica'] == 'rotacional':
            tipo = 'maternal' if necesita_reposicion(t) else 'terminal'
            vi = verraco_en(t)
            if tipo == 'terminal' and vi is None and (madres_ahora >= c['umbral_verraco']):
                vi = nuevo_id()
                verr.append((vi, t, t + v('c_permanencia_verraco') * DM))
                r['compras_verracos'][mm] += 1
            if tipo == 'terminal' and vi is not None:
                padre = ('DU', vi)
                pc = v('c_concepcion_monta') * c['f_concepcion']
                r['servicios_monta'][mm] += peso_vivo(s, t)
            else:
                raza = 'DU' if tipo == 'terminal' else 'Y' if s.raza_padre == 'L' else 'L'
                padre = (raza, donante(raza, s))
                pc = v('c_concepcion_ia') * c['f_concepcion']
                r['servicios_ia'][mm] += peso_vivo(s, t) / pc
                r['dosis_ia'][mm] += peso_vivo(s, t) / pc * v('c_ia_dosis_servicio')
                r['jor'][mm] += v('c_jor_ia') * peso_vivo(s, t) / pc
            r['servicios_' + tipo][mm] += peso_vivo(s, t)
        else:
            usar_verraco = c['servicio'] == 'verraco' or (c['servicio'] == 'mixto' and madres_ahora >= c['min_verraco'])
            vi = verraco_en(t)
            if usar_verraco and vi is None:
                vi = nuevo_id()
                fin = t + v('c_permanencia_verraco') * DM
                verr.append((vi, t, fin))
                r['compras_verracos'][_mes(t)] += 1
            if usar_verraco and vi is not None and (vi != s.padre):
                padre = vi
                pc = v('c_concepcion_monta') * c['f_concepcion']
                r['servicios_monta'][_mes(t)] += peso_vivo(s, t)
            else:
                padre = 'ia%d' % nuevo_id()
                pc = v('c_concepcion_ia') * c['f_concepcion']
                r['servicios_ia'][mm] += peso_vivo(s, t) / pc
                r['jor'][mm] += v('c_jor_ia') * peso_vivo(s, t) / pc
            tipo = 'maternal'
        dd = 21.0 * (1 - pc) / pc
        reproductor_dias(s, 'cerda_ds', t, t + dd)
        tp = t + dd + gest
        reproductor_dias(s, 'cerda_gest', t + dd, tp)
        if tipo == 'maternal':
            pend_mat.append(tp)
        eventos.append((tp, 'parto', (s, v('c_parto'), (padre, tipo))))

    def parto(t, s, f, padre):
        m = _mes(t)
        if m is None:
            return
        if s.origen == 'baja':
            return
        if isinstance(padre, tuple) and len(padre) == 2 and isinstance(padre[1], str) and (padre[1] in ('maternal', 'terminal')):
            pinfo, tipo = padre
        else:
            pinfo, tipo = (padre, 'maternal')
        n = vivos(s.paridad) * f * peso_vivo(s, t)
        s.paridad += 1
        s.partos += 1
        r['nac'][m] += n
        r['nac_' + tipo][m] += n
        padre = (pinfo, tipo, s)
        tw = t + lac
        reproductor_dias(s, 'cerda_lact', t, tw)
        agrega_animal_dias('lact', t, tw, n)
        nd = n * (1 - ml)
        mw = _mes(tw)
        if mw is not None:
            r['destetados'][mw] += nd
            r['kg_creep'][mw] += nd * v('c_kg_creep')
            r['muertes'][mw] += n - nd
        cohorte(t, nd, padre)
        if s.paridad >= v('c_partos_vida'):
            eventos.append((tw + 5.0, 'descarte', s))
        else:
            reproductor_dias(s, 'cerda_ds', tw, tw + ds)
            eventos.append((tw + ds, 'servicio', s))

    def cohorte(tn, nd, padre):
        a1, a2, a3, a4 = (tn + lac, tn + e_rec, tn + e_crec, tn + e_fae)
        n1 = nd
        n2 = n1 * (1 - mr)
        n3 = n2 * (1 - mc)
        n4 = n3 * (1 - me)
        agrega_animal_dias('rec', a1, a2, n1)
        agrega_animal_dias('crec', a2, a3, n2)
        agrega_animal_dias('eng', a3, a4, n3)
        for a, b, n, kg, key in ((a1, a2, n1, v('c_kg_rec'), 'kg_crec'), (a2, a3, n2, v('c_kg_crec'), 'kg_crec'), (a3, a4, n3, v('c_kg_eng'), 'kg_eng')):
            tot = b - a
            for m, d in _dias(a, b):
                r[key][m] += n * kg * d / tot
                r['jor'][m] += n * v('c_jor_cerdo') * d / (e_fae - lac)
        for t, dn in ((a2, n1 - n2), (a3, n2 - n3), (a4, n3 - n4)):
            mm = _mes(t)
            if mm is not None:
                r['muertes'][mm] += dn
        eventos.append((a4, 'faena', (n4, padre, tn)))

    def faena(t, n, padre, tn):
        m = _mes(t)
        if m is None:
            return
        tipo = padre[1] if isinstance(padre, tuple) and len(padre) == 3 else 'maternal'
        hembras = 0.5 * n if tipo == 'maternal' else 0.0
        tserv = t + (e_serv - e_fae)
        tparto = tserv + gest + 4.0
        obj = min(objetivo(tparto), objetivo(tserv))
        prev = madres_esperadas(t, tparto) + sum((o[0] for tt, k, o in eventos if k == 'alta_primeriza'))
        retener = 0
        if True:
            falta = obj - prev
            retener = int(max(0.0, min(np.floor(hembras * c['sel'] + 1e-09), np.floor(falta + 0.5))))
        if retener > 0:
            r['retenidas'][m] += retener
            eventos.append((tserv, 'alta_primeriza', (retener, padre, t)))
        nf = n - retener
        r['faenados'][m] += nf
        r['canal'][m] += nf * v('c_canal')
        r['san'][m] += nf * v('c_san_cerdo')

    def alta_primeriza(t, k, padre, tsel):
        for _ in range(k):
            if isinstance(padre, tuple) and len(padre) == 3:
                pinfo, tipo, madre = padre
                if isinstance(pinfo, tuple):
                    rp, pid = pinfo
                else:
                    rp, pid = ('X', pinfo)
                raza = mezcla({rp: 1.0}, madre.raza) if madre.raza else {}
                anc = set(madre.anc) | {madre.id, pid}
                s = Cerda(nuevo_id(), pid, 'propia', tsel, madre=madre.id, raza=raza, anc=anc, raza_padre=rp)
                madre.desc += 1
            else:
                s = Cerda(nuevo_id(), padre, 'propia', tsel)
            registro.append(s)
            reproductor_dias(s, 'primeriza', tsel, t)
            for mm, d in _dias(tsel, t):
                r['kg_gest'][mm] += v('c_kg_primeriza') * d
            cerdas.append(s)
            servicio(t, s)

    def descarte(t, s):
        m = _mes(t)
        w = peso_vivo(s, t)
        s.origen = 'baja'
        s.t_baja = t
        if m is not None:
            r['descarte_cerdas'][m] += w
            r['canal'][m] += w * v('c_canal_descarte')
    while eventos:
        eventos.sort(key=lambda e: e[0])
        t, k, o = eventos.pop(0)
        if t >= NM * DM:
            continue
        if k == 'servicio':
            servicio(t, o)
        elif k == 'parto':
            parto(t, *o)
        elif k == 'faena':
            faena(t, *o)
        elif k == 'alta_primeriza':
            alta_primeriza(t, *o)
        elif k == 'descarte':
            descarte(t, o)
    for i, a, b in verr:
        reproductor_dias(Cerda(0, None, 'v', a), 'verraco', a, min(b, NM * DM))
        mb = _mes(b)
        if mb is not None:
            r['descarte_verracos'][mb] += 1
            r['canal'][mb] += v('c_canal_verraco')
    r['kg_gest'] += (r['cerda_gest'] * v('c_kg_gest') + r['cerda_ds'] * v('c_kg_ds') + r['verraco'] * v('c_kg_verraco')) * DM
    r['kg_lact'] += r['cerda_lact'] * v('c_kg_lact') * DM
    rep = r['cerda_gest'] + r['cerda_lact'] + r['cerda_ds']
    r['madres'] = rep
    r['jor'] += (rep * v('c_jor_cerda') + (r['primeriza'] + r['verraco']) * v('c_jor_otro')) / 12.0
    r['jor'] += (r['kg_gest'] + r['kg_lact'] + r['kg_crec'] + r['kg_eng']) / 1000.0 * v('c_jor_t_alim')
    r['san'] += (rep + r['primeriza'] + r['verraco']) * v('c_san_repr') / 12.0
    ag = v('c_agua')
    litros = (r['cerda_gest'] + r['cerda_ds']) * ag['cerda'] + r['cerda_lact'] * ag['lact'] + r['primeriza'] * ag['primeriza'] + r['verraco'] * ag['verraco'] + r['rec'] * ag['rec'] + r['crec'] * ag['crec'] + r['eng'] * ag['eng']
    r['agua_m3'] = litros * DM / 1000.0 * (1 + v('c_agua_limpieza'))
    m2 = v('c_m2')
    r['m2'] = ((r['cerda_gest'] + r['cerda_ds']) * m2['cerda'] + r['primeriza'] * m2['primeriza'] + r['cerda_lact'] * m2['parto'] + r['verraco'] * m2['verraco'] + r['rec'] * m2['rec'] + r['crec'] * m2['crec'] + r['eng'] * m2['eng']) * v('c_m2_circ')
    r['cerdos_total'] = rep + r['primeriza'] + r['verraco'] + r['lact'] + r['rec'] + r['crec'] + r['eng']
    lb = v('lb_kg') * v('c_valor_lb')
    r['valor'] = (rep + r['primeriza']) * v('c_precio_cerda') + r['verraco'] * v('c_precio_verraco') + r['rec'] * 17 * lb + r['crec'] * 42 * lb + r['eng'] * 80 * lb + r['lact'] * 5 * lb
    for a_, b_ in eventos_fallo:
        for mm, d in _dias(a_, b_):
            r['cerda_ds'][mm] += d / DM
            r['kg_gest'][mm] += v('c_kg_ds') * d
    r['cfg'] = c
    r['verracos'] = [(i, a / DM, b / DM) for i, a, b in verr]
    r['registro'] = [dict(id=x.id, madre=x.madre, padre=x.padre if not isinstance(x.padre, tuple) else x.padre[1], raza_padre=x.raza_padre, raza={k: round(val, 4) for k, val in x.raza.items()}, anc=sorted((str(a) for a in x.anc)), alta_dia=round(x.t_alta, 1), baja_dia=None if x.t_baja is None else round(x.t_baja, 1), servicios=x.servicios, partos=x.partos, hijas_retenidas=x.desc, origen=x.origen0, estado='baja' if x.origen == 'baja' else 'activa') for x in registro]
    return r

def anual(x):
    return np.asarray(x, float)[:NM].reshape(25, 12).sum(1)

def media_anual(x):
    return np.asarray(x, float)[:NM].reshape(25, 12).mean(1)
