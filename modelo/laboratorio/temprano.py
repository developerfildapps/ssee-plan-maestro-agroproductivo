import sys; sys.path.insert(0, '/home/claude/lab')
from motor import *
import flujos132 as F
spec, pl, r = cargar(sys.argv[1]); preparar(spec)
m, d = medir_lab(pl); R = d['R']; c = F.calcular(pl, d)
df5 = DF25[:5]
rows = []
for a, e in c['econ'].items():
    J = np.array(e['jornales'][:5]); inv = np.array(e['inversion'][:5]); net = (np.array(e['facturacion'][:5]) + np.array(e['ahorro'][:5]) + np.array(e['transf_salida'][:5]) - np.array(e['transf_entrada'][:5]) - np.array(e['costo_directo'][:5]))
    rows.append((a, round(float((J*df5).sum()*25)), round(float((inv*df5).sum())), round(float((net*df5).sum())), round(float(((net - 25*J - inv)*df5).sum())), [round(x) for x in J]))
rows.sort(key=lambda x: x[4])
print('VP 2027-2031 por actividad: jornales x25, inversión, margen sin trabajo, económico; jornales por año')
for x in rows[:14]: print(x)
print('comercial 2027-2031: personal', [round(x) for x in R['com_personal'][:5]], 'costo', [round(x) for x in R['com_costo'][:5]], 'fte', [round(x, 1) for x in R['com_fte'][:5]])
print('ventas', [round(x) for x in R['ventas'][:6]], 'jor Orden', [round(x) for x in R['jor_hundidos'][:6]])
