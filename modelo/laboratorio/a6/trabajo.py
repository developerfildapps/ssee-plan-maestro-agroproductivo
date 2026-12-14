# Demanda mensual de jornales frente a la Orden: 7 de parquización a tiempo completo y 18 de obra eventual (250 jornales por año cada uno).
import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
P_ = sys.argv[1]; spec, pl, r = cargar(P_); preparar(spec); d = simular(pl, detalle=True); R = d['R']
jm = np.array(d['jm'][:25], float); capP = G['sunk_pers'] * G['jor_anio'] / 12; cap = cap_hundido()
obra = np.array(R['jor_obra'][:25], float) if 'jor_obra' in R else np.zeros(25)
o = dict(plan=P_.split('/')[-1], cap_parq=round(capP), cap_total=round(cap), hired_max=G['hired_max_mes'])
for y in (0, 1, 3, 5, 8, 11, 15, 20):
    t = jm[y]; o[2027 + y] = dict(media=round(float(t.mean())), pico=round(float(t.max())), mes_pico=int(t.argmax()) + 1, min=round(float(t.min())), meses_sobre_parq=int((t > capP).sum()),
                                  meses_sobre_25=int((t > cap).sum()), uso_orden=round(float(np.minimum(t, cap).sum() / (cap * 12)), 2), contratados=round(float(np.maximum(0, t - cap).sum())), obra=round(float(obra[y])))
print(json.dumps(o))
