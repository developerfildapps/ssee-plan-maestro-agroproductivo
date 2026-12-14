# Búsqueda dirigida por bloques sobre un plan, con escenario biológico de guadúa. Uso: busca.py plan.json 'esc_json' tope salida_prefijo [max_iter]
# Movimientos: correr bloques (cer, poc, lech, til, loc, pre) ±1 año; escalar bloques (poc, cer, lech) 0,75/1,25; guadúa de ladera 0 o 50 %.
# Objetivo: factible (efectivo ≤ tope, sin fallas) → 60 % sostenido → VAN económico a USD 20.
import sys, json, copy, os, math, time; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19, regla
src = os.path.abspath(sys.argv[1]); E = json.loads(sys.argv[2]); tope = float(sys.argv[3]); pref = sys.argv[4]; MAXI = int(sys.argv[5]) if len(sys.argv) > 5 else 8
spec, pl0, _ = cargar(src); spec = dict(spec)
if E.get('p_canap') is not None: spec['p_canap'] = E['p_canap']
spec.update(E.get('spec', {})); preparar(spec, E.get('st'))
if E.get('cal_real'): G['cal_real'] = True
if E.get('orden'): G['orden_y'] = list(E['orden'])
if E.get('esp'): G['esp_contr'] = True
if E.get('agua_f'):
    G['f_seco_pozo'] *= E['agua_f']; G['f_seco_pozo2'] *= E['agua_f']; G['f_seco_alb'] *= E['agua_f']
GU = [a for a in ('GUB', 'GUR', 'GUL', 'GUF') if a in A]
if E.get('ramp'):
    for a in GU: A[a]['ramp'] = list(E['ramp'])
if E.get('fy'):
    for a in GU: A[a]['out']['cana'] *= E['fy']
if E.get('nd'):
    for a in pl0['b']: pl0['b'][a] = list(pl0['b'][a]) + [0.0] * (E['nd'] - len(pl0['b'][a]))
nd = len(pl0['b']['GUR']); gua = [a for a in ('GUB', 'GUR', 'GUL') if a in pl0['b']]
if E.get('cap'): regla.repara_propagacion = lambda p: []
BQ = dict(cer=(('CEC', 'CHP', 'CHL', 'CHC', 'CEK', 'LEC'), ('SIT', 'CAM', 'MOL2', 'PIL', 'SALA', 'SIT2')), poc=(('POC', 'MAN'), ('SALm', 'TOS')),
          lech=(('VAS', 'VAK', 'VAB', 'QUE'), ('LAC',)), til=(('TIL',), ()), pre=(('PRE',), ('PRES',)))
def sh(v, k):
    n = [0.0] * len(v)
    for i, x in enumerate(v): n[min(len(v) - 1, max(0, i + k))] += x
    return n
def aplica_cap(pl):
    if not E.get('cap'): return
    cap = list(E['cap']) + [None] * nd
    for y in range(nd - 1):
        if cap[y] is None: continue
        tot = sum(sum(pl['b'][a][:y + 1]) for a in gua)
        if tot > cap[y] + 1e-6:
            ex = tot - cap[y]
            for a in gua[::-1]:
                q = min(ex, pl['b'][a][y])
                if q > 0: pl['b'][a][y] -= q; pl['b'][a][y + 1] += q; ex -= q
                if ex <= 1e-9: break
YD = int(E.get('desde', 0))   # política adaptativa: los años anteriores a YD ya están ejecutados y no se tocan
def shd(v, k):
    return list(v[:YD]) + sh(list(v[YD:]), k) if YD else sh(v, k)
def mueve(pl, mv):
    k, t, v = mv; pl = copy.deepcopy(pl)
    if YD:
        if k == 'loc':
            pl['com']['locales'] = {l: (min(nd - 1, max(YD, y + v)) if y >= YD else y) for l, y in pl['com']['locales'].items()}; return pl
        if k == 'gul':
            pl['b']['GUL'] = [x * (v if i >= YD else 1.0) for i, x in enumerate(pl['b']['GUL'])]; return pl
        acts, obras = BQ[k]
        if t == 'sh':
            for a in acts:
                if a in pl['b']: pl['b'][a] = shd(pl['b'][a], v)
            for o in obras:
                if pl['fix'].get(o) is not None and pl['fix'][o] >= YD: pl['fix'][o] = min(nd - 1, max(YD, pl['fix'][o] + v))
            if k == 'cer':
                cc = list(pl['com'].get('cerdas_compradas') or []); cc = cc + [0.0] * (nd - len(cc)); pl['com']['cerdas_compradas'] = shd(cc, v)[:len(cc)]
        else:
            for a in acts:
                if a in pl['b']:
                    ps = S.PASO6.get(a, 1e-3) or 1e-3; pl['b'][a] = [x if i < YD else math.floor(x * v / ps + 1e-9) * ps for i, x in enumerate(pl['b'][a])]
        return pl
    if k == 'loc':
        pl['com']['locales'] = {l: min(nd - 1, max(0, y + v)) for l, y in pl['com']['locales'].items()}; return pl
    if k == 'gul':
        pl['b']['GUL'] = [x * v for x in pl['b']['GUL']]; return pl
    acts, obras = BQ[k]
    if t == 'sh':
        for a in acts:
            if a in pl['b']: pl['b'][a] = sh(pl['b'][a], v)
        for o in obras:
            if pl['fix'].get(o) is not None: pl['fix'][o] = min(nd - 1, max(0, pl['fix'][o] + v))
        if k == 'cer':
            cc = list(pl['com'].get('cerdas_compradas') or []); pl['com']['cerdas_compradas'] = sh(cc + [0.0] * (nd - len(cc)), v)[:len(cc)]
    else:
        for a in acts:
            if a in pl['b']:
                ps = S.PASO6.get(a, 1e-3) or 1e-3; pl['b'][a] = [math.floor(x * v / ps + 1e-9) * ps for x in pl['b'][a]]
    return pl
def evalua(pl):
    pl = copy.deepcopy(pl); aplica_cap(pl)
    if E.get('fy') and 'PRE' in pl['b'] and not pl.get('_pre_ok'):
        ps = S.PASO6.get('PRE', 1e-3) or 1e-3; acu = np.cumsum(pl['b']['PRE']); acf = [math.floor(c * E['fy'] / ps + 1e-9) * ps for c in acu]; pl['b']['PRE'] = [acf[0]] + [acf[i] - acf[i - 1] for i in range(1, len(acf))]; pl['_pre_ok'] = 1
    h = repara_completo(pl, max_it=12); m, d = medir_lab(pl); bio19.ND = nd
    if E.get('margen_agua'):
        h += repara_agua_seca(pl, np.array(d['R']['agua_dem'][:25]) * E['margen_agua']); m, d = medir_lab(pl)
    fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
    if E.get('res'):
        sys.path.insert(0, '/home/claude/lab/a6'); import pol
        m['ext'] = pol.iny_res(pl, d, E['res'], S, G, caja_mensual)
    o = dict(ext=round(m['ext']), e20=round(m['e20']), e25=round(m.get('e25', 0)), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 4), sost=m['sost60'], fallas=fa)
    return pl, o
def score(o):
    if o['fallas']: return (-2, -len(o['fallas']), -o['ext'])
    if o['ext'] > tope: return (-1, o['e20'] - 2.0 * (o['ext'] - tope), 0)   # fuera del tope: VAN económico menos dos veces el exceso
    return (1, 1 if o['sost'] else 0, o['e20'])
MV = [(k, 'sh', s) for k in ('cer', 'poc', 'lech', 'til', 'pre') for s in (-1, 1)] + [('loc', 'sh', 1), ('loc', 'sh', -1)] + \
     [(k, 'sc', f) for k in ('poc', 'cer', 'lech') for f in (0.75, 1.25)] + [('gul', 'sc', 0.0), ('gul', 'sc', 0.5), ('pre', 'sc', 0.75), ('poc', 'sc', 0.5)]
if E.get('solo_sh'): MV = [mv for mv in MV if mv[1] == 'sh' or (mv[1] == 'sc' and mv[2] >= 1)]
if E.get('ratio'): MV = MV + [(k, 'sc', 0.9) for k in ('cer', 'poc', 'lech')]   # las 2 ha de tilapia están decididas: no se escalan
def razon(cur, o):
    # fuera del tope: el movimiento que menos VAN económico cuesta por dólar de efectivo ahorrado (sin fallas)
    if o['fallas']: return None
    dx = cur['ext'] - o['ext']
    if dx <= 0: return None
    return (cur['e20'] - o['e20']) / dx
base = copy.deepcopy(pl0); cur_pl, cur = evalua(base); hist = [dict(paso=0, mv=None, **cur)]; print(0, cur, flush=True)
cur_raw = base; t0 = time.time()
for it in range(1, MAXI + 1):
    best = None
    if E.get('ratio') and (cur['ext'] > tope or cur['fallas']):
        for mv in MV:
            cand = mueve(cur_raw, mv); p2, o = evalua(cand); rz = razon(cur, o)
            if rz is not None and (best is None or rz < best[3]): best = (mv, cand, o, rz)
        if best is None: break
        cur_raw, cur = best[1], best[2]; hist.append(dict(paso=it, mv=best[0], razon=round(best[3], 3), **cur)); print(it, best[0], 'razon', round(best[3], 3), cur, round(time.time() - t0), flush=True)
        continue
    for mv in MV:
        cand = mueve(cur_raw, mv); p2, o = evalua(cand)
        if best is None or score(o) > score(best[2]): best = (mv, cand, o)
    if score(best[2]) <= score(cur): break
    cur_raw, cur = best[1], best[2]; hist.append(dict(paso=it, mv=best[0], **cur)); print(it, best[0], cur, round(time.time() - t0), flush=True)
pf, of = evalua(cur_raw)
json.dump(dict(spec=spec, plan=pf, metr=of, esc=E, hist=hist), open(pref + '.json', 'w'), default=float)
open(pref + '.jsonl', 'a').write(json.dumps(dict(esc=E, final=of, hist=hist), default=str) + '\n')
