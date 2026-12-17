import os
import sys, json, time
None
import modelo as M
np = M.np
K3 = [0, 0, 0, 0, 0.25, 0.5, 0.75, 1]
ESC = {'cosecha_lenta': dict(E={'ramp': K3}, obs=True, grupo='guadua'), 'rend_0,8': dict(E={'fy': 0.8}, obs=True, grupo='guadua'), 'rend_0,73': dict(E={'fy': 0.73}, obs=True, grupo='guadua'), 'rend_0,8_lenta': dict(E={'fy': 0.8, 'ramp': K3}, obs=True, grupo='guadua'), 'participacion_70': dict(E={'st': {'f_part': 0.7}}, obs=False, grupo='mercado'), 'participacion_85': dict(E={'st': {'f_part': 0.85}}, obs=False, grupo='mercado'), 'demanda_tienda_80': dict(E={'st': {'f_dem': 0.8}}, obs=False, grupo='mercado'), 'precio_95': dict(E={'st': {'f_precio': 0.95}}, obs=True, grupo='mercado'), 'costo_110': dict(E={'st': {'f_costo': 1.1}}, obs=True, grupo='mercado'), 'pollo_90': dict(mods=['pollo90'], obs=False, grupo='mercado'), 'pollo_95': dict(mods=['pollo95'], obs=False, grupo='mercado'), 'inversion_110': dict(E={'st': {'f_inv_p': 1.1}}, obs=True, grupo='costos'), 'inversion_120': dict(E={'st': {'f_inv_p': 1.2}}, obs=True, grupo='costos'), 'maiz_120': dict(mods=['maiz120'], obs=True, grupo='costos'), 'sin_mayoristas_chorizo': dict(mods=['sinmaychp'], obs=False, grupo='mercado'), 'costo_fijo_2000': dict(mods=['fijo2000'], obs=True, grupo='costos'), 'costo_fijo_5000': dict(mods=['fijo5000'], obs=True, grupo='costos'), 'camal_13,35': dict(mods=['camal13.35'], obs=True, grupo='costos'), 'jornales_guadua_x2': dict(mods=['guajor2'], obs=True, grupo='guadua'), 'renta_25_condicional': dict(mods=['renta25'], obs=True, grupo='costos'), 'perdida_lote_pollo_2040': dict(choque='lotepollo', obs=False, grupo='choque'), 'interrupcion_sanitaria_2040': dict(choque='sanit', obs=False, grupo='choque'), 'anio_seco_tilapia_2040': dict(choque='tilseca', obs=False, grupo='choque')}
ESC_PRECIO = {'precio_cana_6': dict(E={'p_canap': 6.0}, obs=True, grupo='precio_cana'), 'precio_cana_5': dict(E={'p_canap': 5.0}, obs=True, grupo='precio_cana'), 'precio_cana_5_prudente': dict(E={'p_canap': 5.0, 'ramp': K3}, obs=True, grupo='precio_cana'), 'precio_cana_5_rend_0,8': dict(E={'p_canap': 5.0, 'fy': 0.8}, obs=True, grupo='precio_cana')}
TIERRA = ('PL', 'LAD', 'BAJ', 'SEC', 'BJD', 'REC', 'RIP', 'GRJ', 'GR2')

def choque(kind, ing, y=13):
    g = lambda p: float(np.array(ing.get(p, [0] * 25))[y])
    if kind == 'lotepollo':
        return {y: ([6], g('pollo') / 12.0)}
    if kind == 'sanit':
        return {y: (list(range(6, 12)), 0.5 * sum((g(p) for p in ('cerdo', 'lechon', 'chp', 'chl', 'chc'))))}
    if kind == 'tilseca':
        return {y: ([9], g('tilapia'))}
    raise ValueError(kind)

def criterios(o, tope):
    f = list(o.get('fallas') or [])
    return dict(presupuesto=o['ext'] <= tope + 0.5, van_monetario=o['vancj'] > 0, van_economico=o['e20'] > 0, productiva=not [x for x in f if x not in TIERRA], territorial_modelo=not [x for x in f if x in TIERRA], transferencias_sostenidas=o.get('prims') is not None)

def corre(pid, nombre, tope=None):
    t0 = time.time()
    e = ESC.get(nombre) or ESC_PRECIO[nombre] if nombre != 'central' else dict(obs=True, grupo='central')
    tope = float(tope or M.PROPUESTAS[pid]['tope'])
    E = e.get('E')
    mods = list(e.get('mods', []))
    conocidos = [m for m in mods if m.startswith(('renta', 'fijo'))]
    ch = None
    if e.get('choque'):
        b = M.evalua(pid)
        ch = choque(e['choque'], b['_d']['ing'])
    dec = M.regla(pid, E if e['obs'] else None, mods if e['obs'] else conocidos, tope=tope)
    plan = (['carnes%d' % dec['k']] if dec['k'] else []) if dec['k'] is not None else [dec['cancel'].get('mod') or 'sincarnes']
    o = M.evalua(pid, E, mods + plan, fc_mods=conocidos, choques=ch)
    f = M.evalua(pid, E, mods, fc_mods=conocidos, choques=ch)
    r = dict(propuesta=pid, escenario=nombre, grupo=e['grupo'], observable_antes_de_decidir=e['obs'], tope=tope, choque=round(sum((a for ms, a in ch.values()))) if ch else None, decision=dec['decision'], k=dec['k'], filas_regla=dec['filas'], sin_carnes=dec['cancel'], adaptativa=M.corto(o), criterios=criterios(o, tope), aportes=[(2027 + i, float(v)) for i, v in enumerate(o['_inj']) if v > 0.5], fijo=M.corto(f), criterios_fijo=criterios(f, tope), seg=round(time.time() - t0))
    return r
if __name__ == '__main__':
    pid, nombre = (sys.argv[1], sys.argv[2])
    tope = sys.argv[3] if len(sys.argv) > 3 else None
    import plan_definitivo
    with plan_definitivo.activa(pid):
        if pid == 'C':
            import config_c
            r = config_c.corre(nombre, float(tope or config_c.TOPE))
        else:
            r = corre(pid, nombre, tope)
    if tope:
        r['variante'] = '%s_tope_%d' % (pid, float(tope))
    import os
    open(os.environ.get('SSEE_SALIDA', 'escenarios.jsonl'), 'a').write(json.dumps(r, default=float) + '\n')
    print(json.dumps({k: r[k] for k in ('propuesta', 'escenario', 'decision', 'seg')}, default=float), r['adaptativa']['ext'], r['adaptativa']['e20'])
