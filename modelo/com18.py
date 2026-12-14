# -*- coding: utf-8 -*-
"""Versión 18: el sistema comercial profesional dentro de la misma optimización que la producción, la infraestructura y la caja.

La capa comercial se agrega al problema entero mixto multianual de sistema6.optimizar con los mismos parámetros de comercial17:
precio por canal y localidad, merma, incobrables, tarjeta, días de cobro, capacidad de cada canal por localidad con su rampa,
locales propios con apertura binaria, costo completo y rampa propia, transporte con flete contratado o camión propio (entero),
personal comercial proporcional a los clientes y un responsable comercial cuando la venta profesional pasa el umbral.
Las cuentas por cobrar y el stock de los locales entran en la caja como capital de trabajo.
No hay venta por pedidos individuales ni reparto a consumidores: todos los canales son profesionales."""
import numpy as np
import comercial17 as C17

P18 = dict(
    umbral_responsable=200000.0,   # venta profesional anual (sin la venta en origen) que puede llevar el administrador de la explotación sin un responsable comercial. Hipótesis
    flete_todos=True,              # el flete contratado puede atender cualquier canal, no solo mayoristas (comparación con el camión propio)
    horas_paradas=1.5,             # horas de entrega por viaje propio (unas 6 paradas de 15 minutos). Hipótesis
    max_camiones=3,
    camion_desde=0,
    locs_huerta=('PPG', 'JIP', 'PAJ', 'PLO'),    # hortalizas, fruta, plátano y legumbres solo en los pueblos cercanos
    acond=dict(hort=0.03, fruta=0.03, plat=0.02, legum=0.05),
    max_locales=None,
    redondeo=0.5,                  # personas enteras: el optimizador lineal suma media persona por categoría en uso (redondeo esperado)
    cerdos=dict(nucleo=10.0, crec=3.0, precio=324.0),   # núcleo inicial de hasta 10 cachorras compradas una sola vez; el plantel se multiplica hasta 3 veces por año por retención; cachorra de 100 kg en pie a USD 0,98 la libra con 50 % de sobreprecio genético (estimado)
)
HORT = set(C17.HUERTA[:11]) if len(C17.HUERTA) > 11 else set(C17.HUERTA)
FRUTA = set(('naranja', 'mandarina', 'limon', 'aguacate', 'guanabana', 'papaya', 'maracuya'))

def acond(p):
    if p in FRUTA: return P18['acond']['fruta']
    if p in HORT: return P18['acond']['hort']
    return P18['acond'].get(p, 0.0)

class Capa:
    def __init__(s, M, pc, fy27=5.0/12.0):
        s.M = M; s.pc = pc; s.fy27 = fy27; s.P = C17.P
    # ------------------------------------------------------------------ variables y restricciones que no dependen del año contable
    def setup(s, lp, b, s1, s2, HO, ND, pe):
        s.lp = lp; s.HO = HO; s.ND = ND; P = s.P
        mer = lambda p, c: P['merma'][c] * (1.0 if p in C17.PERECIBLE else 0.25)
        s.mer = mer
        s.x = {}; s.w = {}
        prods = [p for p in s.M]
        s.prods = prods
        for p in prods:                                       # el producto con precio de canal no usa la venta genérica de PROD
            for y in range(HO):
                if (p, y) in s1: lp.ub[s1[(p, y)]] = 0.0
                if (p, y) in s2: lp.ub[s2[(p, y)]] = 0.0
        for p in prods:
            for y in range(HO):
                s.w[(p, y)] = lp.var(f'w|{p}|{y}', 0.0)       # producción sin destino comercial (se registra; vale cero)
                if p in HORT or p in FRUTA or p in ('plat', 'legum'):
                    # en el optimizador la huerta, la fruta, el plátano y las legumbres van por un canal agregado de los pueblos al precio del
                    # comercio; la simulación reparte después entre comercios, instituciones y locales
                    cap = sum(C17.capacidad(p, c, l, s.pc, y) for c in ('MIN', 'INS') for l in P18['locs_huerta'] if c in s.M[p]['precios'])
                    if cap > 1e-9: s.x[(p, 'MIN', 'PUE', y)] = lp.var(f'x|{p}|MIN|PUE|{y}', 0.0, cap)
                    continue
                for c in s.M[p]['precios']:
                    locs = ['FIN'] if c == 'ORI' else list(C17.LID)
                    for l in locs:
                        if c == 'ORI': cap = (C17.P.get('cap_ori') or {}).get(p, np.inf)
                        elif c == 'LOC': cap = C17.capacidad(p, c, l, s.pc, 99)
                        else: cap = C17.capacidad(p, c, l, s.pc, y)
                        if cap <= 1e-9: continue
                        s.x[(p, c, l, y)] = lp.var(f'x|{p}|{c}|{l}|{y}', 0.0, cap)
        # locales propios: apertura binaria (una vez), rampa por antigüedad, tope de venta, vendedores
        s.open = {}; s.vloc = {}
        for l in C17.TIENDA_LOC:
            for y in range(ND):
                okl = y >= P['local_desde'] and (P18.get('anios_local') is None or y in P18['anios_local']) and (P18.get('locales_posibles') is None or l in P18['locales_posibles'])
                s.open[(l, y)] = lp.var(f'open|{l}|{y}', 0, 1 if okl else 0, True)
            lp.con({s.open[(l, y)]: 1.0 for y in range(ND)}, hi=1.0)
            for y in range(HO):
                s.vloc[(l, y)] = lp.var(f'vloc|{l}|{y}', 0.0, 6.0, P18.get('vloc_entero', False))
        if P18['max_locales'] is not None:
            lp.con({s.open[(l, y)]: 1.0 for l in C17.TIENDA_LOC for y in range(ND)}, hi=float(P18['max_locales']))
        rl = P['rampa']['LOC']
        s.act = lambda l, y, c=1.0, e=None: s._act(l, y, c, e)
        for l in C17.TIENDA_LOC:
            for y in range(HO):
                for p in prods:
                    k = (p, 'LOC', l, y)
                    if k not in s.x: continue
                    e = {s.x[k]: 1.0}
                    for cc in range(min(y, ND-1)+1): s._add(e, s.open[(l, cc)], -lp.ub[s.x[k]] * rl[min(y-cc, len(rl)-1)])
                    lp.con(e, hi=0.0)
                tl = {}
                for p in prods:
                    k = (p, 'LOC', l, y)
                    if k in s.x: tl[s.x[k]] = s.pr(p, 'LOC', l)
                if tl:
                    e = dict(tl); s._act(l, y, -P['local_max'], e); lp.con(e, hi=0.0)
                    e = dict(tl); s._add(e, s.vloc[(l, y)], -P['local_vend_usd']); lp.con(e, hi=0.0)
                e = {s.vloc[(l, y)]: 1.0}; s._act(l, y, -1.0, e); lp.con(e, lo=0.0)       # al menos un vendedor además del encargado
        # transporte: localidad atendida, viajes propios y contratados por semana, camiones enteros
        s.sb = {}; s.srv = {}; s.tr = {}; s.ft = {}; s.nv = {}; s.nb = {}
        for y in range(HO):
            s.nv[y] = lp.var(f'nv|{y}', 0, P18['max_camiones'] if (y >= P18['camion_desde'] and P18.get('camion_libre', False)) else 0, True)
            if y > 0: lp.con({s.nv[y]: 1.0, s.nv[y-1]: -1.0}, lo=0.0)
            if y >= ND: lp.con({s.nv[y]: 1.0, s.nv[y-1]: -1.0}, hi=0.0)
            horas = {}
            for l in C17.LID:
                ks = [k for k in s.x if k[2] == l and k[3] == y]
                if not ks: continue
                km = C17.LX[l]['km']
                SF = P18.get('srv_fijo')
                if SF is not None and l not in P18.get('srv_libre', ()):   # localidades atendidas fijas; las de srv_libre se deciden con binarias
                    if l in SF:
                        if (l, 'c') not in s.srv: s.srv[(l, 'c')] = lp.var(f'srv|{l}|c', 1.0, 1.0)
                        on = 1.0 if y >= SF[l] else 0.0
                        s.srv[(l, y)] = s.srv[(l, 'c')] if on else None
                        if not on:
                            for k in ks: lp.ub[s.x[k]] = 0.0
                            s.tr[(l, y)] = lp.var(f'tr|{l}|{y}', 0.0, 0.0); s.ft[(l, y)] = lp.var(f'ft|{l}|{y}', 0.0, 0.0)
                            continue
                        s.sb[(l, y)] = s.srv[(l, y)]
                    else:                                     # localidad no atendida con frecuencia: solo cargas completas a mayoristas
                        for k in ks:
                            if k[1] != 'MAY': lp.ub[s.x[k]] = 0.0
                        s.tr[(l, y)] = lp.var(f'tr|{l}|{y}', 0.0); s.ft[(l, y)] = lp.var(f'ft|{l}|{y}', 0.0)
                        e = {s.x[k]: C17.KG.get(k[0], 1.0) / (1 - mer(k[0], k[1])) / 52.0 for k in ks}
                        s._add(e, s.tr[(l, y)], -P['cap_kg']); s._add(e, s.ft[(l, y)], -P['cap_kg']); lp.con(e, hi=0.0)
                        horas[s.tr[(l, y)]] = P['carga_h'] + 2 * km / P['vel'] + P18['horas_paradas']
                        continue
                elif y < ND:
                    s.srv[(l, y)] = lp.var(f'srv|{l}|{y}', 0, 1, True); s.sb[(l, y)] = s.srv[(l, y)]
                    if y > 0 and (l, y-1) in s.srv: lp.con({s.srv[(l, y)]: 1.0, s.srv[(l, y-1)]: -1.0}, lo=0.0)
                else:
                    s.srv[(l, y)] = s.srv[(l, ND-1)]; s.sb[(l, y)] = s.sb[(l, ND-1)]
                s.tr[(l, y)] = lp.var(f'tr|{l}|{y}', 0.0); s.ft[(l, y)] = lp.var(f'ft|{l}|{y}', 0.0)
                e = {s.x[k]: C17.KG.get(k[0], 1.0) for k in ks}; s._add(e, s.srv[(l, y)], -1e7); lp.con(e, hi=0.0)
                e = {s.x[k]: C17.KG.get(k[0], 1.0) / (1 - mer(k[0], k[1])) / 52.0 for k in ks}
                s._add(e, s.tr[(l, y)], -P['cap_kg']); s._add(e, s.ft[(l, y)], -P['cap_kg']); lp.con(e, hi=0.0)
                frq = P['frec'] if C17.LX[l]['clase'] == 'pueblo' else 1.0
                if P18['flete_todos']: lp.con({s.tr[(l, y)]: 1.0, s.ft[(l, y)]: 1.0, s.sb[(l, y)]: -frq}, lo=0.0)
                else: lp.con({s.tr[(l, y)]: 1.0, s.sb[(l, y)]: -P['frec']}, lo=0.0)
                lp.con({s.tr[(l, y)]: 1.0, s.ft[(l, y)]: 1.0, s.srv[(l, y)]: -1.0}, lo=0.0)
                horas[s.tr[(l, y)]] = P['carga_h'] + 2 * km / P['vel'] + P18['horas_paradas']
            e = dict(horas); s._add(e, s.nv[y], -P['hrs_sem']); lp.con(e, hi=0.0)
        # rampa de comercios e instituciones desde el año de entrada a cada localidad, igual que la simulación (st.primer)
        SF = P18.get('srv_fijo'); LIB = set(P18.get('srv_libre', ())) if SF is not None else set(C17.LID)
        def _rampa(e, l, y, capf):
            """Agrega a e la capacidad del año y según la edad desde la entrada; devuelve la parte constante (localidad fija)."""
            if l in LIB:
                for t in range(min(y, ND-1)+1):
                    v = s.srv.get((l, t))
                    if v is None: continue
                    s._add(e, v, -capf(y - t))
                    if t > 0 and s.srv.get((l, t-1)) is not None: s._add(e, s.srv[(l, t-1)], capf(y - t))
                return 0.0
            if SF is not None and l in SF and y >= SF[l]: return capf(y - SF[l])
            return 0.0
        for (p, c, l, y), v in list(s.x.items()):
            if c not in ('MIN', 'INS') or l == 'PUE': continue
            e = {v: 1.0}; k0 = _rampa(e, l, y, lambda a_, p=p, c=c, l=l: C17.capacidad(p, c, l, s.pc, a_))
            lp.con(e, hi=k0)
        for (p, c, l, y), v in list(s.x.items()):
            if l != 'PUE': continue
            e = {v: 1.0}; k0 = 0.0
            for l2 in P18['locs_huerta']:
                k0 += _rampa(e, l2, y, lambda a_, p=p, l2=l2: sum(C17.capacidad(p, c2, l2, s.pc, a_) for c2 in ('MIN', 'INS') if c2 in s.M[p]['precios']))
            lp.con(e, hi=k0)
        # continuidad de clientes (igual que la simulación): la venta anualizada a comercios e instituciones de cada localidad no baja de un año al siguiente
        for c_ in ('MIN', 'INS'):
            for l_ in list(C17.LID) + ['PUE']:
                for y in range(1, HO):
                    e = {}
                    for (p, c, l, yy), v in s.x.items():
                        if c != c_ or l != l_ or yy not in (y, y-1): continue
                        f_ = 1.0 if yy == y else -(1.0/s.fy27 if y == 1 else 1.0)
                        s._add(e, v, f_ * s.pr(p, c, l))
                    if any(c > 0 for c in e.values()) and any(c < 0 for c in e.values()): lp.con(e, lo=0.0)
        # galpón avícola por secciones enteras de 360 m² (como la simulación): la obra no se paga por lote sino por sección
        import sistema6 as S6_
        s.sec = {}; ps = S6_.G.get('poc_sec')
        if ps and ('POC', 0) in b:
            s.ps = ps
            for y in range(ND):
                s.sec[y] = lp.var(f'sec|{y}', 0, int(round(ps['m2_max'] / ps['m2_sec'])), True)
                if y > 0: lp.con({s.sec[y]: 1.0, s.sec[y-1]: -1.0}, lo=0.0)
                e = {b[('POC', cc)]: ps['m2_lote'] for cc in range(y+1)}; s._add(e, s.sec[y], -ps['m2_sec']); lp.con(e, hi=0.0)
            s.bpoc = {y: b[('POC', y)] for y in range(ND)}
        # biología porcina (v18): el plantel crece por retención de cachorras propias; la compra se limita a un núcleo inicial
        s.cbuy = {}
        if P18.get('cerdos') and all(a in b for a in [('CEC', 0)]):
            Pc = P18['cerdos']; cer = [a for a in ('CEC', 'CEK', 'LEC') if (a, 0) in b]
            L = lambda a, y: {b[(a, cc)]: 1.0 for cc in range(min(y, ND-1)+1)}
            for y in range(ND):
                s.cbuy[y] = lp.var(f'cbuy|{y}', 0.0, Pc['nucleo'])
                e = {}
                for a in cer:
                    for i, c in L(a, y).items(): s._add(e, i, 0.5)
                if y > 0:
                    for a in cer:
                        for i, c in L(a, y-1).items(): s._add(e, i, -0.5 * Pc['crec'])
                s._add(e, s.cbuy[y], -1.0); lp.con(e, hi=0.0)
            lp.con({s.cbuy[y]: 1.0 for y in range(ND)}, hi=Pc['nucleo'])
        # personal comercial
        s.ven = {}; s.adm = {}; s.res = {}; s.any = {}
        for y in range(HO):
            ent = P18.get('staff_entero', False)
            s.ven[y] = lp.var(f'ven|{y}', 0.0, 20.0, ent); s.adm[y] = lp.var(f'adm|{y}', 0.0, 10.0, ent); s.res[y] = lp.var(f'res|{y}', 0, 1, True)   # personas enteras
            ev = {s.ven[y]: -P['cli_vend']}; ea = {s.adm[y]: -P['cli_adm']}; er = {s.res[y]: -1e8}
            for k in s.x:
                if k[3] != y: continue
                p, c, l, _ = k
                if c in ('MIN', 'INS', 'MAY'):
                    wcl = s.pr(p, c, l) / (52.0 * P['ticket'][c]['pueblo' if l == 'PUE' else C17.LX[l]['clase']])
                    s._add(ea, s.x[k], wcl)
                    if c != 'MAY': s._add(ev, s.x[k], wcl)
                if c != 'ORI': s._add(er, s.x[k], s.pr(p, c, l))
            lp.con(ev, hi=0.0); lp.con(ea, hi=0.0); lp.con(er, hi=P18['umbral_responsable'])
            if y > 0: lp.con({s.res[y]: 1.0, s.res[y-1]: -1.0}, lo=0.0)
            s.any[y] = lp.var(f'any|{y}', 0.0, 1.0)               # hay clientes profesionales: al menos una persona de facturación y cobranza
            for l in C17.LID:
                if s.sb.get((l, y)) is not None: lp.con({s.any[y]: 1.0, s.sb[(l, y)]: -1.0}, lo=0.0)
            lp.con({s.adm[y]: 1.0, s.any[y]: -1.0}, lo=0.0)
    # ------------------------------------------------------------------ utilidades
    def _add(s, e, i, c):
        if c != 0: e[i] = e.get(i, 0.0) + c
    def _act(s, l, y, c=1.0, e=None):
        e = {} if e is None else e
        for cc in range(min(y, s.ND-1)+1): s._add(e, s.open[(l, cc)], c)
        return e
    def pr(s, p, c, l):
        if l in ('FIN', 'PUE'): return s.M[p]['precios'][c]['pueblo']
        return s.M[p]['precios'][c][C17.LX[l]['clase']]
    # ------------------------------------------------------------------ balance de cada producto
    def prod(s, p, y, e):
        if p not in s.M: return
        for c in s.M[p]['precios']:
            for k in [k for k in s.x if k[0] == p and k[1] == c and k[3] == y]:
                s._add(e, s.x[k], -1.0 / (1.0 - s.mer(p, c)))
        s._add(e, s.w[(p, y)], -1.0)
    # ------------------------------------------------------------------ partidas comerciales del año en la caja (ap) y en la inversión (iv)
    def flujos(s, y, ap, iv):
        P = s.P; fy = s.fy27 if y == 0 else 1.0
        for k, i in s.x.items():
            if k[3] != y: continue
            p, c, l, _ = k; prc = s.pr(p, c, l)
            s._add(ap, i, prc * (1 - P['incobrable'][c] - P['tarjeta'].get(c, 0.0)) - acond(p) / (1 - s.mer(p, c)))
            wc = prc * P['dias'][c] / 365.0 + (prc * P['stock_loc'] / 365.0 * P['costo_stock'] if c == 'LOC' else 0.0) + \
                 (prc * P['stock_fin'] / 365.0 * P['costo_stock'] if (p in C17.PERECIBLE and c != 'ORI') else 0.0)
            s._add(ap, i, -wc)                                # aumento de cuentas por cobrar y stock: sale de la caja este año
        if y >= 1:                                           # lo que se cobra del año anterior vuelve a la caja
            for k, i in s.x.items():
                if k[3] != y - 1: continue
                p, c, l, _ = k; prc = s.pr(p, c, l)
                wc = prc * P['dias'][c] / 365.0 + (prc * P['stock_loc'] / 365.0 * P['costo_stock'] if c == 'LOC' else 0.0) + \
                     (prc * P['stock_fin'] / 365.0 * P['costo_stock'] if (p in C17.PERECIBLE and c != 'ORI') else 0.0)
                s._add(ap, i, wc)
        # locales
        for l in C17.TIENDA_LOC:
            L = C17.LX[l]
            fijo = fy * (C17.costo_anual(P['sal']['encargado']) + L['renta_m2'] * P['local_m2'] * 12 + P['local_serv'] + P['local_perm'])
            s._act(l, y, -fijo, ap)
            s._add(ap, s.vloc[(l, y)], -fy * C17.costo_anual(P['sal']['vend_local']))
            if y < s.ND:
                s._add(ap, s.open[(l, y)], -P['local_inv']); s._add(iv, s.open[(l, y)], -P['local_inv'])
            for cc in range(min(y, s.ND-1)+1):
                if y > cc and (y - cc) % P['local_vida'] == 0:
                    s._add(ap, s.open[(l, cc)], -(P['local_inv'] - 4000.0)); s._add(iv, s.open[(l, cc)], -(P['local_inv'] - 4000.0))
        # transporte
        for l in C17.LID:
            if (l, y) not in s.tr: continue
            km = C17.LX[l]['km']
            s._add(ap, s.tr[(l, y)], -fy * 52 * 2 * km * P['usd_km'])
            s._add(ap, s.ft[(l, y)], -fy * 52 * 2 * km * P['flete_km'])
        tripul = C17.costo_anual(P['sal']['chofer']) + C17.costo_anual(P['sal']['ayudante'])
        s._add(ap, s.nv[y], -fy * (tripul + P['seguro'] * P['camion']))
        if y < s.ND:                                          # compra de camiones del año
            s._add(ap, s.nv[y], -P['camion']); s._add(iv, s.nv[y], -P['camion'])
            if y > 0: s._add(ap, s.nv[y-1], P['camion']); s._add(iv, s.nv[y-1], P['camion'])
        for cc in range(min(y, s.ND-1)+1):                    # reposición a los 8 años
            if y > cc and (y - cc) % P['camion_vida'] == 0:
                s._add(ap, s.nv[cc], -P['camion']); s._add(iv, s.nv[cc], -P['camion'])
                if cc > 0: s._add(ap, s.nv[cc-1], P['camion']); s._add(iv, s.nv[cc-1], P['camion'])
        if s.sec:                                            # obra avícola: se descuenta la parte por lote y se carga la sección entera
            ps = s.ps; csec = ps['m2_sec'] * ps['cg']; clote = ps['m2_lote'] * ps['cg']
            import sistema6 as S6_
            vida = S6_.A['POC']['vida']; rep = S6_.A['POC']['repo']
            if y < s.ND:
                s._add(ap, s.bpoc[y], clote); s._add(iv, s.bpoc[y], clote)
                s._add(ap, s.sec[y], -csec); s._add(iv, s.sec[y], -csec)
                if y > 0: s._add(ap, s.sec[y-1], csec); s._add(iv, s.sec[y-1], csec)
            for cc in range(min(y, s.ND-1)+1):
                if y > cc and vida < 99 and (y - cc) % vida == 0:
                    s._add(ap, s.bpoc[cc], clote * rep); s._add(iv, s.bpoc[cc], clote * rep)
                    s._add(ap, s.sec[cc], -csec * rep); s._add(iv, s.sec[cc], -csec * rep)
                    if cc > 0: s._add(ap, s.sec[cc-1], csec * rep); s._add(iv, s.sec[cc-1], csec * rep)
        if y in s.cbuy:                                      # compra del núcleo de cerdas
            s._add(ap, s.cbuy[y], -P18['cerdos']['precio']); s._add(iv, s.cbuy[y], -P18['cerdos']['precio'])
        # personal
        s._add(ap, s.ven[y], -fy * (C17.costo_anual(P['sal']['vendedor']) + P['telefono']))
        s._add(ap, s.adm[y], -fy * C17.costo_anual(P['sal']['administrativo']))
        if not P18.get('staff_entero', False):            # redondeo esperado a personas enteras: media persona más por categoría en uso
            r_ = P18['redondeo']
            s._add(ap, s.any[y], -fy * r_ * (C17.costo_anual(P['sal']['vendedor']) + P['telefono'] + C17.costo_anual(P['sal']['administrativo'])))
            if not P18.get('vloc_entero', False):
                for l in C17.TIENDA_LOC: s._act(l, y, -fy * r_ * C17.costo_anual(P['sal']['vend_local']), ap)
        s._add(ap, s.res[y], -fy * (C17.costo_anual(P['sal']['responsable']) + P['telefono'] + P['oficina']))
    # ------------------------------------------------------------------ solución
    def extraer(s, x):
        g = lambda i: float(x[i])
        loc = {l: next((y for y in range(s.ND) if g(s.open[(l, y)]) > 0.5), None) for l in C17.TIENDA_LOC}
        nv = [int(round(g(s.nv[y]))) for y in range(s.HO)]
        compras = []
        for y in range(s.HO):
            prev = nv[y-1] if y > 0 else 0
            compras += [y] * max(0, nv[y] - prev)
        ven = {}
        for k, i in s.x.items():
            v = g(i)
            if v > 1e-6:
                p, c, l, y = k; ven.setdefault(f'{p}|{c}|{l}', [0.0]*s.HO)[y] = round(v, 3)
        srv = None if P18.get('srv_fijo') is None else dict(P18['srv_fijo'])
        for l in P18.get('srv_libre', ()):                     # año de entrada elegido por el modelo
            ys = [y for y in range(s.ND) if (l, y) in s.srv and s.srv[(l, y)] is not None and g(s.srv[(l, y)]) > 0.5]
            if ys and srv is not None: srv[l] = min(ys)
        return dict(locales={l: y for l, y in loc.items() if y is not None}, camiones=compras, nv=nv, srv_fijo=srv,
                    flete=[round(sum(g(s.ft[k]) for k in s.ft if k[1] == y), 3) for y in range(s.HO)],
                    propio=[round(sum(g(s.tr[k]) for k in s.tr if k[1] == y), 3) for y in range(s.HO)],
                    responsable=[int(round(g(s.res[y]))) for y in range(s.HO)],
                    vendedores=[round(g(s.ven[y]), 2) for y in range(s.HO)], administrativos=[round(g(s.adm[y]), 2) for y in range(s.HO)],
                    cerdas_compradas=[round(g(s.cbuy[y]), 2) for y in s.cbuy], ventas=ven, sin_destino={p: [round(g(s.w[(p, y)]), 2) for y in range(s.HO)] for p in s.prods if max(g(s.w[(p, y)]) for y in range(s.HO)) > 0.5})
