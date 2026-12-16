import os, sys, copy, json, time
import numpy as np
import granjas as GR
M = GR.M
TOPE = 200000.0
BASE = dict(prenada=False, m_compra=15, sit2=2040, pollos=2036, cada=2, gallinas=20, carne_casa=False, fundadores=0, tope=None, srv=2035, local=2036, pie=True, gp='rotacional', uv=2, pf='bb')
OBRAS = dict(reparacion=(2028, 700.0), agua=(2028, 1500.0), tranqueras=(2028, 300.0), corral=(2034, 2500.0), division=(2035, 2000.0))
CRIA = dict(R=200, pol=dict(reserva='silo', silo_max=8000, hembras_obj=5, faena_min=24, sobrantes='carne', machos='carne', repro='monta', mejora=[[2032, 4.4], [2035, 8.8]],
                            rotativo_desde=2035, anticipo=0), obras={k: list(v) for k, v in OBRAS.items()})


def cfg(base_mod=None, minima=False, cria=CRIA):
    b = dict(BASE)
    b.update(base_mod or {})
    if minima:
        b.update(sit2=None, pollos=None, pie=True)
    srv = b['srv']
    c = dict(cerdos=dict(prenada=b['prenada'], m_compra=b['m_compra']), sit2_mes=None if b['sit2'] is None else (b['sit2'] - 2027) * 12,
             pollos=dict(inicio=b['pollos'], cada=b['cada']), aves=dict(gallinas_obj=b['gallinas'], carne_casa=b['carne_casa']),
             bovinos=dict(fundadores=b['fundadores'], tope_uba=b['tope']), srv_fijo={'PPG': srv, 'JIP': srv + 1, 'PAJ': srv + 1}, locales={'JIP': max(srv + 1, b['local'])},
             cerdo_pie_hasta=srv - 1 if b['pie'] else 2026, chorizo_desde=srv + 1)
    c['aves'] = dict(c['aves'], gallinas_obj=b['gallinas'])
    c['pollos'] = dict(c['pollos'], fuente=b.get('pf', 'bb'))
    c['escala'] = None
    c['cerdos_activo'] = True
    c['sit2_mes'] = None if b['sit2'] is None else (b['sit2'] - 2027) * 12
    c['cerdos'] = dict(c['cerdos'], genetica=b.get('gp', 'mixto'), umbral_verraco=b.get('uv', 3), ia_nuevo=False)
    c['cerdo_pie_hasta'] = srv - 1
    c['chorizo_desde'] = srv + 1
    if minima:
        c['cerdos_activo'] = False
        c['chorizo_desde'] = None
    c.update(bovinos_activo=False, bov2=None, queseria=None, suero=False, leche_cerdos=False)
    if cria is not None:
        cc = copy.deepcopy(cria)
        cc.setdefault('obras', OBRAS)
        c['cria'] = cc
    return c


def evalua(base_mod=None, minima=False, cria=CRIA, E_extra=None, mods=None, fc_mods=None, choques=None, politica=True):
    try:
        k = GR.construye(cfg(base_mod, minima, cria))
        M.PROPUESTAS['C']['plan'] = k['path']
        o = M.evalua('C', E_extra=E_extra, mods=mods, fc_mods=fc_mods, archivo=k['path'], politica=politica, choques=choques)
    finally:
        for clave in [c for c in GR.G if c.startswith('granjas_')]:
            GR.G.pop(clave)
    o['_k'] = k
    return o


def desplaza(k):
    if not k:
        return None
    b = BASE
    return dict(m_compra=b['m_compra'] + 12 * k, sit2=None if b['sit2'] is None else b['sit2'] + k, pollos=None if b['pollos'] is None else b['pollos'] + k, srv=b['srv'] + k, local=b['local'] + k)


def regla(tope=TOPE, E_obs=None, mods_obs=None, kmax=6):
    base = list(mods_obs or [])
    cancel = evalua(minima=True, E_extra=E_obs, mods=base, politica=False)
    filas = []
    limite = max(tope, cancel['ext'])
    for k in range(kmax + 1):
        o = evalua(desplaza(k), E_extra=E_obs, mods=base, politica=False)
        ok1, ok2, ok3 = o['ext'] <= limite + 0.5, o['e20'] > cancel['e20'], not o['fallas']
        filas.append(dict(k=k, ext=o['ext'], e20=o['e20'], ok_tope=ok1, ok_valor=ok2, ok_factible=ok3))
        if ok1 and ok2 and ok3:
            return dict(k=k, decision='se ejecuta' if k == 0 else 'se posterga %d año%s' % (k, '' if k == 1 else 's'), filas=filas, cancel=GR.corto(cancel))
        if not ok2 and k == 0 and cancel['ext'] <= tope + 0.5:
            return dict(k=None, decision='no se ejecuta: sin valor prospectivo', filas=filas, cancel=GR.corto(cancel))
    return dict(k=None, decision='no se ejecuta en el horizonte del plan', filas=filas, cancel=GR.corto(cancel))


def corre(nombre, tope=TOPE):
    import escenarios as ES
    t0 = time.time()
    e = (ES.ESC.get(nombre) or ES.ESC_PRECIO.get(nombre)) if nombre != 'central' else dict(obs=True, grupo='central')
    E = e.get('E')
    mods = list(e.get('mods', []))
    conocidos = [m for m in mods if m.startswith(('renta', 'fijo'))]
    ch = None
    if e.get('choque'):
        b = evalua()
        ch = ES.choque(e['choque'], b['_d']['ing'])
    dec = regla(tope, E if e['obs'] else None, mods if e['obs'] else conocidos)
    o = evalua(desplaza(dec['k']), E_extra=E, mods=mods, fc_mods=conocidos, choques=ch) if dec['k'] is not None else evalua(minima=True, E_extra=E, mods=mods, fc_mods=conocidos, choques=ch)
    f = evalua(E_extra=E, mods=mods, fc_mods=conocidos, choques=ch)
    return dict(propuesta='C', escenario=nombre, grupo=e['grupo'], observable_antes_de_decidir=e['obs'], tope=tope, choque=round(sum(a for ms, a in ch.values())) if ch else None,
                decision=dec['decision'], k=dec['k'], filas_regla=dec['filas'], sin_granjas=dec['cancel'], adaptativa=M.corto(o), criterios=ES.criterios(o, tope),
                aportes=[(2027 + i, float(v_)) for i, v_ in enumerate(o['_inj']) if v_ > 0.5], fijo=M.corto(f), criterios_fijo=ES.criterios(f, tope), seg=round(time.time() - t0))
