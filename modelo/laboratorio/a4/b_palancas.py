# Palancas de caja de la B: cada variante se repara y se simula entera.
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
src = sys.argv[1]; r0 = json.load(open(src)); spec = r0['spec']; nd = len(r0['plan']['b']['GUR'])
def sh(v, k):
    nv = [0.0] * nd
    for i, x in enumerate(v): nv[min(max(i + k, 0), nd - 1)] += x
    return nv
V = {
 'base': lambda p: None,
 'vacas_10': lambda p: p['b'].__setitem__('VAK', [0.0] * nd),
 'vacas_2a_tanda_2029': lambda p: p['b'].__setitem__('VAK', sh(p['b']['VAK'], 2)),
 'vacas_2a_tanda_2031': lambda p: p['b'].__setitem__('VAK', sh(p['b']['VAK'], 4)),
 'tilapia_2034': lambda p: p['b'].__setitem__('TIL', sh(p['b']['TIL'], 2)),
 'chorizo_80': lambda p: p['b'].__setitem__('CHP', [x * 0.8 for x in p['b']['CHP']]),
 'cerdos_inicio_60': lambda p: p['b'].__setitem__('CEC', [x * (0.6 if i == 0 else 1.0) for i, x in enumerate(p['b']['CEC'])] if False else [p['b']['CEC'][0] * 0.6] + [p['b']['CEC'][1] + p['b']['CEC'][0] * 0.4] + p['b']['CEC'][2:]),
 'queso_inicio_50': lambda p: p['b'].__setitem__('QUE', [p['b']['QUE'][0] * 0.5, p['b']['QUE'][1] + p['b']['QUE'][0] * 0.5] + p['b']['QUE'][2:]),
 'instituciones_15_dias': 'c17',
}
out = {}
for k, f in V.items():
    preparar(spec); C17._MEMO.clear(); pl = copy.deepcopy(r0['plan'])
    if f == 'c17': C17.P['dias'] = dict(C17.P['dias'], INS=15); C17._MEMO.clear()
    else: f(pl)
    h = repara_completo(pl); m, d = medir_lab(pl); bio19.ND = nd
    fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
    out[k] = dict(ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], fallas=fa, rep=h[:5])
    print(k, out[k], flush=True)
    json.dump(dict(spec=spec, plan=pl, metr=out[k]), open('/home/claude/lab/cand/Bp_%s.json' % k, 'w'), default=float)
json.dump(out, open('/home/claude/lab/a4/b_palancas.json', 'w'), indent=0)
