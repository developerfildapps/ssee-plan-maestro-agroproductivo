# Política de transferencias al seminario sobre la caja mensual. Uso: transf.py plan.json escenario tope salida.jsonl [central.npz]
# P0: política aprobada (versión 18) más fondo de reposición (versión 19): sin transferencias hasta pasar el mínimo de la caja acumulada; cada
#     diciembre se transfiere lo que excede dos meses de egresos, los déficits futuros del plan y el saldo del fondo de reposición.
# P1: igual, pero puede transferir antes del mínimo usando el margen bajo el tope (no obliga a superar el tope en el plan).
# Los déficits futuros salen siempre del plan central (información disponible al decidir); se aplican sobre la caja realizada del escenario.
import sys, json, copy, os; sys.path.insert(0, '/home/claude/lab')
from motor import *
RESK = float(os.environ.get('RES', '0'))   # reserva operativa en meses de egresos operativos esenciales
src, esc, tope, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]; cen = sys.argv[5] if len(sys.argv) > 5 else None
ESC = dict(central=({}, {}), cana5=({}, dict(p_canap=5.0)), sin_comprador=(dict(cana=False), {}), precio95=(dict(f_precio=0.95), {}), costos110=(dict(f_costo=1.10), {}),
           inversion120=(dict(f_inv_p=1.2), {}), cana5_inv120=(dict(f_inv_p=1.2), dict(p_canap=5.0)))
st, sp = ESC[esc]; spec0, pl0, _ = cargar(src); spec = dict(spec0); spec.update(sp); preparar(spec, st); C17._MEMO.clear(); pl = copy.deepcopy(pl0)
if os.environ.get('CALR'): G['cal_real'] = True
if esc == 'sin_comprador':
    for a in ('GUL', 'GUB', 'GUF', 'PRE'):
        if a in pl['b']: pl['b'][a] = [0.0] * len(pl['b'][a])
    pl['fix']['PRES'] = None
d = simular(pl, detalle=True); R = d['R']; ny = 25
un = np.array(caja_mensual(pl, meses=12 * ny)['unidad'], float)
g = np.array(R['gasto_com'][:ny], float); ev = np.array(R['evitado'][:ny], float); rep = np.array(R['reposicion'][:ny], float); cj = np.array(R['caja_unidad'][:ny], float)
t0 = next((i for i in range(ny) if rep[i] > 1), None)
prov = 0.0 if t0 is None else max(float(rep[t0:].mean()), max(float(rep[t0:t0 + k + 1].mean()) for k in range(ny - t0)))
if esc == 'central' and cen: np.savez(cen, un=un, prov=prov, t0=-1 if t0 is None else t0)
if cen and esc != 'central':
    z = np.load(cen); unp = z['un']; provp = float(z['prov']); t0p = int(z['t0']); t0p = None if t0p < 0 else t0p
else: unp, provp, t0p = un, prov, t0
acp = np.cumsum(unp); mes_min = int(np.argmin(acp))
egr = np.maximum(0.0, -un); ese = np.array([(R['costos'][y] + R['mo_contratada'][y] + R['estructura'][y] + R['coord'][y] + R['com_personal'][y]) / 12.0 for y in range(ny)]); resv = RESK * np.repeat(ese, 12); df = 1 / 1.1 ** np.arange(1, ny + 1)
def politica(margen):
    bal = 0.0; inj = 0.0; inj_y = np.zeros(ny); T = np.zeros(ny); fondo = 0.0
    for m in range(12 * ny):
        y = m // 12; bal += un[m]
        if bal < resv[m]: inj += resv[m] - bal; inj_y[y] += resv[m] - bal; bal = resv[m]
        if m % 12 == 11:
            if t0p is not None and y >= t0p: fondo = max(0.0, fondo + provp - rep[y])
            if margen is None and m < mes_min: continue
            fut = np.cumsum(unp[m + 1:]); minS = float(min(0.0, fut.min())) if len(fut) else 0.0
            res_ = egr[max(0, m - 11):m + 1].sum() / 6.0
            hold = max(res_, RESK * ese[y]) + fondo
            if isinstance(margen, str): t = float(margen[1:]) * (bal - hold)     # reparto fijo de una fracción del saldo disponible, sin reservar para el crecimiento
            elif margen is None: t = bal - hold + minS
            else: t = min(bal - hold, bal - inj - hold, bal - hold + minS + max(0.0, margen * tope - inj))   # sólo caja propia neta de todos los aportes externos
            t = max(0.0, t); T[y] = t; bal -= t
    return T, inj, inj_y
o = dict(plan=src.split('/')[-1], esc=esc, res=RESK, calr=bool(os.environ.get('CALR')), ese_reg=round(float(ese[15:25].mean())), ext_motor=round(float(-min(0.0, np.cumsum(un).min()))))
for nom, mg in (('P0', None), ('P1', 1.0), ('R25', 's0.25'), ('R50', 's0.5')):
    T, inj, inj_y = politica(mg); reg = slice(15, 25)
    pos = [y for y in range(ny) if T[y] > 1.0]; prim = 2027 + pos[0] if pos else None
    sost = next((2027 + y for y in range(ny) if all(T[k] > 1.0 for k in range(y, ny))), None)
    cm = (T / g); ce = (T + ev) / g
    s60m = next((2027 + y for y in range(ny) if all(cm[k] >= 0.6 for k in range(y, ny))), None)
    s60e = next((2027 + y for y in range(ny) if all(ce[k] >= 0.6 for k in range(y, ny))), None)
    o[nom] = dict(inyecciones=round(inj), primera=prim, sostenible=sost, transf_reg=round(float(T[reg].mean())), cob_mon=round(float(cm[reg].mean()), 4),
                  cob_eco=round(float(ce[reg].mean()), 4), s60_mon=s60m, s60_eco=s60e, va_transf=round(float((T * df).sum())), serie=[round(float(x)) for x in T],
                  inj_serie=[round(float(x)) for x in inj_y])
o['prov'] = round(prov); o['ev_reg'] = round(float(ev[15:25].mean())); o['gasto_reg'] = round(float(g[15:25].mean()))
print(json.dumps({k: v for k, v in o.items() if k not in ('P0', 'P1', 'R25', 'R50')}), {k: {kk: vv for kk, vv in o[k].items() if 'serie' not in kk} for k in ('P0', 'P1', 'R25', 'R50')}, flush=True)
open(out, 'a').write(json.dumps(o) + '\n')
