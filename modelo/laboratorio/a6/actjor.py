# Quita una actividad por vez (desde el año indicado) y mide el cambio de VAN económico, aporte y jornales. Uso: actjor.py plan salida
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
f = sys.argv[1]; out = sys.argv[2]; spec, pl0, r = cargar(f); preparar(spec); G['cal_real'] = True; nd = len(pl0['b']['GUR']); bio19.ND = nd
m0, d0 = medir_lab(pl0); R0 = d0['R']; reg = slice(15, 25)
J0 = float(np.mean(R0['jornales'][reg]))
for a in sorted(pl0['b']):
    if a in ('GUR', 'GUB', 'GUL', 'PRE', 'VASr', 'VAS', 'VAK', 'VAB', 'CEK', 'CEC', 'POC', 'QUE', 'TIL', 'CHP', 'MAN') or sum(pl0['b'][a]) <= 1e-9: continue
    pl = copy.deepcopy(pl0); pl['b'][a] = [0.0] * len(pl['b'][a])
    h = repara_completo(pl, max_it=12); m, d = medir_lab(pl); R = d['R']
    fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra'])
    dj = J0 - float(np.mean(R['jornales'][reg]))
    o = dict(plan=f.split('/')[-1], act=a, ha=round(sum(pl0['b'][a]), 2), de20=round(m['e20'] - m0['e20']), dap=round(m['aporte'] - m0['aporte']), dext=round(m['ext'] - m0['ext']), djor_anio=round(dj), fallas=fa[:2])
    print(json.dumps(o), flush=True); open(out, 'a').write(json.dumps(o) + '\n')
