# Reconciliación de la cobertura: flujo operativo, inversiones, reposiciones, fondo, ahorro alimentario y transferencias.
import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
spec, pl, r = cargar(sys.argv[1]); preparar(spec); m, d = medir_lab(pl); R = d['R']; ny = 25
ve = np.array(R['ventas'][:ny]); op = ve - np.array((R['costos'] + R['mo_contratada'] + R['estructura'] + R['coord'] + (R['ctc'] if 'ctc' in R else 0))[:ny])
inv = np.array(R['inversion'][:ny]); rep = np.array(R['reposicion'][:ny]); ev = np.array(R['evitado'][:ny]); g = np.array(R['gasto_com'][:ny]); cj = np.array(R['caja_unidad'][:ny])
t0 = next((i for i in range(ny) if rep[i] > 1), None)
prov = 0.0 if t0 is None else max(float(rep[t0:].mean()), max(float(rep[t0:t0+k+1].mean()) for k in range(ny - t0)))
pv = np.where(np.arange(ny) >= (t0 if t0 is not None else ny), prov, 0.0); fondo = np.cumsum(pv - rep)
trans = op - inv - pv                                    # efectivo que queda después de invertir y provisionar el fondo
acum = np.cumsum(cj)                                     # caja acumulada de la unidad (el efectivo externo cubre el saldo negativo)
filas = []
for y in range(ny):
    filas.append(dict(anio=2027 + y, ventas=round(ve[y]), flujo_operativo=round(op[y]), inversiones=round(inv[y]), reposiciones=round(rep[y]), provision=round(pv[y]), fondo=round(fondo[y]),
                      ahorro_alimentario=round(ev[y]), transferible=round(trans[y]), caja_acumulada=round(acum[y]), cob_monetaria=round(trans[y] / g[y], 3), cob_economica=round((trans[y] + ev[y]) / g[y], 3),
                      cob_sin_fondo=round((cj[y] + ev[y]) / g[y], 3), gasto=round(g[y])))
reg = slice(15, 25)
res = dict(provision=round(prov), primera_reposicion=None if t0 is None else 2027 + t0, fondo_min=round(float(fondo.min())),
           aporte_medio=round(float((cj + ev)[reg].mean())), caja_media=round(float(cj[reg].mean())), ahorro_medio=round(float(ev[reg].mean())), transferible_medio=round(float(trans[reg].mean())),
           cob_sin_fondo_media=round(float(((cj + ev) / g)[reg].mean()), 4), cob_economica_media=round(float(((trans + ev) / g)[reg].mean()), 4), cob_economica_min=round(float(((trans + ev) / g)[reg].min()), 4),
           cob_monetaria_media=round(float((trans / g)[reg].mean()), 4), cob_monetaria_min=round(float((trans / g)[reg].min()), 4), rep_media_regimen=round(float(rep[reg].mean())),
           primer_anio_caja_acum_pos=next((2027 + y for y in range(ny) if acum[y] >= 0 and y > 0), None), medir_sost=m['sost60'], medir_cob=round(m['cob'], 4), medir_cobf_min=round(m['cobf_min'], 4))
json.dump(dict(resumen=res, filas=filas), open(sys.argv[2], 'w'), indent=0)
print(res)
for f in filas[10:25]: print(f)
