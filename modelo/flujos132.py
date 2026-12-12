# -*- coding: utf-8 -*-
"""Auditoría de cierre: flujos físicos por producto, economía por actividad y fuentes y usos del dinero.
Todo sale de la simulación del modelo (sistema6.simular con detalle) y se concilia con sus totales.
Se importa desde exporta_impl.py con el escenario ya armado."""
import numpy as np
import sistema6 as S
from sistema6 import A, PROD, G, FIX, WAT, AK, ND, NY, emult, ramp

# unidades físicas de cada actividad: (factor, unidad física)
FISICA = dict(POC=(100, 'pollitos ingresados por año'), POB=(100, 'pollitos ingresados por año'), CEC=(10, 'cerdos terminados por año'), CEK=(10, 'cerdos terminados por año'),
              CEE=(10, 'cerdos terminados por año'), CEB=(10, 'cerdos terminados por año'), LEC=(10, 'lechones por año'),
              VAK=(10, 'vacas'), VAS=(10, 'vacas'), VAB=(10, 'vacas'), VAKr=(10, 'vacas'), VASr=(10, 'vacas'), VABr=(10, 'vacas'), VAF=(10, 'vacas'), VAFr=(10, 'vacas'),
              QUE=(10000, 'litros de leche procesados por año'), CHP=(1000, 'kg por año'), CHL=(1000, 'kg por año'), CHC=(1000, 'kg por año'), PRE=(1000, 'cañas preservadas por año'),
              MAN=(1000, 'lb por año'), MIE=(10, 'colmenas'), GAP=(100, 'gallinas'), GAC=(100, 'gallinas'), GAB=(100, 'gallinas'),
              PD=(1000, 'consumidores equivalentes'), PD2=(1000, 'consumidores equivalentes'), PV=(1000, 'consumidores equivalentes'), FLE=(1000, 'consumidores equivalentes'),
              TIL=(1, 'ha de espejo de agua'))
PROCESOS = dict(cerdo=('CHP', 'CHL', 'CHC'), leche=('QUE',), cana=('PRE',), manic=('MAN',))


def precio_ref(p):
    """Precio de referencia para valuar una transferencia interna: venta local, si no mayorista, si no compra evitada."""
    pr = PROD[p]
    return pr['s1'][1] or (pr.get('s2') or 0.0) or pr['pa'] or 0.0


def _inv_a(a):
    """v19: inversión por unidad y año; el galpón de la construcción progresiva cambia de costo desde el año indicado."""
    pm = G.get('poc_mixto') if a in ('POC', 'POB') else None
    v = np.full(NY, float(A[a]['inv']))
    if pm: v[pm['desde']:] += pm['dinv']
    return v
def _invj_a(a):
    pm = G.get('poc_mixto') if a in ('POC', 'POB') else None
    v = np.full(NY, float(A[a].get('invj', 0.0)))
    if pm: v[pm['desde']:] = pm['invj']
    return v
def calcular(pl, d, esc='esperado'):
    R = d['R']; L = d['L']
    b = {a: np.array(list(pl['b'].get(a, [0] * ND)) + [0] * (NY - ND), float) for a in AK}
    # ---- producción bruta por actividad y producto (positivos) e insumos propios consumidos (negativos)
    prod_a = {}; ins_a = {}; med = S.medio27(pl)
    ps = G.get('poc_sec'); bsec = S.secciones_poc(b['POC']) if (ps and 'POC' in b) else None
    for a in AK:
        if L[a].max() <= 1e-9: continue
        mu = emult(a, esc)
        q = np.array([sum(b[a][c] * ramp(a, y - c) * (0.5 if (y == 0 and c == 0 and a in med) else 1.0) for c in range(y + 1)) * mu for y in range(NY)])
        for p, k in A[a]['out'].items():
            rp = (A[a].get('ramp_out') or {}).get(p)
            qp = q if rp is None else np.array([sum(b[a][c] * rp[min(y - c, len(rp) - 1)] for c in range(y + 1)) * mu for y in range(NY)])
            if k > 0: prod_a.setdefault(p, {})[a] = qp * k
            elif k < 0: ins_a.setdefault(p, {})[a] = qp * (-k)
    # ---- ajustes de destino (11/12/2026): queso adicional con la leche que sobra, chacinados y maní procesados según su destino
    q14 = d.get('d14'); D14 = G.get('destino14')
    if q14 is not None and D14:
        if q14['que_L'].max() > 0:
            prod_a.setdefault('queso', {}).setdefault('QUE', np.zeros(NY)); prod_a['queso']['QUE'] = prod_a['queso']['QUE'] + q14['que_queso']
            ins_a.setdefault('leche', {}).setdefault('QUE', np.zeros(NY)); ins_a['leche']['QUE'] = ins_a['leche']['QUE'] + q14['que_L']
        for p_, a_, src in D14['procesos']:
            if a_ in A and q14['red'][p_].max() > 0:
                prod_a[p_][a_] = prod_a[p_][a_] - q14['red'][p_]
                ins_a[src][a_] = ins_a[src][a_] - q14['red'][p_] / A[a_]['out'][p_] * (-A[a_]['out'][src])
    # ---- destino de cada producto por año
    dest = {}
    for p in set(prod_a) | set(ins_a):
        bruto = sum(prod_a.get(p, {}).values()) if p in prod_a else np.zeros(NY)
        proc = sum(ins_a.get(p, {}).values()) if p in ins_a else np.zeros(NY)
        neto = np.array(d['prod'][p], float)
        obra = np.zeros(NY)
        if p == 'cana': obra = np.minimum(np.array(R['cana_obra']), np.maximum(bruto - proc, 0.0))
        if p == 'canap':
            raw = sum(prod_a.get('cana', {}).values()) - sum(ins_a.get('cana', {}).values())
            obra = np.minimum(np.array(R['cana_obra']) - np.minimum(np.array(R['cana_obra']), np.maximum(raw, 0.0)) - np.array(R['cana_comprada']), np.maximum(bruto, 0.0))
        dest[p] = dict(bruto=bruto, proceso=proc, obra=obra, auto=np.array(d['auto'][p]), v1=np.array(d['v1'][p]), v2=np.array(d['v2'][p]), desp=np.array(d['desp'][p]),
                       merma=np.array(d['mer'][p]) if 'mer' in d else np.zeros(NY), uso=np.array(d['uso'][p]) if 'uso' in d else np.zeros(NY),
                       control=bruto - proc - obra - neto)
        prr = PROD[p]
        dest[p]['fac'] = (np.array(d['ing'][p], float) if 'ing' in d else dest[p]['v1'] * prr['s1'][1] + dest[p]['v2'] * (prr.get('s2') or 0.0))
    # ---- economía por actividad y año
    imp = 1 + G['imprev']; pmc = G['p_maiz_c']
    maiz_uso = {a: L[a] * max(A[a].get('maiz', 0.0), 0.0) for a in AK if L[a].max() > 1e-9 and A[a].get('maiz', 0.0) > 0}
    # suero en las dietas porcinas (11/12/2026): menos maíz y menos soya en los cerdos, más el costo y los jornales de manejo
    s16 = d.get('s16'); cerdos_ = [a for a in ('CEC', 'CEK') if a in L and L[a].max() > 1e-9]; sh16 = {}
    if s16 is not None and np.max(s16['usado']) > 0 and cerdos_:
        tl_ = sum(L[a] for a in cerdos_)
        for a in cerdos_:
            sh16[a] = np.divide(L[a], tl_, out=np.zeros(NY), where=tl_ > 1e-9)
            maiz_uso[a] = maiz_uso[a] - sh16[a] * np.array(s16['dmaiz'])
    uso_tot = sum(maiz_uso.values()) if maiz_uso else np.zeros(NY)
    comp = np.array(R['maiz_comp']); propio_usado = np.minimum(np.array(R['maiz_prod']), uso_tot)
    econ = {}
    for a in AK:
        if L[a].max() <= 1e-9: continue
        fac = np.zeros(NY); aho = np.zeros(NY); tout = np.zeros(NY); tin = np.zeros(NY)
        for p, k in A[a]['out'].items():
            if p not in dest: continue
            ds = dest[p]
            if k > 0:
                pa = prod_a[p][a]; tot = ds['bruto']
                f = np.divide(pa, tot, out=np.zeros(NY), where=tot > 1e-9)
                pr = PROD[p]
                fac += f * ds['fac']
                aho += f * ds['auto'] * pr['pa']
                tout += f * (ds['proceso'] + ds['obra']) * precio_ref(p)
            else:
                tin += ins_a[p][a] * precio_ref(p)
        if A[a].get('maiz', 0.0) < 0:                                            # maíz propio: venta y entrega a la planta de alimento
            mzq = np.array([sum(b[a][c] * ramp(a, y - c) for c in range(y + 1)) * emult(a, esc) for y in range(NY)]) * (-A[a]['maiz'])
            fm = np.divide(mzq, np.array(R['maiz_prod']), out=np.zeros(NY), where=np.array(R['maiz_prod']) > 1e-9)
            fac += fm * np.array(R['maiz_vend']) * G['p_maiz_v']; tout += fm * propio_usado * pmc
        mz = maiz_uso.get(a, np.zeros(NY))
        f_mz = np.divide(mz, uso_tot, out=np.zeros(NY), where=uso_tot > 1e-9)
        costo = L[a] * A[a]['cost'] * imp + f_mz * comp * pmc * imp            # insumos con imprevistos y maíz comprado asignado por uso
        aj_jor = np.zeros(NY); aj_agua = np.zeros(NY)
        if q14 is not None and D14:
            if a == 'QUE': costo = costo + q14['que_cost'] * imp; aj_jor = aj_jor + q14['que_jor']; aj_agua = aj_agua + q14['que_agua']
            if a in q14['red_cost']: costo = costo + q14['red_cost'][a] * imp; aj_jor = aj_jor + q14['red_jor'][a]
            for p, k in A[a]['out'].items():                                 # acondicionamiento de la venta, por parte de producción
                if k > 0 and p in q14['acond'] and q14['acond'][p].max() > 0 and p in prod_a and a in prod_a[p]:
                    tot_p = sum(prod_a[p].values()); fa_ = np.divide(prod_a[p][a], tot_p, out=np.zeros(NY), where=tot_p > 1e-9)
                    costo = costo + fa_ * q14['acond'][p] * imp
        if a in sh16:                                                         # ración con suero: ahorro de soya y otros insumos y costo de manejo
            costo = costo + sh16[a] * (np.array(s16['costo']) - np.array(s16['dresto'])) * imp; aj_jor = aj_jor + sh16[a] * np.array(s16['jornales'])
        maiz_propio = f_mz * propio_usado                                       # kg de maíz propio que recibe (transferencia interna)
        fa = FISICA.get(a, (1, A[a].get('u', '')))
        produccion = {p: prod_a[p][a] for p, k in A[a]['out'].items() if k > 0 and p in prod_a and a in prod_a[p]}
        econ[a] = dict(produccion=produccion, escala=L[a], fisico=L[a] * fa[0], unidad_fisica=fa[1], facturacion=fac, ahorro=aho, costo_directo=costo, margen=fac - costo, aporte=fac + aho - costo,
                       transf_salida=tout, transf_entrada=tin + maiz_propio * pmc, maiz_kg=mz, maiz_propio_kg=maiz_propio,
                       jornales=L[a] * A[a]['jor'] + aj_jor + b[a] * _invj_a(a) + ((bsec - b[a]) * ps['m2_lote'] * ps['jor_m2'] if (a == 'POC' and bsec is not None) else 0.0),
                       superficie=L[a] * (A[a]['land'][1] if A[a]['land'][0] else 0.0),
                       inversion=b[a] * _inv_a(a) + ((bsec - b[a]) * ps['m2_lote'] * ps['cg'] if (a == 'POC' and bsec is not None) else 0.0), agua_mes_seco=L[a] * A[a].get('agua', 0.0) + aj_agua)
    # ---- conciliación con los totales del modelo
    fac_tot = sum(e['facturacion'] for e in econ.values())
    maiz_v = np.array(R['maiz_vend']) * G['p_maiz_v']; teca = np.maximum(np.array(R['teca']), 0)
    otros_ventas = np.array(R['ventas']) - fac_tot - teca                       # el maíz vendido ya está en sus actividades
    cost_tot = sum(e['costo_directo'] for e in econ.values())
    otros_costos = np.array(R['costos']) - cost_tot                             # crédito de nitrógeno y redondeos
    aho_tot = sum(e['ahorro'] for e in econ.values())
    return dict(dest=dest, econ=econ, conc=dict(maiz_vendido=maiz_v, teca=teca, otros_ventas=otros_ventas, otros_costos=otros_costos,
                                                dif_ahorro=np.array(R['evitado']) - aho_tot))


def fuentes_usos(C, R=None, NYr=20):
    """Fuentes y usos mensuales con aportes justo a tiempo y retiros que no obligan a nuevos aportes.
    C: componentes mensuales (negativos los egresos). Devuelve series mensuales y anuales."""
    n = len(C['ventas'])
    cobros = np.array(C['ventas'], float)
    gastos = -(np.array(C['costos'], float) + np.array(C['mano_obra_estructura'], float))
    inv_fija = -np.array(C['inversion_fija'], float); ct = -np.array(C['capital_trabajo'], float); repo = -np.array(C['reposicion'], float)
    flujo = cobros - gastos - inv_fija - ct - repo
    cum = np.cumsum(flujo)                                                      # déficit acumulado hipotético, sin financiación
    aport_acum = np.maximum(0.0, -np.minimum.accumulate(cum))                  # aportes justo a tiempo: la caja financiada nunca es negativa
    aporte = np.diff(np.concatenate([[0.0], aport_acum]))
    F0 = cum + aport_acum                                                       # caja financiada sin retiros
    # retiro al cierre de cada año: lo que puede salir sin que haga falta otro aporte después
    suf_min = np.minimum.accumulate(F0[::-1])[::-1]
    retiro = np.zeros(n); retirado = 0.0
    for m in range(11, n, 12):
        posible = max(0.0, suf_min[m] - retirado)
        retiro[m] = posible; retirado += posible
    caja = F0 - np.cumsum(retiro)
    mens = dict(cobros=cobros, aporte=aporte, gastos=gastos, inv_fija=inv_fija, capital_trabajo=ct, reposicion=repo, retiro=retiro, caja=caja, deficit_acum=cum, flujo=flujo)
    anual = {}
    for k in ('cobros', 'aporte', 'gastos', 'inv_fija', 'capital_trabajo', 'reposicion', 'retiro', 'flujo'):
        anual[k] = [float(mens[k][y * 12:(y + 1) * 12].sum()) for y in range(NYr)]
    anual['caja_inicial'] = [0.0] + [float(caja[y * 12 - 1]) for y in range(1, NYr)]
    anual['caja_final'] = [float(caja[y * 12 + 11]) for y in range(NYr)]
    anual['deficit_cierre'] = [float(cum[y * 12 + 11]) for y in range(NYr)]
    anual['deficit_max_anio'] = [float(-min(0.0, cum[y * 12:(y + 1) * 12].min())) for y in range(NYr)]
    return mens, anual
