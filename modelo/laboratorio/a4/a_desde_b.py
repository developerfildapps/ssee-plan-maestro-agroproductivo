# A derivada de la mejor B: misma estructura, con el bloque de granjas corrido d años, la tilapia corrida t años y, opcionalmente, sin la segunda tanda de 10 vacas.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, out = sys.argv[1], sys.argv[2]; d, t, vk = int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]); save = sys.argv[6] if len(sys.argv) > 6 else None
spec0, pl0, _ = cargar(src); nd = len(pl0['b']['GUR']); spec = dict(spec0); spec['tope'] = 100000; preparar(spec); C17._MEMO.clear()
GR = ('CEC', 'CEK', 'CHP', 'CHC', 'POC', 'MAN'); OB = ('SIT', 'CAM', 'MOL2', 'PIL', 'SALA', 'SALm', 'TOS', 'SIT2')
def sh(v, k):
    n = [0.0] * nd
    for i, x in enumerate(v): n[min(nd - 1, i + k)] += x
    return n
pl = copy.deepcopy(pl0)
for a in GR: pl['b'][a] = sh(pl0['b'].get(a, [0] * nd), d)
for o in OB:
    y = pl0['fix'].get(o)
    if y is not None and y >= 4: pl['fix'][o] = min(nd - 1, y + d)
cc = list(pl0['com'].get('cerdas_compradas', [])); pl['com']['cerdas_compradas'] = [0.0] * d + cc[:len(cc) - d]
pl['b']['TIL'] = sh(pl0['b']['TIL'], t)
if not vk: pl['b']['VAK'] = [0.0] * nd
h = repara_completo(pl); m, dd = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(d=d, t=t, vk=vk, ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], emp=round(m['emp'], 1), fallas=fa, rep=h[:4])
if save: json.dump(dict(spec=spec, plan=pl, metr=o), open(save, 'w'), default=float)
print(o, flush=True); open(out, 'a').write(json.dumps(o) + '\n')
