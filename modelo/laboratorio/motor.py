# -*- coding: utf-8 -*-
"""Laboratorio SSEE: carga de una corrida, preparación del escenario y medición completa de un plan.
Importar después de fijar sys.path. Todo el estado del modelo es global: una especificación por proceso."""
import sys, os, json, copy, hashlib
os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import numpy as np
import v13
from v13 import *
import comercial17 as C17, com18
J0 = json.load(open('/home/claude/v13/avicola13.json')); JJ = J0['mod']; KC = 3*J0['pres']['canas']/JJ['ub_poc']
AVI = dict(guad=dict(JJ, canas_lote=KC), conv=dict(JJ, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5))
DF25 = 1 / 1.1 ** np.arange(1, 26)

def preparar(spec, stress=None):
    stress = stress or {}
    avi = dict(AVI[spec.get('avi', 'conv')])
    esc = dict(spec.get('esc', {})); esc['comercial'] = True
    for k in ('f_precio', 'f_costo', 'f_dem', 'f_agua', 'f_part', 'cana'):
        if k in stress: esc[k] = stress[k]
    escenario13(spec.get('tec', 'cen'), spec.get('precio', 'loc'), avi=avi, **esc)
    for k, v in spec.get('ub', {}).items(): UB[k] = v
    if stress.get('f_inv_p'):                                  # 13/12: inversión más cara dentro de la optimización (obras, actividades, agua y galpón)
        fi_ = stress['f_inv_p']
        for a_ in S.AK: A[a_]['inv'] = A[a_]['inv'] * fi_
        for k_ in FIX: FIX[k_]['c'] = FIX[k_]['c'] * fi_
        for k_ in WAT: WAT[k_]['c'] = WAT[k_]['c'] * fi_
        if G.get('poc_mixto'): G['poc_mixto'] = dict(G['poc_mixto'], dinv=G['poc_mixto']['dinv'] * fi_)
        if G.get('poc_sec'): G['poc_sec'] = dict(G['poc_sec'], cg=G['poc_sec']['cg'] * fi_)
    # 13/12/2026: instalación según destino. Las 100 gallinas de la casa no piden la planta de balanceado de 1 a 2 t por hora:
    # alcanza el molino de martillos y la mezcladora chicos (USD 400) que el modelo ya tenía.
    if 'GAP' in FIX.get('MOL2', {}).get('req', []) and 'MOL' in FIX:
        FIX['MOL2']['req'] = [a for a in FIX['MOL2']['req'] if a != 'GAP']; FIX['MOL']['req'] = list(FIX['MOL']['req']) + ['GAP']; FIX['MOL']['alt'] = ['MOL2']
    com18.P18.update(spec.get('p18', {})); C17.P.update(spec.get('c17', {})); C17.P['estructura'] = None
    if 'fund' in spec:
        import v8; v8.FUND = spec['fund']
    for k, v in spec.get('g', {}).items(): G[k] = v
    for k, v in spec.get('p13', {}).items(): P13[k] = v
    if stress.get('f_orden'):                                  # iteración 23: disponibilidad de la Orden (1,0 = 25 personas; 0,8 = 20; 0,6 = 15)
        G['sunk_frac'] = G.get('sunk_frac', 1.0) * stress['f_orden']; G['obra_frac'] = G.get('obra_frac', 1.0) * stress['f_orden']
    if spec.get('p_canap') is not None and 'canap' in S.COM17['M']:   # precio de la caña curada en origen (Orden: USD 7; referencia conservadora: USD 5)
        PROD['canap']['s2'] = float(spec['p_canap']); S.COM17['M']['canap']['precios']['ORI'] = {'pueblo': float(spec['p_canap']), 'ciudad': float(spec['p_canap'])}

def cargar(path):
    r = json.load(open(path)); return r['spec'], copy.deepcopy(r['plan']), r

def medir_lab(pl, gasto_ref=None):
    """Métricas de decisión: efectivo externo de la caja mensual, VAN del aporte y económico a 25 y 20 en 25 años,
    jornal de equilibrio, aporte y cobertura de régimen, cobertura sostenida con fondo de reposición, empleo."""
    d = simular(pl, detalle=True); R = d['R']
    cm = caja_mensual(pl, meses=300); un = np.array(cm['unidad'])
    acum = np.cumsum(un); ext = float(-min(0.0, acum.min()))
    ny = 25; ap = np.array(R['aporte'][:ny]); cj = np.array(R['caja_unidad'][:ny]); ev = np.array(R['evitado'][:ny])
    jh = np.array(R['jor_hundidos'][:ny]); gasto = np.array(R['gasto_com'][:ny]); rep = np.array(R['reposicion'][:ny])
    van_ap = float((ap*DF25).sum()); pj = float((jh*DF25).sum())
    e25 = van_ap - 25*pj; e20 = van_ap - 20*pj
    # VAN monetario de la explotación (caja de la unidad, sin ahorro alimentario)
    van_cj = float((cj*DF25).sum())
    # fondo de reposición: provisión anual constante desde la primera reposición
    t0 = next((i for i in range(ny) if rep[i] > 1), None)
    if t0 is None: prov = 0.0; cobf = ap / gasto
    else:
        prov = max(float(rep[t0:].mean()), max(float(rep[t0:t0+k+1].mean()) for k in range(ny - t0)))
        cobf = (ap + rep - np.where(np.arange(ny) >= t0, prov, 0.0)) / gasto
    sost = next((2027 + i for i in range(ny) if all(cobf[j] >= 0.6 for j in range(i, ny))), None)
    reg = slice(15, 25)
    emp = float(np.mean((np.array(R['jor_contratados'][:ny]))[reg]) / 250.0)
    neg = sorted(p for p, v in d['prod'].items() if np.min(np.array(v, float)[:ny]) < -1.0)
    L = d['L']; tierra = {}
    for cl, av in LAND.items():
        u = max(sum(L[a][y]*A[a]['land'][1] for a in L if A[a]['land'][0] == cl) for y in range(ny))
        if u > av + 5e-3: tierra[cl] = (round(float(u), 2), round(float(av), 2))
    jmx = float(np.max(np.array(R['h_pico'][:ny])))   # 14/12: pico de contratados con la disponibilidad de la Orden de cada año (misma regla que el optimizador)
    # instalaciones requeridas: toda actividad con escala necesita sus instalaciones construidas ese año o antes
    falta_inst = []
    for k_, F_ in FIX.items():
        req_ = [a_ for a_ in F_.get('req', []) if a_ in L]
        if not req_: continue
        y1_ = next((y for y in range(ny) if any(L[a_][y] > 1e-6 for a_ in req_)), None)
        if y1_ is None: continue
        yk_ = pl['fix'].get(k_)
        alt_ = [k2 for k2, F2 in FIX.items() if k2 != k_ and set(F2.get('req', [])) >= set(req_) and pl['fix'].get(k2) is not None and pl['fix'][k2] <= y1_]
        if k_ == 'MOL' and pl['fix'].get('MOL2') is not None and pl['fix']['MOL2'] <= y1_: alt_.append('MOL2')   # la planta grande también muele para las gallinas
        if (yk_ is None or yk_ > y1_) and not alt_: falta_inst.append(k_)
    contrat_ok = jmx <= G.get('hired_max_mes', 1e9) + 1e-6
    # reglas del optimizador que la búsqueda por simulación también debe cumplir
    reglas = []
    bb = pl['b']; ndp = len(next(iter(bb.values())))
    for a_ in bb:
        if a_ not in A: continue
        for y_ in range(ndp):
            prev_ = sum(bb[a_][:y_])
            if bb[a_][y_] - prev_ > S.G0.get(a_, 1e9) + 1e-6: reglas.append('aprendizaje_%s_%d' % (a_, 2027 + y_)); break
    gua_ = [a_ for a_ in ('GUR', 'GUL', 'GUB', 'GUF') if a_ in bb]
    for y_, tp_ in ((0, 3.0), (1, 8.0)):
        if sum(sum(bb[a_][:y_ + 1]) for a_ in gua_) > tp_ + 1e-6: reglas.append('propagacion_guadua_%d' % (2027 + y_))
    # 13/12: el optimizador exige agua en año seco; el simulador sólo miraba el año esperado. Se verifica el año seco con la misma demanda.
    ds_ = disp_seca(pl, ny); dem_ = np.array(R['agua_dem'][:ny])
    for y_ in range(ny):
        if dem_[y_] > ds_[y_] + 1e-6: reglas.append('agua_seca_%d' % (2027 + y_)); break
    return dict(neg=neg, tierra=tierra, contrat_ok=contrat_ok, falta_inst=falta_inst, reglas=reglas, ext=ext, van_ap=van_ap, van_cj=van_cj, e25=e25, e20=e20, jeq=van_ap/pj if pj > 0 else None,
                aporte=float(ap[reg].mean()), cob=float((ap/gasto)[reg].mean()), cobf_min=float(cobf[reg].min()), sost60=sost,
                emp=emp, jor_orden=float(jh[reg].mean()), maiz_comp=float(np.mean(np.array(R['maiz_comp'][:ny])[reg])),
                maiz_prod=float(np.mean(np.array(R['maiz_prod'][:ny])[reg]))), d

def disp_seca(pl, ny=25):
    """Agua disponible por mes seco en año seco, con las obras del plan (misma cuenta que el optimizador)."""
    pers = S.personas(); out = np.zeros(ny)
    for y in range(ny):
        w = S.agua_prod(pers[y], True)[0] + G['arroyo_m3d'] * 30
        for k, yk in (pl.get('wat') or {}).items():
            if yk is not None and y >= yk: w += WAT[k]['m3mes'] * (G['f_seco_alb'] if k == 'ALB' else G['f_seco_pozo2'])
        ex = pl.get('extra')
        if ex and y >= ex.get('agua_desde', 0): w += ex.get('agua', 0.0)
        out[y] = w
    return out

def repara_agua_seca(pl, dem):
    """Cubre el mes seco del año seco con el menor cambio: primero adelanta una obra de agua ya prevista (la más barata que alcanza),
    y sólo si ninguna alcanza agrega una obra nueva (la más barata por m3)."""
    hechos = []; ny = len(dem)
    fs = lambda k: WAT[k]['m3mes'] * (G['f_seco_alb'] if k == 'ALB' else G['f_seco_pozo2'])
    for _ in range(12):
        ds = disp_seca(pl, ny); y = next((i for i in range(ny) if dem[i] > ds[i] + 1e-6), None)
        if y is None: break
        falta = dem[y] - ds[y]
        prev = [k for k in WAT if pl['wat'].get(k) is not None and pl['wat'][k] > y and WAT[k].get('desde', 0) <= y]
        nuevas = [k for k in WAT if pl['wat'].get(k) is None and WAT[k].get('desde', 0) <= y and k != 'TEC' or (k == 'TEC' and pl['wat'].get(k) is None and WAT[k].get('desde', 0) <= y)]
        alc = sorted([k for k in prev if fs(k) >= falta], key=lambda k: WAT[k]['c'])
        if alc: k = alc[0]
        elif prev: k = max(prev, key=fs)
        else:
            alc = sorted([k for k in nuevas if fs(k) >= falta], key=lambda k: WAT[k]['c'])
            k = alc[0] if alc else (min(nuevas, key=lambda k: WAT[k]['c'] / fs(k)) if nuevas else None)
        if k is None: hechos.append('sin_obra_%d' % (2027 + y)); break
        hechos.append('agua_%s_%s_a_%d' % (k, 'nueva' if pl['wat'].get(k) is None else str(2027 + pl['wat'][k]), 2027 + y)); pl['wat'][k] = y
    return hechos

def repara_completo(pl, max_it=6):
    """Reparación posterior al redondeo, en ciclo hasta que nada cambie: reglas del optimizador, cerdas, vacas, pisos, agua en año seco
    y balances (un consumidor que queda antes que su materia prima se corre un año). Cada vuelta vuelve a simular."""
    import regla, sys as _s
    if '/home/claude/v19' not in _s.path: _s.path.insert(0, '/home/claude/v19')
    import bio19
    nd = len(next(iter(pl['b'].values()))); bio19.ND = nd; hechos = []
    for it in range(max_it):
        h = regla.repara_todo(pl, S, A, FIX)
        if bio19.vacas_ok(pl): p2, mv = bio19.repara_vacas(pl); pl['b'] = p2['b']; h.append('vacas')
        if bio19.pisos_ok(pl): p2, mv = bio19.repara_pisos(pl); pl['b'] = p2['b']; h.append('pisos')
        d = simular(pl, detalle=True); R = d['R']
        h += repara_agua_seca(pl, np.array(R['agua_dem'][:25]))
        neg = [p for p, v in d['prod'].items() if np.min(np.array(v, float)[:25]) < -1.0]
        for p in neg:
            y = next(i for i in range(25) if d['prod'][p][i] < -1.0)
            for a in [a for a in pl['b'] if a in A and A[a].get('out', {}).get(p, 0) < 0]:
                yy = max([i for i in range(min(y, nd - 2) + 1) if pl['b'][a][i] > 1e-9], default=None)
                if yy is not None:   # 13/12 (iteración 23): se corre sólo la parte del consumidor que no tiene materia prima, redondeada al paso
                    import math as _m
                    paso_ = S.PASO6.get(a, 1e-3) or 1e-3; uc_ = -A[a]['out'][p] * (A[a].get('ramp') or [1])[0]
                    q_ = min(pl['b'][a][yy], _m.ceil((-d['prod'][p][y]) / max(uc_, 1e-9) / paso_ - 1e-9) * paso_)
                    pl['b'][a][yy + 1] += q_; pl['b'][a][yy] -= q_; h.append('balance_%s_%s_%d' % (p, a, 2027 + yy))
        hechos += h
        if not h: break
    return hechos

def huella(spec, pl):
    s = json.dumps(dict(spec=spec, b=pl['b'], fix=pl['fix'], wat=pl['wat'], com=pl.get('com')), sort_keys=True, default=float)
    h = hashlib.sha1()
    for f in ('sistema6.py', 'v13.py', 'com18.py', 'comercial17.py'):
        h.update(open('/home/claude/v6/' + f, 'rb').read())
    h.update(s.encode()); return h.hexdigest()[:12]
