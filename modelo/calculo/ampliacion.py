"""Variantes ampliadas de A, B y C: más aprovechamiento territorial sobre los planes aprobados.

Las configuraciones originales no usan este módulo y sus resultados no cambian.
La variante ampliada de cada familia toma el plan aprobado y le suma, sin cambiar sus granjas ni su guadua:
- arroz de invierno en 1 ha completa del borde del bajo, en lugar de 0,95 ha de arroz y 0,05 ha de maíz;
- 6,0 ha de la vegetación secundaria del bloque norte con menos de 15° de pendiente, en rotación anual:
  maní y descanso con abono verde (A y B) o maní y maíz para las granjas (C);
- café con manejo técnico bajo sombra en la vegetación secundaria del sur: 2 ha desde 2033 en A y 1 ha desde 2032 en B.

Las actividades nuevas son copias de actividades del motor con su clase de tierra y con los supuestos de SUPUESTOS,
marcados como confirmados o pendientes de validación. Cada evaluación pasa por el motor completo.
Uso: import ampliacion as AM; AM.evalua('A') devuelve la variante ampliada de A con la misma salida que modelo.evalua.
"""
import copy, json, os
import modelo as M
import capa_a

S = M.S
A, G, LAND, FIX = S.A, S.G, S.LAND, S.FIX
UB, FAM, G0 = capa_a.UB, capa_a.FAM, capa_a.G0
AQUI = os.path.dirname(os.path.abspath(__file__))
PLANES = json.load(open(os.path.join(AQUI, 'datos', 'ampliadas.json')))

SUPUESTOS = dict(
    cft_y=dict(v=490.0, rango=(240.0, 690.0), u='kg de café oro por ha en régimen', estado='pendiente',
               fuente='Rendimiento tecnificado de 0,49 t por ha en Zamora Chinchipe; el promedio nacional no llega a 5 qq por ha. Requiere parcela de prueba'),
    cft_cost=dict(v=450.0, u='USD por ha y año', estado='pendiente', fuente='Costo del café del modelo (USD 250) más USD 200 de fertilización'),
    cft_jor=dict(v=(40.0, 0.09), u='jornales por ha: fijo más jornales por kg de café oro', estado='pendiente', fuente='Calibrado para dar los 55 jornales del modelo con 169 kg'),
    cft_inv_extra=dict(v=150.0, u='USD por ha', estado='pendiente', fuente='Marquesina y secado adicional por ha'),
    des=dict(v=(30.0, 8.0), u='USD y jornales por ha en descanso por año', estado='pendiente', fuente='Chapia o abono verde en la mitad de la rotación'),
    hab=dict(v=16.0, u='jornales por ha para rozar el rastrojo al abrir el bloque norte', estado='pendiente', fuente='La Orden informa que el bloque norte está prácticamente desmontado'),
)
PADRE = dict(MZS='MZL', MNS='MNI', CFT='CAF', DES='MNI')
NUEVAS = ('MZS', 'MNS', 'CFT', 'DES')


def define_actividades(stress=None):
    st = stress or {}
    fi = st.get('f_inv_p', 1.0)
    fc = st.get('f_costo', 1.0)
    P = {k: v['v'] for k, v in SUPUESTOS.items()}
    nuevas = {}
    nuevas['MZS'] = dict(copy.deepcopy(A['MZL']), n='Maíz en la rotación del bloque norte', land=('SEC', 1), invj=P['hab'])
    cf = copy.deepcopy(A['CAF'])
    y = P['cft_y']
    cf.update(n='Café con manejo técnico bajo sombra', land=('SEC', 1), out=dict(cafe=y), cost=P['cft_cost'] * fc, jor=P['cft_jor'][0] + P['cft_jor'][1] * y,
              inv=A['CAF']['inv'] + P['cft_inv_extra'] * fi)
    nuevas['CFT'] = cf
    nuevas['MNS'] = dict(copy.deepcopy(A['MNI']), n='Maní en rotación en el bloque norte', land=('SEC', 1.0), invj=P['hab'])
    ds = copy.deepcopy(A['MNI'])
    ds.update(n='Descanso de la rotación con abono verde', land=('SEC', 1.0), inv=0.0, invj=0, cost=P['des'][0] * fc, jor=P['des'][1], out={}, maiz=0, agua=0, fert=0)
    nuevas['DES'] = ds
    for k, a in nuevas.items():
        A[k] = a
        if k not in S.AK:
            S.AK.append(k)
            FAM[k] = k
            S.FAMK.append(k)
        G0[k] = G0.get(PADRE[k], 1.0)
        UB[k] = 1000.0
        S.PASO6[k] = 0.1
    if 'BEN' in FIX:
        FIX['BEN']['req'] = sorted(set(FIX['BEN'].get('req', [])) | {'CAF', 'CFT'})


EXP = {}


def aplica(pl):
    b = pl['b']
    nd = len(next(iter(b.values())))
    for a in list(S.AK):
        if a in A and a not in b:
            b[a] = [0.0] * nd
    for a, lv in EXP.get('fija', {}).items():
        lv = (list(lv) + [lv[-1]] * nd)[:nd]
        b[a] = [float(lv[0])] + [float(lv[i] - lv[i - 1]) for i in range(1, nd)]
    for a, inc in EXP.get('suma', {}).items():
        b[a] = (list(b.get(a, [])) + [0.0] * nd)[:nd]
        for anio, q in inc.items():
            b[a][int(anio) - 2027] += float(q)
    # el módulo comercial guarda resultados por cantidades: se limpian después de preparar el plan
    import comercial_a
    comercial_a._MEMO.clear()


_CARGA0 = M.carga


def _carga(pid, E_extra=None, mods=None, archivo=None):
    spec, pl, src = _CARGA0(pid, E_extra, mods, archivo)
    if EXP:
        define_actividades((E_extra or {}).get('st'))
        aplica(pl)
    return (spec, pl, src)


M.carga = _carga
define_actividades()


class activa:
    """Contexto que activa la variante ampliada de una familia durante una o varias corridas del motor."""
    def __init__(self, pid):
        self.pid = pid

    def __enter__(self):
        global EXP
        EXP = copy.deepcopy(PLANES[self.pid]['plan'])
        return self

    def __exit__(self, *a):
        global EXP
        EXP = {}


def evalua(pid, **kw):
    with activa(pid):
        if pid == 'C':
            import config_c as CC
            return CC.evalua(**kw)
        return M.evalua(pid, **kw)
