import os
import numpy as np
from scipy.optimize import linprog
COMP = dict(ms=0.071, em_c=227.0, pb=0.9, lys=0.07 * 0.95, ca=0.05, p=0.05, lactosa=4.9, grasa=0.3, na=0.05, k=0.15, ph=6.2)
COMP_FUENTE = [('Materia seca', '7,1 %', 'Iowa State, PIG 07-06-01; Bauza y otros (2011): 3,5 a 6,9 %'), ('Energía metabolizable', '227 kcal por kg (103 kcal por libra)', 'Iowa State, PIG 07-06-01'), ('Energía digestible', '3,5 Mcal por kg de materia seca', 'Bauza y otros (2011)'), ('Proteína bruta', '0,9 %', 'Iowa State; 14 a 15 % de la materia seca según Bauza y otros'), ('Lisina total', '0,07 %', 'Iowa State. Digestible: 95 % de la total, hipótesis'), ('Lactosa', 'unos 5 %', 'Iowa State; 70 a 80 % de la materia seca según Bauza y otros'), ('Calcio y fósforo', '0,05 % cada uno', 'Iowa State'), ('Grasa', '0,1 a 0,3 %', 'Bauza y otros: 2 a 4 % de la materia seca'), ('Sodio, potasio y cloruros', 'sin análisis propio', 'Feedipedia da 7 g de Na y 21 g de K por kg de materia seca del suero seco. Hipótesis: sin sal agregada en la tina'), ('Acidez', 'pH 6,0 a 6,5 al salir de la tina', 'Iowa State. Se acidifica en menos de 48 horas')]
CAT = dict(gestacion=dict(n='Cerdas gestantes', dieta='cerda_gestacion', kg=2.4 * 300 / 22, dia=2.4, apto=True, lmax=10.0, smax=0.25, motivo='Admite suero líquido según Iowa State'), lactancia=dict(n='Cerdas lactantes', dieta='cerda_lactacion', kg=5.5 * 65 / 22, dia=5.5, apto=False, lmax=0.0, smax=0.0, motivo='No: el volumen de líquido baja el consumo de energía (Iowa State)'), destete=dict(n='Lechones destetados con preiniciador', dieta=None, kg=8.0, dia=0.35, apto=False, lmax=0.0, smax=0.0, motivo='No: el suero líquido no se recomienda antes de unos 23 kg; los lechones usan suero en polvo dentro del preiniciador comprado'), recria=dict(n='Recría de 7 a 25 kg', dieta='cerdo_crecimiento', kg=22.0, dia=0.6, apto=False, lmax=0.0, smax=0.0, motivo='No: por debajo de unos 23 kg (Iowa State)'), crecimiento=dict(n='Crecimiento de 25 a 60 kg', dieta='cerdo_crecimiento', kg=(60 - 25) * 2.5, dia=(60 - 25) * 2.5 / 45.0, apto=True, lmax=8.0, smax=0.25, motivo='Sí, desde unos 23 kg, a voluntad con el alimento seco'), terminacion=dict(n='Terminación de 60 a 100 kg', dieta='cerdo_engorde', kg=(100 - 60) * 3.1, dia=(100 - 60) * 3.1 / 45.0, apto=True, lmax=13.0, smax=0.25, motivo='Sí; consumo de hasta 13 L por día cerca de los 60 kg (Iowa State)'))
for c in CAT.values():
    c['dias'] = c['kg'] / c['dia']
LOG = dict(perdida=0.02, inv=dict(tanques=2 * 95.0, canoas=8 * 35.0, accesorios=90.0), vida=5, usd_dia=0.4, km_dia=2.0, jor_dia=0.08, horas_max=24)
LECHE_MES = np.array([1.1, 1.15, 1.2, 1.2, 1.1, 1.0, 0.95, 0.9, 0.85, 0.85, 0.85, 0.85])
DM_ING = dict(maiz=0.88, soya=0.89, polvillo=0.9, aceite=0.99, nucleo=0.95, carbonato=0.99)

def _ing(tec, pm):
    import capa_i, capa_e
    P12 = capa_i.P12
    return dict(maiz=(3300, 8.0, 0.2, 0.02, 2.2, pm), soya=(3250, 46.0, 2.55, 0.3, 4.0, capa_e.P_SOYA), polvillo=(2900, 12.5, 0.45, 0.08, 8.0, P12['polvillo'][tec]), aceite=(8300, 0.0, 0.0, 0.0, 0.0, P12['aceite'][tec]), nucleo=(0, 0.0, 2.0, 16.0, 0.0, capa_e.P_NUC), carbonato=(0, 0.0, 0.0, 38.0, 0.0, P12['carbonato']))

def racion(cat, W, tec='cen', pm=None, dm_extra=0.0):
    import capa_i
    c = CAT[cat]
    esp, em, pb, lys, ca, fb, pol, ace, nuc = capa_i.REQ[c['dieta']]
    ING = _ing(tec, pm)
    K = list(ING)
    F0 = c['dia']
    s = COMP
    dm0 = F0 * 0.88
    A = []
    b = []
    A.append([-ING[k][0] for k in K])
    b.append(-(em * F0 - s['em_c'] * W))
    A.append([-ING[k][1] for k in K])
    b.append(-(pb * F0 - s['pb'] * W))
    A.append([-ING[k][2] for k in K])
    b.append(-(lys * F0 - s['lys'] * W))
    A.append([-ING[k][3] for k in K])
    b.append(-(ca * F0 - s['ca'] * W))
    A.append([ING[k][4] - fb for k in K])
    b.append(0.0)
    A.append([1 - pol if k == 'polvillo' else -pol for k in K])
    b.append(0.0)
    A.append([1 - ace if k == 'aceite' else -ace for k in K])
    b.append(0.0)
    A.append([1 - 0.1 if k == 'carbonato' else -0.1 for k in K])
    b.append(0.0)
    A.append([DM_ING[k] for k in K])
    b.append((1 + dm_extra) * dm0 - s['ms'] * W)
    if W > 0:
        A.append([-c['smax'] * DM_ING[k] for k in K])
        b.append(-(1 - c['smax']) * s['ms'] * W)
    Aeq = [[1.0 if k == 'nucleo' else 0.0 for k in K]]
    beq = [nuc * F0]
    r = linprog([ING[k][5] for k in K], A_ub=A, b_ub=b, A_eq=Aeq, b_eq=beq, bounds=[(0, None)] * len(K), method='highs')
    if not r.success:
        return None
    x = dict(zip(K, r.x))
    return dict(kg=x, costo=float(r.fun), maiz=x['maiz'], resto=float(r.fun - x['maiz'] * ING['maiz'][5]), seco=float(sum(x.values())), ms=float(sum((x[k] * DM_ING[k] for k in K)) + s['ms'] * W), W=W, em=float(sum((x[k] * ING[k][0] for k in K)) + s['em_c'] * W), pb=float(sum((x[k] * ING[k][1] for k in K)) + s['pb'] * W), lys=float(sum((x[k] * ING[k][2] for k in K)) + s['lys'] * W), ca=float(sum((x[k] * ING[k][3] for k in K)) + s['ca'] * W))

def curvas(tec='cen', pm=None, n=6):
    out = {}
    for cat, c in CAT.items():
        if not c['apto']:
            continue
        wmax = c['lmax']
        while wmax > 0 and racion(cat, wmax, tec, pm) is None:
            wmax -= 0.25
        ws = np.linspace(0, wmax, n)
        rs = [racion(cat, w, tec, pm) for w in ws]
        tramos = []
        for i in range(1, n):
            dw = ws[i] - ws[i - 1]
            tramos.append(dict(w0=float(ws[i - 1]), w1=float(ws[i]), ahorro_l=(rs[i - 1]['costo'] - rs[i]['costo']) / dw, dmaiz_l=(rs[i - 1]['maiz'] - rs[i]['maiz']) / dw, dresto_l=(rs[i - 1]['resto'] - rs[i]['resto']) / dw))
        out[cat] = dict(wmax=float(wmax), base=rs[0], tope=rs[-1], tramos=tramos)
    return out

def asignar(suero_mes, cerdos_anio, cur, f=1.0, costo_l=0.0):
    tr = []
    for cat, cc in cur.items():
        dias_mes = cerdos_anio * CAT[cat]['dias'] * f / 12.0
        for t in cc['tramos']:
            if t['ahorro_l'] - costo_l > 1e-09:
                tr.append((t['ahorro_l'], cat, t, dias_mes * (t['w1'] - t['w0'])))
    tr.sort(key=lambda z: -z[0])
    uso = {cat: np.zeros(12) for cat in cur}
    dmaiz = np.zeros(12)
    dresto = np.zeros(12)
    ahorro = np.zeros(12)
    for m in range(12):
        disp = suero_mes[m]
        for a_l, cat, t, cap in tr:
            if disp <= 1e-09:
                break
            u = min(disp, cap)
            disp -= u
            uso[cat][m] += u
            dmaiz[m] += u * t['dmaiz_l']
            dresto[m] += u * t['dresto_l']
            ahorro[m] += u * a_l
    usado = sum((v for v in uso.values()))
    return dict(uso=uso, usado=usado, no_usado=np.maximum(suero_mes - usado, 0.0), dmaiz=dmaiz, dresto=dresto, ahorro=ahorro)

def perfil_suero(leche_casa_mes, vac=12):
    casa = np.array([0.0 if m == vac - 1 else 1.0 for m in range(12)]) * leche_casa_mes
    return casa
