# A con lechería y quesería adelantadas (10 vacas en 2027) y/o tilapia en 2028, sobre la A de transición. Se repara y se simula entera.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, out, dl, tt = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); save = sys.argv[5] if len(sys.argv) > 5 else None
spec0, pl0, _ = cargar(src); nd = len(pl0['b']['GUR']); preparar(spec0); C17._MEMO.clear()
def sh(v, k):
    n = [0.0] * nd
    for i, x in enumerate(v): n[min(nd - 1, max(0, i + k))] += x
    return n
pl = copy.deepcopy(pl0)
if dl:
    for a in ('VAS', 'VASr', 'VAKr', 'QUE', 'VAB', 'VABr'):
        if a in pl['b']: pl['b'][a] = sh(pl0['b'][a], -dl)
    if pl0['fix'].get('LAC') is not None: pl['fix']['LAC'] = max(0, pl0['fix']['LAC'] - dl)
if tt:
    t0 = min(i for i, x in enumerate(pl0['b']['TIL']) if x > 0); pl['b']['TIL'] = sh(pl0['b']['TIL'], tt - t0)
h = repara_completo(pl); m, dd = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(src=src.split('/')[-1], dl=dl, tt=tt, ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], emp=round(m['emp'], 1), fallas=fa, rep=h[:6])
if save: json.dump(dict(spec=spec0, plan=pl, metr=o), open(save, 'w'), default=float)
print(o, flush=True); open(out, 'a').write(json.dumps(o) + '\n')
