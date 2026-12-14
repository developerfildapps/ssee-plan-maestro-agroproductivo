# B22a0 con pollos y/o cerdos escalados, en un escenario dado. Se repara y se simula entera.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, esc, fp, fc, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
ESC = dict(central=({}, {}), precio95=(dict(f_precio=0.95), {}), costos110=(dict(f_costo=1.10), {}))
st, sp = ESC[esc]; spec0, pl0, _ = cargar(src); nd = len(pl0['b']['GUR']); spec = dict(spec0); spec.update(sp); preparar(spec, st); C17._MEMO.clear()
pl = copy.deepcopy(pl0)
pl['b']['POC'] = [x * fp for x in pl0['b']['POC']]
for a in ('CEC', 'CHP', 'CHC'): pl['b'][a] = [x * fc for x in pl0['b'].get(a, [0] * nd)]
h = repara_completo(pl); m, d = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(esc=esc, fp=fp, fc=fc, ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], fallas=fa, rep=h[:4])
print(o, flush=True); open(out, 'a').write(json.dumps(o) + '\n')
