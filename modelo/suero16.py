# -*- coding: utf-8 -*-
"""Suero de la quesería propia en las dietas porcinas (11/12/2026).

El suero dulce líquido que sale del queso fresco se usa en el día en la granja porcina. Las dietas aprobadas siguen siendo el punto
de partida: para cada categoría se reformula la ración diaria de mínimo costo con el suero como ingrediente adicional, con los mismos
requerimientos de energía, proteína, lisina digestible y calcio, el mismo núcleo vitamínico y mineral por animal y día, un tope de
materia seca total y un tope de suero en la materia seca. El suero se asigna mes a mes a las categorías donde ahorra más por litro,
sin superar el suero producido en ese mes. Lo que no se usa va a la compostera del sitio de granjas.

Composición del suero dulce líquido (por kg tal cual): Iowa State University, Pork Information Gateway PIG 07-06-01, tabla 1.
Recomendaciones de uso: la misma fuente (desde unos 23 kg de peso vivo, sí en gestación, no en lactancia, entrega diaria) y
Bauza y otros (2011), Revista Computadorizada de Producción Porcina 18(4): 25 a 30 % de la materia seca de la dieta.
"""
import numpy as np
from scipy.optimize import linprog

# ---------------------------------------------------------------- composición (suero dulce líquido, tal cual)
COMP = dict(ms=0.071, em_c=227.0, pb=0.9, lys=0.07 * 0.95, ca=0.05, p=0.05, lactosa=4.9, grasa=0.3, na=0.05, k=0.15, ph=6.2)
COMP_FUENTE = [
    ('Materia seca', '7,1 %', 'Iowa State, PIG 07-06-01; Bauza y otros (2011): 3,5 a 6,9 %'),
    ('Energía metabolizable', '227 kcal por kg (103 kcal por libra)', 'Iowa State, PIG 07-06-01'),
    ('Energía digestible', '3,5 Mcal por kg de materia seca', 'Bauza y otros (2011)'),
    ('Proteína bruta', '0,9 %', 'Iowa State; 14 a 15 % de la materia seca según Bauza y otros'),
    ('Lisina total', '0,07 %', 'Iowa State. Digestible: 95 % de la total, hipótesis'),
    ('Lactosa', 'unos 5 %', 'Iowa State; 70 a 80 % de la materia seca según Bauza y otros'),
    ('Calcio y fósforo', '0,05 % cada uno', 'Iowa State'),
    ('Grasa', '0,1 a 0,3 %', 'Bauza y otros: 2 a 4 % de la materia seca'),
    ('Sodio, potasio y cloruros', 'sin análisis propio', 'Feedipedia da 7 g de Na y 21 g de K por kg de materia seca del suero seco. Hipótesis: sin sal agregada en la tina'),
    ('Acidez', 'pH 6,0 a 6,5 al salir de la tina', 'Iowa State. Se acidifica en menos de 48 horas'),
]
# Lo que no corresponde: el suero en polvo (96 % de materia seca) no se usa como referencia de cantidades.

# ---------------------------------------------------------------- categorías porcinas del ciclo completo
# kg: alimento por cerdo vendido en la categoría (PRES de v12); dia: consumo diario de alimento seco (kg); dieta: clave de la dieta aprobada.
# lmax: suero máximo por animal y día (L); smax: suero máximo en la materia seca total. 'apto' = False si la categoría no recibe suero.
CAT = dict(
    gestacion=dict(n='Cerdas gestantes', dieta='cerda_gestacion', kg=2.4 * 300 / 22, dia=2.4, apto=True, lmax=10.0, smax=0.25,
                   motivo='Admite suero líquido según Iowa State'),
    lactancia=dict(n='Cerdas lactantes', dieta='cerda_lactacion', kg=5.5 * 65 / 22, dia=5.5, apto=False, lmax=0.0, smax=0.0,
                   motivo='No: el volumen de líquido baja el consumo de energía (Iowa State)'),
    destete=dict(n='Lechones destetados con preiniciador', dieta=None, kg=8.0, dia=0.35, apto=False, lmax=0.0, smax=0.0,
                 motivo='No: el suero líquido no se recomienda antes de unos 23 kg; los lechones usan suero en polvo dentro del preiniciador comprado'),
    recria=dict(n='Recría de 7 a 25 kg', dieta='cerdo_crecimiento', kg=22.0, dia=0.6, apto=False, lmax=0.0, smax=0.0,
                motivo='No: por debajo de unos 23 kg (Iowa State)'),
    crecimiento=dict(n='Crecimiento de 25 a 60 kg', dieta='cerdo_crecimiento', kg=(60 - 25) * 2.5, dia=(60 - 25) * 2.5 / 45.0, apto=True, lmax=8.0, smax=0.25,
                     motivo='Sí, desde unos 23 kg, a voluntad con el alimento seco'),
    terminacion=dict(n='Terminación de 60 a 100 kg', dieta='cerdo_engorde', kg=(100 - 60) * 3.1, dia=(100 - 60) * 3.1 / 45.0, apto=True, lmax=13.0, smax=0.25,
                     motivo='Sí; consumo de hasta 13 L por día cerca de los 60 kg (Iowa State)'),
)
for c in CAT.values(): c['dias'] = c['kg'] / c['dia']           # días de la categoría por cerdo vendido

# ---------------------------------------------------------------- logística y manejo (hipótesis)
LOG = dict(perdida=0.02,                   # suero que queda en moldes, mangueras y limpieza
           inv=dict(tanques=2 * 95.0, canoas=8 * 35.0, accesorios=90.0), vida=5,
           usd_dia=0.40,                   # detergente, desinfectante y colorante de identificación del suero (Agrocalidad, Acuerdo 0033 de 2019)
           km_dia=2.0,                     # ida y vuelta de la quesería del núcleo al sitio de granjas
           jor_dia=0.08,                   # carga, traslado, descarga, reparto y lavado: unos 40 minutos por día
           horas_max=24)                   # se usa dentro de las 24 horas: Iowa State registra hasta 40 % de pérdida de nutrientes en 48 horas
# Estacionalidad de la leche con pasto de lluvias (hipótesis sin registro propio): más leche de enero a mayo.
LECHE_MES = np.array([1.10, 1.15, 1.20, 1.20, 1.10, 1.00, 0.95, 0.90, 0.85, 0.85, 0.85, 0.85])
DM_ING = dict(maiz=0.88, soya=0.89, polvillo=0.90, aceite=0.99, nucleo=0.95, carbonato=0.99)

def _ing(tec, pm):
    import v12, v82
    P12 = v12.P12
    return dict(maiz=(3300, 8.0, 0.20, 0.02, 2.2, pm), soya=(3250, 46.0, 2.55, 0.30, 4.0, v82.P_SOYA), polvillo=(2900, 12.5, 0.45, 0.08, 8.0, P12['polvillo'][tec]),
                aceite=(8300, 0.0, 0.0, 0.0, 0.0, P12['aceite'][tec]), nucleo=(0, 0.0, 2.0, 16.0, 0.0, v82.P_NUC), carbonato=(0, 0.0, 0.0, 38.0, 0.0, P12['carbonato']))

def racion(cat, W, tec="cen", pm=None, dm_extra=0.0):
    """Ración diaria de mínimo costo de una categoría con W litros de suero. Devuelve kg por ingrediente, costo y nutrientes, o None."""
    import v12
    c = CAT[cat]; esp, em, pb, lys, ca, fb, pol, ace, nuc = v12.REQ[c['dieta']]
    ING = _ing(tec, pm); K = list(ING); F0 = c['dia']; s = COMP
    dm0 = F0 * 0.88
    # filas: energía, proteína, lisina, calcio (>=); fibra, polvillo, aceite, carbonato (<= proporción de la ración seca); materia seca; suero en la MS
    A = []; b = []
    A.append([-ING[k][0] for k in K]); b.append(-(em * F0 - s['em_c'] * W))
    A.append([-ING[k][1] for k in K]); b.append(-(pb * F0 - s['pb'] * W))
    A.append([-ING[k][2] for k in K]); b.append(-(lys * F0 - s['lys'] * W))
    A.append([-ING[k][3] for k in K]); b.append(-(ca * F0 - s['ca'] * W))
    A.append([ING[k][4] - fb for k in K]); b.append(0.0)
    A.append([(1 - pol) if k == 'polvillo' else -pol for k in K]); b.append(0.0)
    A.append([(1 - ace) if k == 'aceite' else -ace for k in K]); b.append(0.0)
    A.append([(1 - 0.10) if k == 'carbonato' else -0.10 for k in K]); b.append(0.0)
    A.append([DM_ING[k] for k in K]); b.append((1 + dm_extra) * dm0 - s['ms'] * W)
    if W > 0: A.append([-c['smax'] * DM_ING[k] for k in K]); b.append(-(1 - c['smax']) * s['ms'] * W)
    Aeq = [[1.0 if k == 'nucleo' else 0.0 for k in K]]; beq = [nuc * F0]
    r = linprog([ING[k][5] for k in K], A_ub=A, b_ub=b, A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * len(K), method='highs')
    if not r.success: return None
    x = dict(zip(K, r.x))
    return dict(kg=x, costo=float(r.fun), maiz=x['maiz'], resto=float(r.fun - x['maiz'] * ING['maiz'][5]), seco=float(sum(x.values())),
                ms=float(sum(x[k] * DM_ING[k] for k in K) + s['ms'] * W), W=W,
                em=float(sum(x[k] * ING[k][0] for k in K) + s['em_c'] * W), pb=float(sum(x[k] * ING[k][1] for k in K) + s['pb'] * W),
                lys=float(sum(x[k] * ING[k][2] for k in K) + s['lys'] * W), ca=float(sum(x[k] * ING[k][3] for k in K) + s['ca'] * W))

def curvas(tec='cen', pm=None, n=6):
    """Para cada categoría apta: raciones con 0 a W máximo litros y ahorro marginal por litro en cada tramo."""
    out = {}
    for cat, c in CAT.items():
        if not c['apto']: continue
        wmax = c['lmax']
        while wmax > 0 and racion(cat, wmax, tec, pm) is None: wmax -= 0.25
        ws = np.linspace(0, wmax, n); rs = [racion(cat, w, tec, pm) for w in ws]
        tramos = []
        for i in range(1, n):
            dw = ws[i] - ws[i-1]
            tramos.append(dict(w0=float(ws[i-1]), w1=float(ws[i]), ahorro_l=(rs[i-1]['costo'] - rs[i]['costo']) / dw,
                               dmaiz_l=(rs[i-1]['maiz'] - rs[i]['maiz']) / dw, dresto_l=(rs[i-1]['resto'] - rs[i]['resto']) / dw))
        out[cat] = dict(wmax=float(wmax), base=rs[0], tope=rs[-1], tramos=tramos)
    return out

def asignar(suero_mes, cerdos_anio, cur, f=1.0, costo_l=0.0):
    """Asignación mensual del suero a los tramos de mayor ahorro neto. suero_mes: litros disponibles por mes; cerdos_anio: cerdos
    vendidos por año (lotes × 10); f: factor de alimento del modelo (mortalidad y tecnología). Devuelve litros por categoría y mes y ahorros."""
    tr = []
    for cat, cc in cur.items():
        dias_mes = cerdos_anio * CAT[cat]['dias'] * f / 12.0            # animales-día de la categoría por mes
        for t in cc['tramos']:
            if t['ahorro_l'] - costo_l > 1e-9: tr.append((t['ahorro_l'], cat, t, dias_mes * (t['w1'] - t['w0'])))
    tr.sort(key=lambda z: -z[0])
    uso = {cat: np.zeros(12) for cat in cur}; dmaiz = np.zeros(12); dresto = np.zeros(12); ahorro = np.zeros(12)
    for m in range(12):
        disp = suero_mes[m]
        for a_l, cat, t, cap in tr:
            if disp <= 1e-9: break
            u = min(disp, cap); disp -= u; uso[cat][m] += u
            dmaiz[m] += u * t['dmaiz_l']; dresto[m] += u * t['dresto_l']; ahorro[m] += u * a_l
    usado = sum(v for v in uso.values())
    return dict(uso=uso, usado=usado, no_usado=np.maximum(suero_mes - usado, 0.0), dmaiz=dmaiz, dresto=dresto, ahorro=ahorro)

def perfil_suero(leche_casa_mes, vac=12):
    """Reparto mensual del suero: leche de cada mes según el pasto menos lo que toma la casa (nada en el mes de vacaciones)."""
    casa = np.array([0.0 if m == vac - 1 else 1.0 for m in range(12)]) * leche_casa_mes
    return casa
