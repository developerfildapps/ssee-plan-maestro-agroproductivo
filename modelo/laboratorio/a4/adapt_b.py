# Política adaptativa de la B: si a fines de 2031 la caja acumulada viene peor que lo planeado, se corre d años el bloque de granjas (cerdos, chorizo, pollos) y sus obras.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, esc, d, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
ESC = dict(central=({}, {}), cana5=({}, dict(p_canap=5.0)), inversion120=(dict(f_inv_p=1.2), {}), cana5_inv120=(dict(f_inv_p=1.2), dict(p_canap=5.0)), precio95=(dict(f_precio=0.95), {}), costos110=(dict(f_costo=1.10), {}))
st, sp = ESC[esc]
spec0, pl0, _ = cargar(src); nd = len(pl0['b']['GUR']); spec = dict(spec0); spec.update(sp); preparar(spec, st); C17._MEMO.clear()
GR = ('CEC', 'CEK', 'CHP', 'CHC', 'POC', 'MAN'); OB = ('SIT', 'CAM', 'MOL2', 'PIL', 'SALA', 'SALm', 'TOS', 'SIT2')
pl = copy.deepcopy(pl0)
if d:
    for a in GR:
        v = [0.0] * nd
        for i, x in enumerate(pl0['b'].get(a, [0] * nd)): v[min(nd - 1, i + d)] += x
        pl['b'][a] = v
    for o in OB:
        y = pl0['fix'].get(o)
        if y is not None and y >= 4: pl['fix'][o] = min(nd - 1, y + d)
    cc = list(pl0['com'].get('cerdas_compradas', []))
    pl['com']['cerdas_compradas'] = [0.0] * d + cc[:len(cc) - d]
h = repara_completo(pl) if d else []
m, dd = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(src=src.split('/')[-1], esc=esc, d=d, ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], fallas=fa, rep=h[:4])
if len(sys.argv) > 5: json.dump(dict(spec=spec0, plan=pl, metr=o), open(sys.argv[5], "w"), default=float)
print(o, flush=True); open(out, 'a').write(json.dumps(o) + '\n')
