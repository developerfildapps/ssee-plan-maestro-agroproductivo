"""Rotación del maní de A y C: corrección agronómica de los planes aprobados.

A y C cultivan 2,75 ha de maní de invierno en la ladera abierta desde 2028. Sin rotación el maní se repetiría
todos los años en la misma tierra. La corrección agrega un segundo bloque de 2,75 ha en la vegetación secundaria
del bloque norte con menos de 15° de pendiente. Los dos bloques alternan cada año: uno lleva el maní y el otro la
hoja de rotación. El maní conserva su superficie, su rendimiento y su destino. B no tiene maní y no cambia.

La hoja de rotación se elige por estrategia en HOJA:
- 'cobertura': cobertura de leguminosa con chapia (USD 30 y 8 jornales por ha y año), sin cosecha;
- 'maiz': maíz de ladera con el rendimiento del maíz en ladera del modelo, para las granjas o la venta.
La apertura del bloque cuesta 16 jornales por ha, una sola vez, el año en que entra.
En el modelo el maní queda en la clase de la ladera y la hoja de rotación en la vegetación secundaria: los dos
bloques rinden igual, así que la suma anual es la misma que la de la alternancia física.

Se aplica dentro de modelo.carga, después de cargar el plan base. El plan definitivo (plan_definitivo.py) fija en cero
la hoja de rotación de este módulo y lleva la rotación del maní al bloque norte de 6,0 ha.
"""
import copy
import modelo as M

S = M.S
A = S.A
SUP = 2.75
DESDE = 2028
HAB_J = 16.0
# A: cobertura, mantiene bajo el capital; C: maíz para las granjas, mejora el resultado y el autoabastecimiento
HOJA = {'A': 'cobertura', 'C': 'maiz'}
ACT = {'cobertura': 'RCO', 'maiz': 'RMZ'}
ACTIVO = True


def define():
    import capa_a
    UB, FAM, G0 = capa_a.UB, capa_a.FAM, capa_a.G0
    nuevas = {}
    co = copy.deepcopy(A['MNI'])
    co.update(n='Cobertura en rotación con el maní', land=('SEC', 1.0), inv=0.0, invj=HAB_J, cost=30.0, jor=8.0, out={}, maiz=0, agua=0, fert=0)
    nuevas['RCO'] = co
    mz = copy.deepcopy(A['MZL'])
    mz.update(n='Maíz en rotación con el maní', land=('SEC', 1), invj=HAB_J)
    nuevas['RMZ'] = mz
    for k, a in nuevas.items():
        A[k] = a
        if k not in S.AK:
            S.AK.append(k)
            FAM[k] = k
            S.FAMK.append(k)
        G0[k] = G0.get('MNI' if k == 'RCO' else 'MZL', 1.0)
        UB[k] = 1000.0
        S.PASO6[k] = 0.1


def aplica(pid, pl):
    if not ACTIVO or pid not in HOJA:
        return
    b = pl['b']
    nd = len(next(iter(b.values())))
    for k in ACT.values():
        b[k] = [0.0] * nd
    b[ACT[HOJA[pid]]][DESDE - 2027] = SUP
    import comercial_a
    comercial_a._MEMO.clear()


_CARGA0 = M.carga


def _carga(pid, E_extra=None, mods=None, archivo=None):
    spec, pl, src = _CARGA0(pid, E_extra, mods, archivo)
    define()
    aplica(pid, pl)
    return (spec, pl, src)


M.carga = _carga
define()
