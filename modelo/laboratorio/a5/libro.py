# Libro anual (desde la caja mensual) con la política de transferencias aprobada: caja generada, efectivo externo, excedente operativo, inversiones,
# capital de trabajo, reposiciones, fondo, reserva, reinversión, transferencias y ahorro alimentario. Uso: libro.py plan.json
import sys, json, os; sys.path.insert(0, '/home/claude/lab')
os.environ['CAL'] = 'q1'
from motor import *
f = sys.argv[1]; spec, pl, r = cargar(f); preparar(spec); d = simular(pl, detalle=True); R = d['R']; ny = 25
un = np.array(caja_mensual(pl, meses=12 * ny)['unidad'], float); ev = np.array(R['evitado'][:ny], float); rep = np.array(R['reposicion'][:ny], float); g = np.array(R['gasto_com'][:ny], float)
inv = np.array(R['inversion'][:ny], float); ctc = np.array(R['ctc'][:ny], float)
op = np.array(R['ventas'][:ny], float) - np.array((R['costos'] + R['mo_contratada'] + R['estructura'] + R['coord'])[:ny], float)
t0 = next((i for i in range(ny) if rep[i] > 1), None)
prov = 0.0 if t0 is None else max(float(rep[t0:].mean()), max(float(rep[t0:t0 + k + 1].mean()) for k in range(ny - t0)))
acp = np.cumsum(un); mes_min = int(np.argmin(acp)); egr = np.maximum(0.0, -un)
bal = 0.0; fondo = 0.0; inj_y = np.zeros(ny); T = np.zeros(ny); resv = np.zeros(ny); fon = np.zeros(ny); bal_y = np.zeros(ny)
for m in range(12 * ny):
    y = m // 12; bal += un[m]
    if bal < 0: inj_y[y] += -bal; bal = 0.0
    if m % 12 == 11:
        if t0 is not None and y >= t0: fondo = max(0.0, fondo + prov - rep[y])
        res_ = egr[max(0, m - 11):m + 1].sum() / 6.0; resv[y] = res_; fon[y] = fondo
        if m >= mes_min:
            fut = np.cumsum(un[m + 1:]); minS = float(min(0.0, fut.min())) if len(fut) else 0.0
            t = max(0.0, bal - res_ - fondo + minS); T[y] = t; bal -= t
        bal_y[y] = bal
cy = np.array([un[12 * y:12 * y + 12].sum() for y in range(ny)])
rows = []
for y in list(range(0, 15)) + ['reg']:
    if y == 'reg': s = slice(15, 25); fn = lambda a: float(np.mean(a[s]))
    else: fn = lambda a, y=y: float(a[y])
    rows.append(dict(anio=('2042-2051' if y == 'reg' else 2027 + y), excedente_operativo=round(fn(op)), inversiones=round(fn(inv)), reposiciones=round(fn(rep)), capital_trabajo=round(fn(ctc)),
                     caja_generada=round(fn(cy)), efectivo_externo=round(fn(inj_y)), transferencia=round(fn(T)), reinversion_propia=round(max(0.0, fn(inv) + fn(rep) - fn(inj_y))),
                     reserva_fin=round(fn(resv)), fondo_fin=round(fn(fon)), saldo_fin=round(fn(bal_y)), ahorro_alimentario=round(fn(ev)), gasto=round(fn(g))))
for r_ in rows: print(json.dumps(r_))
json.dump(rows, open('/home/claude/lab/a5/libro_%s' % os.path.basename(f), 'w'))
