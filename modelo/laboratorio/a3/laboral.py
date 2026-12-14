# Auditoría de la prueba laboral: jornales por año con el trabajo de la Orden completo y reducido 30 %.
import sys, json; sys.path.insert(0, '/home/claude/lab')
from motor import *
cand = sys.argv[1]; fr = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
spec, pl, r = cargar(cand); preparar(spec)
G['sunk_frac'] = fr; G['obra_frac'] = fr
m, d = medir_lab(pl); R = d['R']; jm = d['jm']
cap = cap_hundido(); capp = G['sunk_pers']*G['sunk_frac']*G['jor_anio']/12
out = []
for y in range(25):
    tot = jm[y]; s = np.minimum(tot, cap); h = tot - s
    out.append(dict(anio=2027+y, disp=round(cap*12), usado_orden=round(float(s.sum())), obra=round(float(R['jor_obra'][y])),
                    prod_total=round(float(tot.sum())), sobrante=round(float((cap - s).sum())), mes_pico=round(float(tot.max())), contr_prod=round(float(h.sum())),
                    contr_com=round(float(R['com_fte'][y]*250)), costo_contr=round(float(R['mo_contratada'][y])), aporte=round(float(R['aporte'][y]))))
json.dump(dict(m={k: v for k, v in m.items() if k not in ('neg','tierra','falta_inst','reglas')}, anual=out), open('/home/claude/lab/a3/laboral_%s.json' % fr, 'w'), indent=0, default=float)
print('cap_mes', round(cap,1), 'ext', round(m['ext']), 'e20', round(m['e20']), 'e25', round(m['e25']), 'aporte', round(m['aporte']), 'cob', round(m['cob'],3), 'sost', m['sost60'], 'emp', round(m['emp'],1), 'contrat_ok', m['contrat_ok'])
for o in out: print(o)
