import os
import sys, json, os, copy
None
import plan_c
L = plan_c.L
plan_c.instala()
np = L.np
S = L.S
G = S.G
DF = 1 / 1.1 ** np.arange(1, 26)
RAIZ = os.path.dirname(os.path.abspath(__file__))
PLANES = os.path.join(RAIZ, 'datos') + os.sep
CORR = {'retencion_futura', 'reserva_sin_duplicar', 'transferencia_prudente', 'valor_trabajo_administrativo', 'caja_mensual_completa', 'dependencias', 'calendario', 'redondeo', 'fechas_reales'}
CAMAL = {'tarifa': 8.0}
PROPUESTAS = {'A': dict(plan=PLANES + 'plan_A.json', tope=100000.0, nombre='Eficiencia económica'), 'B': dict(plan=PLANES + 'plan_B.json', tope=200000.0, nombre='Mayor cobertura y empleo'), 'C': dict(plan=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'salidas', 'planes', 'C.json'), tope=200000.0, nombre='Reproducción propia y autoabastecimiento')}
GRUPO_CARNES = ('POC', 'POB', 'CEC', 'CEK', 'CHP')
ETAPA = GRUPO_CARNES + ('CHL', 'CHC', 'CHA', 'CEE', 'CEB', 'GAC', 'GAB', 'LEC')
EST = dict(adm=None, camal=np.zeros(25), choque={}, fc={})
MODS_CM = [m for m in list(sys.modules.values()) if m is not None and str(getattr(m, '__file__', '')).startswith(RAIZ) and hasattr(m, 'caja_mensual')]
MODS_SIM = [m for m in list(sys.modules.values()) if m is not None and str(getattr(m, '__file__', '')).startswith(RAIZ) and hasattr(m, 'simular')]
CM0 = S.caja_mensual
SIM0 = S.simular
EV0 = L.ev
TR0 = L.transf

def teca_jornales():
    T = S.TECA
    jr = np.zeros(S.NY)
    for c, n in enumerate(T['arb']):
        if n <= 0:
            continue
        ha = n / T['dens']
        for y in range(c, S.NY):
            e = y - c
            jr[y] += T['jest'] * ha if e == 0 else T['jm1'] * ha if e <= 4 else T['jm2'] * ha if e <= 20 else 0
    return jr

def _extra_anual():
    x = {}
    for y in range(25):
        if EST['camal'][y] > 0:
            x[y] = (list(range(12)), float(EST['camal'][y]))
    for y, (ms, a) in EST['choque'].items():
        m0, a0 = x.get(y, ([], 0.0))
        x[y] = (sorted(set(m0) | set(ms)) if m0 else ms, a0 + a)
    return x

def caja_mensual_c(plan, esc='esperado', meses=36, **kw):
    r = CM0(plan, esc=esc, meses=meses, **kw)
    un = np.array(r['unidad'], float)
    ap = np.array(r['aporte'], float)
    cambio = False
    if 'fechas_reales' in CORR and G.get('cal_real') and G.get('poc_mixto') and ('POC' in plan['b']):
        pm = G['poc_mixto']
        ms = S.CAL_REAL[S.CAL_TIPO.get('POC', 'q1')]
        q1 = S.CAL_REAL['q1']
        for y in range(max(1, pm['desde']), min(len(plan['b']['POC']), meses // 12)):
            adj = float(plan['b']['POC'][y]) * pm['dinv']
            if abs(adj) < 1e-09 or tuple(ms) == tuple(q1):
                continue
            for m in q1:
                un[y * 12 + m] += adj / len(q1)
                ap[y * 12 + m] += adj / len(q1)
            for m in ms:
                i = y * 12 + m
                if 0 <= i < len(un):
                    un[i] -= adj / len(ms)
                    ap[i] -= adj / len(ms)
            cambio = True
    if 'caja_mensual_completa' in CORR and plan.get('teca', True):
        jr = teca_jornales()
        cambio = True
        for y in range(meses // 12):
            c = jr[y] * G['jornal'] / 12.0
            un[y * 12:(y + 1) * 12] -= c
            ap[y * 12:(y + 1) * 12] -= c
    for y in range(25):
        if EST['camal'][y] > 0:
            for mm in range(12):
                i = y * 12 + mm
                if i < len(un):
                    un[i] -= EST['camal'][y] / 12.0
                    ap[i] -= EST['camal'][y] / 12.0
                    cambio = True
    for y, (ms, a) in EST['choque'].items():
        for mm in ms:
            i = y * 12 + mm
            if i < len(un):
                un[i] -= a / len(ms)
                ap[i] -= a / len(ms)
                cambio = True
    if cambio:
        r = dict(r, unidad=un, aporte=ap, acum_unidad=np.cumsum(un), acum_aporte=np.cumsum(ap), nec_caja_unidad=float(-min(0.0, np.cumsum(un).min())))
    return r

def simular_c(pl, *a, **kw):
    d = SIM0(pl, *a, **kw)
    x = _extra_anual()
    if x:
        R = d['R'] if 'R' in d else d
        for y, (ms, amt) in x.items():
            for k in ('aporte', 'caja_unidad', 'economico', 'operativo'):
                if k in R:
                    R[k] = np.array(R[k], float)
                    R[k][y] -= amt
        R['camal'] = np.array(EST['camal'], float)
    return d
for m in MODS_CM:
    m.caja_mensual = caja_mensual_c
for m in MODS_SIM:
    m.simular = simular_c

def _aprende(un, fc):
    for y in range(25):
        a, b = (un[y * 12:(y + 1) * 12].sum(), fc[y * 12:(y + 1) * 12].sum())
        if abs(a - b) > max(2000.0, 0.03 * np.abs(fc[y * 12:(y + 1) * 12]).sum()):
            return y
    return 25

def transf_c(pl, d, k):
    if not CORR & {'retencion_futura', 'reserva_sin_duplicar', 'transferencia_prudente'}:
        return TR0(pl, d, k)
    R = d['R']
    ny = 25
    un = np.array(L.caja_mensual(pl, meses=12 * ny)['unidad'], float)
    rep = np.array(R['reposicion'][:ny], float)
    t0 = next((i for i in range(ny) if rep[i] > 1), None)
    prov = 0.0 if t0 is None else max(float(rep[t0:].mean()), max((float(rep[t0:t0 + j + 1].mean()) for j in range(ny - t0))))
    egr = np.maximum(0.0, -un)
    cp = 0.0 if 'reserva_sin_duplicar' in CORR else 1.0
    ese = np.array([(R['costos'][y] + R['mo_contratada'][y] + R['estructura'][y] + R['coord'][y] + cp * R['com_personal'][y] + EST['camal'][y]) / 12.0 for y in range(ny)])
    resv = k * np.repeat(ese, 12)
    fc = EST['fc'].get('un') if 'transferencia_prudente' in CORR else None
    fres = EST['fc'].get('resv') if 'transferencia_prudente' in CORR else None
    yl = _aprende(un, fc) if fc is not None else 0
    EST['fc']['yl'] = 2027 + yl
    bal = 0.0
    inj_y = np.zeros(ny)
    T = np.zeros(ny)
    fondo = 0.0
    inj_m = np.zeros(12 * ny)
    bal_m = np.zeros(12 * ny)
    fondo_y = np.zeros(ny)
    for m in range(12 * ny):
        y = m // 12
        bal += un[m]
        if bal < resv[m]:
            inj_y[y] += resv[m] - bal
            inj_m[m] = resv[m] - bal
            bal = resv[m]
        if m % 12 == 11:
            if t0 is not None and y >= t0:
                fondo = max(0.0, fondo + prov - rep[y])
            usa = fc is not None and y < yl
            uf = fc if usa else un
            rf = fres if usa else resv
            if m < int(np.argmin(np.cumsum(uf))):
                continue
            fut = np.cumsum(uf[m + 1:])
            minS = float(min(0.0, fut.min())) if len(fut) else 0.0
            hold = max(egr[max(0, m - 11):m + 1].sum() / 6.0, k * ese[y]) + fondo
            need = hold - minS
            if 'retencion_futura' in CORR and len(fut):
                need = max(need, float(np.max(rf[m + 1:] - fut)) + fondo)
            t = max(0.0, bal - need)
            T[y] = t
            bal -= t
        bal_m[m] = bal
        if m % 12 == 11:
            fondo_y[y] = fondo
    EST['inj_m'] = inj_m
    EST['bal_m'] = bal_m
    EST['fondo_y'] = fondo_y
    EST['un_m'] = un
    if EST['fc'].get('capturar'):
        EST['fc'].update(un=un.copy(), resv=resv.copy(), capturar=False)
    EST['reserva_mes'] = resv
    EST['saldo_final'] = bal
    return (float(inj_y.sum()), inj_y, T, float(-min(0.0, np.cumsum(un).min())))
L.transf = transf_c

def adm_orden(R):
    tot = np.array(R['jornales'][:25], float) - np.array(R['com_fte'][:25], float) * 250.0 - teca_jornales()[:25]
    return np.array([min(G['adm_orden'], G['adm_fijo'] + G['adm_frac'] * t) if t > 0 else 0.0 for t in tot])

def ev_c(pl, *a, **kw):
    res = EV0(pl, *a, **kw)
    if 'valor_trabajo_administrativo' in CORR and EST['adm'] is not None:
        o = res[1] if isinstance(res, tuple) else res
        va = float((EST['adm'] * DF).sum())
        o['e20'] = round(o['e20'] - 20.0 * va)
        if 'e25' in o:
            o['e25'] = round(o['e25'] - 25.0 * va)
    return res
L.ev = ev_c

def prepara(pl):
    G['orden_y'] = [7]
    EST['adm'] = None
    EST['camal'] = np.zeros(25)
    guarda = set(CORR)
    CORR.discard('valor_trabajo_administrativo')
    fc = dict(EST['fc'])
    EST['fc'] = {}
    d = EV0(pl, full=True)[2]
    CORR.clear()
    CORR.update(guarda)
    EST['fc'] = fc
    if 'valor_trabajo_administrativo' in CORR:
        EST['adm'] = adm_orden(d['R'])
        G['orden_y'] = [7 - x / G['jor_anio'] for x in EST['adm']]
    Lv = SIM0(pl, detalle=True)['L']
    cerdos = np.array([10.0 * sum((float(Lv[a][y]) for a in ('CEC', 'CEK', 'CER') if a in Lv)) + float((G.get('granjas_camal') or [0.0] * 25)[y]) for y in range(25)])
    EST['cerdos'] = cerdos
    EST['camal'] = cerdos * float(CAMAL['tarifa'])
    return pl

def carga(pid, E_extra=None, mods=None, archivo=None):
    f = archivo or PROPUESTAS[pid]['plan']
    src = json.load(open(f))
    e30 = src['spec'].get('E30', {})
    E = dict(plan_c.E9)
    E.update({k: v for k, v in e30.items() if k != '_spec'})
    E.update(E_extra or {})
    restaura_base()
    restaura_inversiones()
    spec, pl = L.setup(src['origen'], E, e30.get('_spec'))
    restaura_jornales()
    pl = aplica(pl, mods)
    prepara(pl)
    _choques_planificados(pl, mods)
    return (spec, pl, src)

def _choques_planificados(pl, mods):
    for m in mods or []:
        if m == 'renta25':
            d0 = SIM0(pl, detalle=True)
            for y in range(25):
                t = 0.25 * max(0.0, float(d0['R']['operativo'][y]) - float(EST['camal'][y]))
                if t > 0:
                    _suma_choque(y, list(range(12)), t)
        elif m.startswith('fijo'):
            for y in range(1, 25):
                _suma_choque(y, list(range(12)), float(m[4:]))
        elif m.startswith('pozo'):
            _suma_choque(int(m[4:]), [0], 10000.0)

def _suma_choque(y, ms, amt):
    m0, a0 = EST['choque'].get(y, ([], 0.0))
    EST['choque'][y] = (sorted(set(m0) | set(ms)), a0 + amt)

def plan_donante(pid):
    return json.load(open(PROPUESTAS[pid]['plan']))['plan']

def primer_anio(b, a):
    return next((i for i, x in enumerate(b.get(a, [])) if x > 1e-09), None)

def ajusta_dependencias(pl, y1):
    b = pl['b']
    FIX = S.FIX
    for k, y in list(pl['fix'].items()):
        if y is None or y < y1 or k not in FIX:
            continue
        usan = [a for a in FIX[k].get('req', []) if a in b and sum(b[a]) > 1e-09]
        if not usan:
            pl['fix'][k] = None
            continue
        if all((a in ETAPA for a in usan)):
            ini = min((primer_anio(b, a) for a in usan))
            if y < ini:
                pl['fix'][k] = ini
    return pl

def sin_galpones(pl):
    b = pl['b']
    if pl['wat'].get('TEC') is not None and (not any((sum(b.get(a, [])) > 1e-09 for a in ('POC', 'POB')))):
        for mod in list(sys.modules.values()):
            W = getattr(mod, 'WAT', None) if mod is not None and str(getattr(mod, '__file__', '')).startswith(RAIZ) else None
            if isinstance(W, dict) and 'TEC' in W:
                W['TEC']['vida'] = 99
    return pl

def aplica(pl, mods):
    b = pl['b']
    nd = len(b['GUR'])
    for m in mods or []:
        if m.startswith('carnes') and m[6:].isdigit():
            k = int(m[6:])
            if k:
                y1 = anio_carnes(pl)
                bloques = ('pl', 'cer') if 'dependencias' in CORR else ('pl', 'cer', 'chac')
                for g in bloques:
                    pl = L.mueve(pl, (g, 'sh', k))
                pl = L.mueve(pl, ('L1', 'PAJ', k))
                b = pl['b']
                if 'dependencias' in CORR and y1 is not None:
                    pl = ajusta_dependencias(pl, y1)
                    sf = pl['com'].get('srv_fijo')
                    if sf:
                        pl['com']['srv_fijo'] = {l: y + k if y >= y1 else y for l, y in sf.items()}
        elif m in ('sincarnes', 'sincarnes_rutas'):
            y1 = anio_carnes(pl)
            for a in ETAPA if 'dependencias' in CORR else GRUPO_CARNES:
                if a in b:
                    b[a] = [0.0] * len(b[a])
            if 'dependencias' in CORR and y1 is not None:
                pl = sin_galpones(ajusta_dependencias(pl, y1))
                if m == 'sincarnes':
                    sf = pl['com'].get('srv_fijo')
                    if sf:
                        pl['com']['srv_fijo'] = {l: y for l, y in sf.items() if y < y1}
            else:
                for o_ in ('SALm', 'SALA'):
                    pl['fix'][o_] = None
            pl['com']['locales'] = {l: y for l, y in pl['com']['locales'].items() if l not in ('JIP', 'PAJ')}
            pl['com']['cerdas_compradas'] = []
        elif m == 'carnesB':
            don = plan_donante('B')
            for a in ('POC', 'CEC', 'CEK', 'CHP'):
                b[a] = (list(don['b'].get(a, [])) + [0.0] * nd)[:nd]
            pl['fix']['SALA'] = don['fix']['SALA']
            pl['com']['locales'] = dict(don['com']['locales'])
            pl['com']['cerdas_compradas'] = list(don['com'].get('cerdas_compradas') or [])
        elif m == 'polloB':
            don = plan_donante('B')
            b['POC'] = (list(don['b'].get('POC', [])) + [0.0] * nd)[:nd]
            pl['com']['locales'] = dict(don['com']['locales'])
        elif m == 'piloto':
            for a, q in (('POL', [0, 4, 2, 1, 1]), ('CER', [0, 0.5, 0, 0, 0])):
                v = (list(b.get(a, [0.0] * nd)) + [0.0] * nd)[:nd]
                for i, x in enumerate(q):
                    v[i] += x
                b[a] = v
            pl['fix']['FAE'] = 1
            i0 = next((i for i, x in enumerate(b['MZP']) if x > 0.02))
            b['MZP'][i0] -= 0.02
        elif m == 'pollo90' or m == 'pollo95':
            f = 0.9 if m == 'pollo90' else 0.95
            for c, dd in S.COM17['M']['pollo']['precios'].items():
                for kk in dd:
                    dd[kk] *= f
        elif m == 'maiz120':
            G['p_maiz_c'] *= 1.2
        elif m == 'sinmaychp':
            S.COM17['M']['chp']['precios'].pop('MAY', None)
        elif m == 'guajor2':
            for mod, a, j in JOR0.values():
                mod.A[a]['jor'] = 2 * j
        elif m.startswith('camal'):
            CAMAL['tarifa'] = float(m[5:])
    if hasattr(L, 'C17') and hasattr(L.C17, '_MEMO'):
        L.C17._MEMO.clear()
    return pl

def _jor_originales():
    out = {}
    for mod in [S, sys.modules.get('capa_j')]:
        if mod is None:
            continue
        for a in ('GUR', 'GUL', 'GUB', 'GUF', 'PRE'):
            if a in mod.A:
                out[id(mod), a] = (mod, a, mod.A[a]['jor'])
    return out
JOR0 = _jor_originales()

def _inv_originales():
    out = {}
    for mod in list(sys.modules.values()):
        if mod is None or not str(getattr(mod, '__file__', '')).startswith(RAIZ):
            continue
        for nom, campo in (('A', 'inv'), ('FIX', 'c'), ('WAT', 'c')):
            dd = getattr(mod, nom, None)
            if not isinstance(dd, dict):
                continue
            for k, v in dd.items():
                if isinstance(v, dict) and campo in v and ((id(v), campo) not in out):
                    out[id(v), campo] = (v, campo, v[campo])
    return out
INV0 = _inv_originales()
NOMBRES_BASE = ('A', 'FIX', 'WAT', 'G', 'PROD', 'UB', 'TECA', 'LAND', 'P13', 'COM17', 'AVI')

def _base():
    out = {}
    for mod in list(sys.modules.values()):
        if mod is None or not str(getattr(mod, '__file__', '')).startswith(RAIZ):
            continue
        for nom in NOMBRES_BASE:
            dd = getattr(mod, nom, None)
            if isinstance(dd, dict) and id(dd) not in out:
                out[id(dd)] = (dd, copy.deepcopy(dd))
    return out

def _restaura(obj, snap):
    for k, v in snap.items():
        if isinstance(v, dict) and isinstance(obj.get(k), dict):
            _restaura(obj[k], v)
        else:
            obj[k] = copy.deepcopy(v)
BASE = _base()

def restaura_base():
    for obj, snap in BASE.values():
        _restaura(obj, snap)

def restaura_inversiones():
    for v, campo, x in INV0.values():
        v[campo] = x

def restaura_jornales():
    for mod, a, j in JOR0.values():
        mod.A[a]['jor'] = j
PLAN_MODS = ('carnes', 'sincarnes', 'sincarnes_rutas', 'carnesB', 'polloB', 'piloto', 'renta', 'fijo', 'pozo', 'camal')

def tir(cf):
    cf = np.array(cf, float)
    f = lambda r: float((cf / (1 + r) ** np.arange(1, len(cf) + 1)).sum())
    lo, hi = (-0.9, 3.0)
    if f(lo) * f(hi) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return mid

def mide(pl):
    p, o, d, T, inj = L.ev(pl, full=True)
    R = d['R']
    T = np.array(T, float)
    inj = np.array(inj, float)
    g = np.array(R['gasto_com'][:25], float)
    ev = np.array(R['evitado'][:25], float)
    reg = float(T[15:25].mean())
    o.update(cob41=float((T[:15] + ev[:15]).sum() / g[:15].sum()), cob51=float((T + ev).sum() / g.sum()), T41=float(T[:15].sum()), T51=float(T.sum()), ev41=float(ev[:15].sum()), ev51=float(ev.sum()), evit_reg=float(ev[15:25].mean()), madur=next((2027 + y for y in range(25) if all((T[k] >= 0.9 * reg for k in range(y, 25)))), None), tir_mon=tir(T - inj), tir_inst=tir(T - inj + ev), emp=round(o['emp_prod'] + o['emp_com'], 1), camal=float((EST['camal'] * DF).sum()), cerdos_reg=float(np.mean(EST.get('cerdos', np.zeros(25))[15:25])), aprende=EST['fc'].get('yl'))
    cu = np.array(R['caja_unidad'][:25], float)
    un = EST.get('un_m')
    F = np.array(un, float)[:300].reshape(25, 12).sum(1) if un is not None and len(un) >= 300 else cu.copy()
    o['_F'] = F
    o['_cu'] = cu
    o['vancj_imputacion'] = o.get('vancj')
    if 'calendario' in CORR:
        o['vancj'] = float((F * DF).sum())
        o['e20'] = o['e20'] + float(((F - cu) * DF).sum())
    if 'redondeo' in CORR:
        o['bind'] = float(((T + ev - inj) * DF).sum())
        if 'calendario' in CORR:
            adm = EST['adm'] if 'valor_trabajo_administrativo' in CORR and EST['adm'] is not None else np.zeros(25)
            o['e20'] = float(((np.array(R['economico'][:25], float) + F - cu) * DF).sum() - 20.0 * (np.array(adm[:25], float) * DF).sum())
    o['_T'] = T
    o['_inj'] = inj
    o['_R'] = R
    o['_d'] = d
    o['_p'] = p
    o['_ev'] = ev
    o['_g'] = g
    return o

def evalua(pid, E_extra=None, mods=None, fc_mods=None, archivo=None, politica=True, choques=None):
    mods = list(mods or [])
    if fc_mods is None:
        fc_mods = [m for m in mods if m.startswith(PLAN_MODS)]
    tarifa0 = CAMAL['tarifa']
    try:
        EST['fc'] = {}
        EST['choque'] = {}
        if politica and 'transferencia_prudente' in CORR:
            spec, pl, src = carga(pid, None, fc_mods, archivo)
            EST['fc']['capturar'] = True
            mide(pl)
            CAMAL['tarifa'] = tarifa0
        EST['choque'] = {}
        spec, pl, src = carga(pid, E_extra, mods, archivo)
        for y, (ms, a) in (choques or {}).items():
            _suma_choque(y, ms, a)
        o = mide(pl)
        o['_src'] = src
        o['_spec'] = spec
        return o
    finally:
        CAMAL['tarifa'] = tarifa0
        EST['choque'] = {}

def anio_carnes(pl):
    b = pl['b']
    ys = [next((i for i, x in enumerate(b.get(a, [])) if x > 1e-09), None) for a in ('POC', 'CEC', 'CEK', 'CHP')]
    ys = [y for y in ys if y is not None]
    return min(ys) if ys else None

def regla(pid, E_obs=None, mods_obs=None, tope=None, kmax=None, archivo=None, permisos=True, validacion_comercial=True, contratacion=True):
    tope = tope or PROPUESTAS[pid]['tope']
    spec, pl, src = carga(pid, None, None, archivo)
    y1 = anio_carnes(pl)
    nd = len(pl['b']['GUR'])
    kmax = nd - 1 - y1 if kmax is None else kmax
    base = [m for m in mods_obs or []]
    cancel = evalua(pid, E_obs, base + ['sincarnes'], archivo=archivo, politica=False)
    mod_cancel = 'sincarnes'
    if 'dependencias' in CORR:
        c2 = evalua(pid, E_obs, base + ['sincarnes_rutas'], archivo=archivo, politica=False)
        if c2['e20'] > cancel['e20']:
            cancel = c2
            mod_cancel = 'sincarnes_rutas'
    filas = []
    if not (permisos and validacion_comercial and contratacion):
        return dict(k=None, decision='no se ejecuta: falta permiso, validación comercial o contratación', anio_decision=2026 + y1, filas=filas, cancel=dict(_res(cancel), mod=mod_cancel))
    limite = max(tope, cancel['ext'])
    for k in range(kmax + 1):
        o = evalua(pid, E_obs, base + (['carnes%d' % k] if k else []), archivo=archivo, politica=False)
        ok1 = o['ext'] <= limite + 0.5
        ok2 = o['e20'] > cancel['e20']
        ok3 = not o['fallas']
        filas.append(dict(k=k, ext=o['ext'], e20=o['e20'], ok_tope=ok1, ok_valor=ok2, ok_factible=ok3, fallas=o['fallas']))
        if ok1 and ok2 and ok3:
            return dict(k=k, decision='se ejecuta' if k == 0 else 'se posterga %d año%s' % (k, '' if k == 1 else 's'), anio_decision=2026 + y1, anio_inicio=2027 + y1 + k, filas=filas, cancel=dict(_res(cancel), mod=mod_cancel))
        if not ok2 and k == 0 and (cancel['ext'] <= tope + 0.5):
            return dict(k=None, decision='no se ejecuta: sin valor prospectivo', anio_decision=2026 + y1, filas=filas, cancel=dict(_res(cancel), mod=mod_cancel))
    return dict(k=None, decision='no se ejecuta en el horizonte del plan', anio_decision=2026 + y1, filas=filas, cancel=dict(_res(cancel), mod=mod_cancel))

def _res(o):
    return {k: o.get(k) for k in ('ext', 'e20', 'vancj', 'bind', 'treg', 'cobT', 'mod')}
K = ('ext', 'vancj', 'e20', 'bind', 'treg', 'evit', 'evit_reg', 'cobT', 'cob41', 'cob51', 'T41', 'T51', 'ev41', 'ev51', 'emp', 'emp_prod', 'emp_com', 'hpico', 'prim', 'prims', 'madur', 'tir_mon', 'tir_inst', 'camal', 'cerdos_reg', 'fallas', 'aprende')

def corto(o):
    return {k: o.get(k) for k in K}

# rotación del maní de A y C (corrección agronómica de los planes aprobados)
import rotacion
