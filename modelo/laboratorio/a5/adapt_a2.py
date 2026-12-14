# Política adaptativa de la A sobre un escenario: el plan 2027-2033 es fijo; en diciembre de 2033 (antes del bloque de cerdos) y de 2034 (antes de
# la lechería) se elige el corrimiento con lo observado hasta ese momento. Uso: adapt_a.py plan escenario dcer dlech salida.jsonl [guardar.json]
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src, esc, dc, dl, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; save = sys.argv[6] if len(sys.argv) > 6 and sys.argv[6] != '-' else None
OPC = sys.argv[7:]
ESC = dict(central=({}, {}), cana5=({}, dict(p_canap=5.0)), inversion120=(dict(f_inv_p=1.2), {}), costos110=(dict(f_costo=1.10), {}), precio95=(dict(f_precio=0.95), {}),
           cana5_inv120=(dict(f_inv_p=1.2), dict(p_canap=5.0)), vol6=({}, {}), demora_cana=({}, {}), sin_comprador=(dict(cana=False), {}))
VOL = float(esc[3:]) if esc.startswith('vol') else None
if VOL: ESC[esc] = ({}, {})
st, sp = ESC[esc]; spec0, pl0, _ = cargar(src); spec = dict(spec0); spec.update(sp); preparar(spec, st); C17._MEMO.clear(); nd = len(pl0['b']['GUR'])
if VOL: C17.P['cap_ori'] = dict(C17.P['cap_ori'], canap=VOL * 1000.0); C17._MEMO.clear()
def sh(v, k):
    n = [0.0] * nd
    for i, x in enumerate(v): n[min(nd - 1, max(0, i + k))] += x
    return n
pl = copy.deepcopy(pl0)
if esc == 'demora_cana':   # la venta de caña arranca dos años después: la planta se corre dos años
    pl['b']['PRE'] = sh(pl0['b']['PRE'], 2)
    if pl['fix'].get('PRES') is not None: pl['fix']['PRES'] = pl0['fix']['PRES'] + 2
if VOL:          # con un comprador de menor volumen la planta se dimensiona a ese volumen
    tot = 0.0; nv = []
    for x in pl0['b']['PRE']: t = min(x, max(0.0, VOL - tot)); nv.append(t); tot += t
    pl['b']['PRE'] = nv
if esc == 'sin_comprador':
    for a in ('GUL', 'GUB', 'GUF', 'PRE'):
        if a in pl['b']: pl['b'][a] = [0.0] * nd
    pl['fix']['PRES'] = None
if dc:
    for a in ('CEC', 'CHP', 'CHC'): pl['b'][a] = sh(pl['b'][a], dc)
    cc = list(pl['com'].get('cerdas_compradas') or []); pl['com']['cerdas_compradas'] = sh(cc + [0.0] * (nd - len(cc)), dc)[:len(cc)]
    for o in ('SIT', 'CAM', 'MOL2', 'PIL', 'SALA'):
        if pl['fix'].get(o) is not None and pl['fix'][o] >= 7: pl['fix'][o] = min(nd - 1, pl['fix'][o] + dc)
if dl:
    for a in ('VAS', 'QUE'): pl['b'][a] = sh(pl['b'][a], dl)
    if pl['fix'].get('LAC') is not None and pl['fix']['LAC'] >= 7: pl['fix']['LAC'] = min(nd - 1, pl['fix']['LAC'] + dl)
for op in OPC:
    if op == 'sin_cek': pl['b']['CEK'] = [0.0] * nd; pl['fix']['SIT2'] = None
    if op.startswith('til'): pl['b']['TIL'] = sh(pl['b']['TIL'], int(op[3:]))
    if op.startswith('poc'):
        f_ = float(op[3:]); pl['b']['POC'] = [round(x * f_) for x in pl['b']['POC']]
h = repara_completo(pl); m, d = medir_lab(pl); bio19.ND = nd
fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
o = dict(plan=src.split('/')[-1], esc=esc, dc=dc, dl=dl, opc=OPC, ext=round(m['ext']), e20=round(m['e20']), e25=round(m.get('e25', 0)), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], fallas=fa, rep=h[:4])
if save: json.dump(dict(spec=spec, plan=pl, metr=o), open(save, 'w'), default=float)
print(o, flush=True); open(out, 'a').write(json.dumps(o) + '\n')
