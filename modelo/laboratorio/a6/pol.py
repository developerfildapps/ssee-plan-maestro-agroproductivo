# Aportes externos con la política de transferencias aprobada y reserva operativa de k meses (misma cuenta que transf2.py, escenario central).
import numpy as np
def iny_res(pl, d, k, S_, G_, caja_mensual):
    R = d['R']; ny = 25
    un = np.array(caja_mensual(pl, meses=12 * ny)['unidad'], float)
    rep = np.array(R['reposicion'][:ny], float)
    t0 = next((i for i in range(ny) if rep[i] > 1), None)
    prov = 0.0 if t0 is None else max(float(rep[t0:].mean()), max(float(rep[t0:t0 + j + 1].mean()) for j in range(ny - t0)))
    egr = np.maximum(0.0, -un)
    ese = np.array([(R['costos'][y] + R['mo_contratada'][y] + R['estructura'][y] + R['coord'][y] + R['com_personal'][y]) / 12.0 for y in range(ny)])
    resv = k * np.repeat(ese, 12); acp = np.cumsum(un); mes_min = int(np.argmin(acp))
    bal = 0.0; inj = 0.0; fondo = 0.0
    for m in range(12 * ny):
        y = m // 12; bal += un[m]
        if bal < resv[m]: inj += resv[m] - bal; bal = resv[m]
        if m % 12 == 11:
            if t0 is not None and y >= t0: fondo = max(0.0, fondo + prov - rep[y])
            if m < mes_min: continue
            fut = np.cumsum(un[m + 1:]); minS = float(min(0.0, fut.min())) if len(fut) else 0.0
            hold = max(egr[max(0, m - 11):m + 1].sum() / 6.0, k * ese[y]) + fondo
            bal -= max(0.0, bal - hold + minS)
    return inj
