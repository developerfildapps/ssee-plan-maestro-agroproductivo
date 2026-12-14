# -*- coding: utf-8 -*-
"""Política adaptativa sin información futura (laboratorio 13/12/2026).
Al empezar cada año t se mira sólo lo ocurrido hasta t con las condiciones observadas (precios, costos, demanda y comprador
de caña se mantienen como el último año visto). Reglas:
 1. Caja: si el efectivo externo acumulado hasta fin de t supera el 97 % del tope, las inversiones nuevas de t se corren un año.
    No se posponen reposiciones, pisos aprobados ni obras que ya necesita una actividad en marcha.
 2. Demanda: si un producto dejó más del 10 % sin vender en t-1, se corre un año la ampliación de las actividades que lo producen.
 3. Caña: sin compromiso escrito de compra antes de plantar, sólo se planta la ribera; sin comprador no se construye la planta ni se preserva.
Uso: python3 adapt.py <plan.json> <tope> <escenario> <salida.json>"""
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import regla, bio19
ESC = dict(central={}, precio95=dict(f_precio=0.95), precio90=dict(f_precio=0.90), costos110=dict(f_costo=1.10), inversion120=dict(f_inv=1.2),
           volumen75=dict(f_part=0.75), orden70=dict(orden=0.7), sin_cana=dict(cana=False), combinado=dict(f_precio=0.95, f_costo=1.10, f_inv=1.2))
PISOS = ('HUE', 'GAP', 'MIE', 'CAF', 'CAC', 'TIL')
def estres(spec, st):
    preparar(spec, {k: v for k, v in st.items() if k in ('f_precio', 'f_costo', 'f_dem', 'f_agua', 'f_part', 'cana')})
    if st.get('orden'): G['sunk_frac'] = G['obra_frac'] = st['orden']
    if st.get('f_inv'):
        for a_ in S.AK: A[a_]['inv'] = A[a_]['inv'] * st['f_inv']
        for k_ in FIX: FIX[k_]['c'] = FIX[k_]['c'] * st['f_inv']
        for k_ in WAT: WAT[k_]['c'] = WAT[k_]['c'] * st['f_inv']
        if G.get('poc_mixto'): G['poc_mixto'] = dict(G['poc_mixto'], dinv=G['poc_mixto']['dinv'] * st['f_inv'])
        if G.get('poc_sec'): G['poc_sec'] = dict(G['poc_sec'], cg=G['poc_sec']['cg'] * st['f_inv'])
    C17._MEMO.clear()
def ext_hasta(pl, t):
    cm = caja_mensual(pl, meses=300); ac = np.cumsum(np.array(cm['unidad'])); return float(-min(0.0, ac[:12 * (t + 1)].min()))
CNT = {}
def corre(pl, t, acts=None):
    """Corre un año las ampliaciones del año t; una ampliación corrida tres veces, o que llegaría al último año del plan, se cancela."""
    nd = len(next(iter(pl['b'].values()))); hecho = []
    if t + 1 >= nd: return hecho
    for a, v in pl['b'].items():
        if a in PISOS or (acts is not None and a not in acts): continue
        if v[t] > 1e-9:
            CNT[a] = CNT.get(a, 0) + 1
            if CNT[a] > 3 or t + 1 >= nd - 1: v[t] = 0.0; hecho.append('cancela_' + a)
            else: v[t + 1] += v[t]; v[t] = 0.0; hecho.append(a)
    if acts is None:
        for k in list(pl['fix']):
            if pl['fix'][k] == t: pl['fix'][k] = t + 1; hecho.append(k)
        for k in list(pl['wat']):
            if pl['wat'][k] == t: pl['wat'][k] = t + 1; hecho.append(k)
        for l, y in list((pl.get('com') or {}).get('locales', {}).items()):
            if y == t: pl['com']['locales'][l] = t + 1; hecho.append('local_' + l)
    regla.repara_instalaciones(pl, FIX, quitar=False)          # una obra que necesita una actividad en marcha vuelve a su año
    return hecho
def repara_balances(pl):
    """Un producto que falta en un año (la transformación quedó antes que su materia prima) posterga al consumidor; después aprendizaje y vacas."""
    nd = len(next(iter(pl['b'].values()))); hechos = []
    for _ in range(12):
        bio19.ND = nd
        if bio19.vacas_ok(pl): pl2, mv = bio19.repara_vacas(pl); pl['b'] = pl2['b']; hechos.append(('vacas', len(mv)))
        hechos += regla.repara_aprendizaje(pl, S, A)
        m, d = medir_lab(pl)
        if not m['neg']: return hechos
        for p in m['neg']:
            y = next(i for i in range(nd) if d['prod'][p][i] < -1.0)
            for a in [a for a in pl['b'] if a in A and A[a].get('out', {}).get(p, 0) < 0]:
                yy = max([i for i in range(min(y, nd - 2) + 1) if pl['b'][a][i] > 1e-9], default=None)
                if yy is not None: pl['b'][a][yy + 1] += pl['b'][a][yy]; pl['b'][a][yy] = 0.0; hechos.append((p, a, 2027 + yy))
    return hechos
def politica(pl, tope, st):
    pl = copy.deepcopy(pl); nd = len(next(iter(pl['b'].values()))); log = []
    if st.get('cana') is False:                                 # regla 3
        for a in ('GUL', 'GUB', 'GUF', 'PRE'):
            if a in pl['b']: pl['b'][a] = [0.0] * nd
        pl['fix']['PRES'] = None; log.append('sin compromiso de caña: sólo ribera, sin planta')
    for t in range(nd):
        if t >= 1:                                              # regla 2, con lo vendido hasta t-1
            d = simular(pl, detalle=True); sv = (d['com'][t - 1] or {}).get('sin_vender') or {} if isinstance(d.get('com'), list) else {}
            malos = [p for p, q in (sv.items() if isinstance(sv, dict) else []) if q > 0.10 * max(1.0, float(d['prod'][p][t - 1]) if p in d['prod'] else 1.0)]
            if malos:
                acts = [a for a in pl['b'] if any(p in A[a].get('out', {}) and A[a]['out'][p] > 0 for p in malos)]
                h = corre(pl, t, acts)
                if h: log.append((2027 + t, 'demanda', malos, h))
        for _ in range(6):                                      # regla 1
            if ext_hasta(pl, t) <= 0.97 * tope: break
            h = corre(pl, t)
            if not h: log.append((2027 + t, 'caja', 'nada para posponer')); break
            log.append((2027 + t, 'caja', h))
    log.append(('reparaciones', repara_balances(pl)))
    return pl, log
if __name__ == '__main__':
    src, tope, esc, dst = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
    spec, pl0, _ = cargar(src); st = ESC[esc]; estres(spec, st)
    m0, d0 = medir_lab(pl0); pl, log = politica(pl0, tope, st); m, d = medir_lab(pl)
    bio19.ND = len(next(iter(pl['b'].values())))
    f = ['balance_' + p for p in m['neg']] + ['tierra_' + c for c in m['tierra']] + m['reglas'] + ['instalacion_' + k for k in m['falta_inst']] + (['vacas'] if bio19.vacas_ok(pl) else []) + (['pisos'] if bio19.pisos_ok(pl) else [])
    if m['ext'] > tope + 1: f.append('tope')
    k_ = ('ext', 'e20', 'e25', 'van_cj', 'aporte', 'cob', 'sost60', 'emp')
    out = dict(esc=esc, fijo={k: m0[k] for k in k_}, adapt={k: m[k] for k in k_}, fallas=f, log=log)
    json.dump(out, open(dst, 'w'), default=float, indent=0); print(esc, 'fijo', {k: (round(v) if isinstance(v, float) and abs(v) > 2 else v) for k, v in out['fijo'].items()}, '\n   adapt', {k: (round(v) if isinstance(v, float) and abs(v) > 2 else v) for k, v in out['adapt'].items()}, f, len(log))
