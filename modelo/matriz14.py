# -*- coding: utf-8 -*-
"""Destino de toda la producción (11/12/2026): matriz física y conciliación económica por producto, año e implementación.

Identidad física de cada producto y año:
  existencias iniciales + producción propia + entradas autorizadas
  = autoconsumo + venta + transformación + uso interno + merma + existencias finales.
El modelo trabaja por año y no guarda existencias de un año al otro: los perecederos se consumen o venden en el año y el
grano se guarda dentro del año en la bodega. La variación de existencias es cero y la diferencia sin explicar es lo que
quedaría sin destino.

Costos por producto: costo directo de cada actividad (insumos con imprevistos, maíz comprado y acondicionamiento) repartido
entre sus productos por valor; el maíz propio que comen los animales lleva su costo a esas actividades; la materia prima propia
que se transforma (cerdo, leche, caña, maní en cáscara) lleva su costo al producto transformado. Los canales comerciales, la mano
de obra contratada, la estructura, la coordinación, la inversión y la reposición son costos comunes y se restan una sola vez."""
import numpy as np
import sistema6 as S
from sistema6 import A, PROD, G, NY
from flujos132 import precio_ref

CADENAS = [('cerdo', ('CHP', 'CHL', 'CHC')), ('manic', ('MAN',)), ('leche', ('QUE',)), ('cana', ('PRE',))]
COMUNES_CANAL = ('PD', 'PD2', 'PV', 'FLE')
DESTINO_TXT = dict(
    leche='Uso interno: leche que queda para la cría de los terneros cuando la planta láctea no puede recibirla',
    cana='Uso interno: caña de la obra de galpones de guadua', canap='Uso interno: caña preservada de la obra de galpones de guadua',
    maiz='Uso interno: alimento de pollos, cerdos y gallinas')


def _z():
    return np.zeros(NY)


def matriz(pl, d, FX):
    R = d['R']; dest = FX['dest']; econ = FX['econ']
    # ------------------------------------------------------------------ física
    fis = {}
    for p, ds in dest.items():
        prod = ds['bruto']; ent = _z(); uso = ds['obra'] + ds['uso']
        if p == 'cana':
            ent = np.array(R['cana_comprada'], float); uso = uso + ent
        if max(prod.max(), ent.max()) <= 1e-9: continue
        venta = ds['v1'] + ds['v2']
        dif = prod + ent - (ds['auto'] + ds['proceso'] + uso + venta + ds['merma'])
        fis[p] = dict(produccion=prod, entradas=ent, autoconsumo=ds['auto'], transformacion=ds['proceso'], uso_interno=uso,
                      venta=venta, venta_red=ds['v1'], venta_otros=ds['v2'], merma=ds['merma'], existencias=_z(), diferencia=dif,
                      sin_destino=ds['desp'])
    mp = np.array(R['maiz_prod']); mc = np.array(R['maiz_comp']); mu = np.array(R['maiz_uso']); mv = np.array(R['maiz_vend'])
    if mp.max() > 0 or mc.max() > 0:
        fis['maiz'] = dict(produccion=mp, entradas=mc, autoconsumo=_z(), transformacion=_z(), uso_interno=mu, venta=mv, venta_red=_z(),
                           venta_otros=mv, merma=_z(), existencias=_z(), diferencia=mp + mc - mu - mv, sin_destino=_z())
    # ------------------------------------------------------------------ costos absorbidos
    pool = {p: _z() for p in list(fis) + ['maiz']}
    comun = dict(canales=_z(), otras=_z())
    mz_act = [a for a in econ if A[a].get('maiz', 0.0) < 0]
    cmz = sum((econ[a]['costo_directo'] for a in mz_act), _z())
    usado = np.minimum(mp, mu); f_int = np.divide(usado, mp, out=np.zeros(NY), where=mp > 1e-9)
    pool['maiz'] = pool['maiz'] + cmz * (1 - f_int)
    usr = {a: econ[a]['maiz_propio_kg'] for a in econ if np.max(econ[a]['maiz_propio_kg']) > 1e-9}
    tusr = sum(usr.values(), _z())
    extra = {a: cmz * f_int * np.divide(v, tusr, out=np.zeros(NY), where=tusr > 1e-9) for a, v in usr.items()}
    act_prod = {}
    for a, e in econ.items():
        if a in mz_act: continue
        c = e['costo_directo'] + extra.get(a, _z())
        outs = {p: q for p, q in e['produccion'].items() if np.max(q) > 1e-9}
        if not outs:
            comun['canales' if a in COMUNES_CANAL else 'otras'] += c; continue
        PC = (G.get('agro16') or {}).get('peso_costo', {}).get(a)
        if PC:                                                                 # huerta y frutales: costo por especie según su diseño
            q14 = d.get('d14'); imp = 1 + G['imprev']
            ac = {p: (np.array(q14['acond'][p]) * imp if (q14 is not None and p in q14['acond']) else _z()) for p in outs}
            base = c - sum(ac.values(), _z()); tw = sum(PC.get(p, 0.0) for p in outs)
            for p in outs:
                pool.setdefault(p, _z()); pool[p] = pool[p] + base * (PC.get(p, 0.0) / tw if tw > 0 else 1.0 / len(outs)) + ac[p]
                act_prod.setdefault(p, []).append(a)
            continue
        val = {p: q * precio_ref(p) for p, q in outs.items()}; tv = sum(val.values(), _z())
        for p in outs:
            sh = np.divide(val[p], tv, out=np.full(NY, 1.0 / len(outs)), where=tv > 1e-9)
            pool.setdefault(p, _z()); pool[p] = pool[p] + c * sh
            act_prod.setdefault(p, []).append(a)
    # la materia prima propia transformada lleva su costo al producto transformado
    for src, acts in CADENAS:
        if src not in fis or src not in pool: continue
        b_ = fis[src]['produccion']; f_tr = np.divide(fis[src]['transformacion'], b_, out=np.zeros(NY), where=b_ > 1e-9)
        mov = pool[src] * f_tr; pool[src] = pool[src] - mov
        inp = {}
        for a_ in acts:
            if a_ not in A or src not in A[a_]['out']: continue
            for p_t, k in A[a_]['out'].items():
                if k > 0 and p_t in fis:
                    inp[p_t] = inp.get(p_t, _z()) + fis[p_t]['produccion'] * (-A[a_]['out'][src] / k)
        ti = sum(inp.values(), _z())
        for p_t, v in inp.items():
            pool[p_t] = pool[p_t] + mov * np.divide(v, ti, out=np.zeros(NY), where=ti > 1e-9)
        if not inp: pool[src] = pool[src] + mov
    # caña de obra: su costo va a los galpones (pollo); leche de los terneros: su costo va al ganado
    for src, dst in (('cana', 'pollo'), ('canap', 'pollo'), ('leche', 'ganado')):
        if src in fis and dst in pool:
            b_ = fis[src]['produccion']; f_u = np.divide(fis[src]['uso_interno'] - fis[src]['entradas'], b_, out=np.zeros(NY), where=b_ > 1e-9)
            f_u = np.clip(f_u, 0, 1); mov = pool[src] * f_u; pool[src] = pool[src] - mov; pool[dst] = pool[dst] + mov
    # v19: la caña comprada para la obra de los galpones (antes de la primera cosecha propia o por faltante) es costo del pollo
    if 'cana_comprada' in R and 'pollo' in pool:
        pool['pollo'] = pool['pollo'] + np.array(R['cana_comprada'], float) * G.get('p_cana_compra', 3.5) * (1 + G['imprev'])
    # ------------------------------------------------------------------ económica
    eco = {}
    for p, f in fis.items():
        if p == 'maiz':
            fac = mv * G['p_maiz_v']; aho = _z()
        else:
            pr = PROD[p]; fac = dest[p]['fac'] if 'fac' in dest.get(p, {}) else f['venta_red'] * pr['s1'][1] + f['venta_otros'] * (pr.get('s2') or 0.0); aho = f['autoconsumo'] * pr['pa']
        c = pool.get(p, _z())
        eco[p] = dict(facturacion=fac, ahorro=aho, costos=c, margen=fac - c, aporte=fac + aho - c)
    teca = np.maximum(np.array(R['teca']), 0.0)
    if 'com_costo' in R: comun['canales'] = comun['canales'] + np.array(R['com_costo']) * (1 + G['imprev'])     # sistema comercial: logística, locales, incobrables y gastos de venta
    comunes = dict(teca=teca, canales=comun['canales'], otras_actividades=comun['otras'], credito_N=-np.array(R['credito_N']), ctc=(np.array(R['ctc']) if 'ctc' in R else _z()),
                   mano_obra=np.array(R['mo_contratada']), estructura=np.array(R['estructura']) + np.array(R['coord']),
                   inversion=np.array(R['inversion']) + np.array(R['reposicion']))
    tot_fac = sum((e['facturacion'] for e in eco.values()), _z()) + teca
    tot_aho = sum((e['ahorro'] for e in eco.values()), _z())
    tot_cost_op = sum((e['costos'] for e in eco.values()), _z()) + comun['canales'] + comun['otras'] - np.array(R['credito_N'])
    aporte = tot_fac + tot_aho - tot_cost_op - comunes['mano_obra'] - comunes['estructura'] - comunes['inversion'] - comunes['ctc']
    control = dict(ventas=tot_fac - np.array(R['ventas']), evitado=tot_aho - np.array(R['evitado']), costos=tot_cost_op - np.array(R['costos']),
                   aporte=aporte - np.array(R['aporte']))
    # ------------------------------------------------------------------ subproductos (estimación por coeficientes)
    sub = {}
    if 'queso' in fis and 'leche' in fis:
        qkg = fis['queso']['produccion'] / 2.20462
        s16 = d.get('s16')
        if s16 is not None and G.get('suero16'):
            sub['suero'] = dict(n='Suero de quesería', u='L', cantidad=np.array(s16['generado']), usado=np.array(s16['usado']), no_usado=np.array(s16['no_usado']),
                                perdida=np.array(s16['perdida']),
                                destino='Ración de los cerdos de 25 a 60 kg, en el día; lo que no se usa va a la compostera del sitio de granjas',
                                valor=np.array(s16['ahorro']) - np.array(s16['costo']),
                                nota='Transferencia interna: no se factura. Su valor es el maíz, la soya y los otros insumos que la granja deja de comprar, menos el manejo.')
        else:
            sub['suero'] = dict(n='Suero de quesería', u='L', cantidad=np.maximum(fis['leche']['transformacion'] - qkg, 0.0),
                                destino='Uso interno: bebida y alimento de los cerdos de la granja', valor=0.0,
                                nota='Leche que entra a la quesería menos el queso que sale: unos 7 litros por kg de queso. La dieta aprobada no lo descuenta: su ahorro de alimento no se carga.')
    if 'pollo' in fis:
        sub['faena_pollo'] = dict(n='Vísceras, plumas y sangre de la faena de pollos', u='kg', cantidad=fis['pollo']['produccion'] * (1 / 0.75 - 1),
                                  destino='Compostaje en el sitio de granjas y efluentes al biodigestor y humedal previstos en el diseño avícola', valor=0.0,
                                  nota='Rendimiento de canal de 75 % (diseño avícola v13.1). El trabajo es parte de la faena.')
    if 'cerdo' in fis:
        sub['faena_cerdo'] = dict(n='Subproductos de la faena de cerdos', u='kg', cantidad=fis['cerdo']['produccion'] * (1 / 0.75 - 1),
                                  destino='Quedan en el camal con el servicio de faena contratado', valor=0.0,
                                  nota='La faena de cerdos se contrata por cabeza; el camal dispone de los subproductos.')
    if 'manic' in fis and fis['manic']['transformacion'].max() > 0:
        sub['cascara_mani'] = dict(n='Cáscara de maní', u='lb', cantidad=fis['manic']['transformacion'] * 0.35,
                                   destino='Abono y cobertura de suelo en la huerta', valor=0.0, nota='35 % del maní en cáscara.')
    sub['estiercol'] = dict(n='Estiércol y gallinaza', u='USD de nitrógeno', cantidad=np.array(R['credito_N']),
                            destino='Abono propio de los cultivos', valor=None, nota='Su nitrógeno ya reemplaza fertilizante en el modelo (crédito de nitrógeno).')
    return dict(fis=fis, eco=eco, comunes=comunes, control=control, sub=sub)
