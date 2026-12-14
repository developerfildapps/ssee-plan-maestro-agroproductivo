# Iteración 27 (14/12/2026): módulo común del laboratorio. Escenario, evaluación completa con reserva y transferencias,
# movimientos por bloque y búsqueda con objetivo elegible. Mismas reglas que bateria2.sh: calendario real, margen hídrico 1,1,
# propagación desde 2028 (cap [0]), un mes de reserva y política de transferencias P0.
import sys, json, copy, os, math, time
sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19, regla
DF = 1 / 1.1 ** np.arange(1, 26)
BASE_E = dict(cal_real=True, cap=[0], margen_agua=1.1, res=1, nd=19)
BQ = dict(cer=(('CEC', 'CEK', 'CER', 'CEB', 'CEE', 'LEC', 'CHP', 'CHL', 'CHC', 'CHA'), ('SIT', 'CAM', 'MOL2', 'PIL', 'SALA', 'SIT2')),
          cria=(('CEC', 'CEK', 'CER', 'CEB', 'CEE', 'LEC'), ()), chac=(('CHP', 'CHL', 'CHC', 'CHA'), ('SALA',)),
          poc=(('POC', 'POB'), ('SALm',)), mani=(('MAN', 'MNI'), ('TOS',)),
          lech=(('VAS', 'VAK', 'VAB', 'VASr', 'VAKr', 'VABr', 'VAF', 'VAFr', 'QUE'), ('LAC',)), queso=(('QUE',), ('LAC',)),
          til=(('TIL',), ()), pre=(('PRE',), ('PRES',)), gul=(('GUL',), ()), gub=(('GUB',), ()), gur=(('GUR',), ()),
          hue=(('HUE',), ()), fru=(('FRU',), ()), caf=(('CAF',), ('BEN',)), cac=(('CAC',), ()), mie=(('MIE',), ('EXT',)),
          leg=(('LEG',), ()), pla=(('PLA',), ()), maiz=(('MZB', 'MZP', 'MZL'), ()), gap=(('GAP',), ()), arr=(('ARR',), ()))
E = {}
_AG0 = None
def setup(path, e=None, spec_upd=None):
    """Carga el plan y prepara el escenario. e: opciones (cal_real, cap, margen_agua, res, nd, p_canap, st, orden, esp, agua_f, ramp, fy, hcap, desde)."""
    global E
    E = dict(BASE_E); E.update(e or {})
    spec, pl0, _ = cargar(os.path.abspath(path)); spec = dict(spec)
    if E.get('p_canap') is not None: spec['p_canap'] = E['p_canap']
    spec.update(spec_upd or {}); preparar(spec, E.get('st')); C17._MEMO.clear() if hasattr(C17, '_MEMO') else None
    if E.get('cal_real'): G['cal_real'] = True
    G['orden_y'] = list(E['orden']) if E.get('orden') else None      # 14/12: sin arrastre entre corridas del mismo proceso
    G['esp_contr'] = bool(E.get('esp'))
    G['hired_max_mes'] = float(E['hcap']) if E.get('hcap') else 200.0
    global _AG0
    if _AG0 is None: _AG0 = {k: G[k] for k in ('f_seco_pozo', 'f_seco_pozo2', 'f_seco_alb')}   # 14/12: valores nominales, sin acumular entre corridas
    for k in _AG0: G[k] = _AG0[k]
    if E.get('agua_f'):
        G['f_seco_pozo'] *= E['agua_f']; G['f_seco_pozo2'] *= E['agua_f']; G['f_seco_alb'] *= E['agua_f']
    GU = [a for a in ('GUB', 'GUR', 'GUL', 'GUF') if a in A]
    if E.get('ramp'):
        for a in GU: A[a]['ramp'] = list(E['ramp'])
    if E.get('fy'):
        for a in GU: A[a]['out']['cana'] *= E['fy']
    if E.get('fyb'):   # rendimiento por clase: {'GUR': f, 'GUB': f, 'GUL': f}
        for a, f in E['fyb'].items(): A[a]['out']['cana'] *= f
    if E.get('nd'):
        for a in pl0['b']: pl0['b'][a] = list(pl0['b'][a]) + [0.0] * (E['nd'] - len(pl0['b'][a]))
    if E.get('cap') is not None: regla.repara_propagacion = lambda p: []
    bio19.ND = len(pl0['b']['GUR'])
    return spec, pl0
def nd_(pl): return len(pl['b']['GUR'])
def gua_(pl): return [a for a in ('GUB', 'GUR', 'GUL') if a in pl['b']]
def aplica_cap(pl):
    if E.get('cap') is None: return
    nd = nd_(pl); gua = gua_(pl); cap = list(E['cap']) + [None] * nd
    for y in range(nd - 1):
        if cap[y] is None: continue
        tot = sum(sum(pl['b'][a][:y + 1]) for a in gua)
        if tot > cap[y] + 1e-6:
            ex = tot - cap[y]
            for a in gua[::-1]:
                q = min(ex, pl['b'][a][y])
                if q > 0: pl['b'][a][y] -= q; pl['b'][a][y + 1] += q; ex -= q
                if ex <= 1e-9: break
def transf(pl, d, k):
    """Política P0 con reserva de k meses sobre la caja mensual del plan: aportes externos, transferencias anuales y su serie."""
    R = d['R']; ny = 25
    un = np.array(caja_mensual(pl, meses=12 * ny)['unidad'], float)
    rep = np.array(R['reposicion'][:ny], float)
    t0 = next((i for i in range(ny) if rep[i] > 1), None)
    prov = 0.0 if t0 is None else max(float(rep[t0:].mean()), max(float(rep[t0:t0 + j + 1].mean()) for j in range(ny - t0)))
    egr = np.maximum(0.0, -un)
    ese = np.array([(R['costos'][y] + R['mo_contratada'][y] + R['estructura'][y] + R['coord'][y] + R['com_personal'][y]) / 12.0 for y in range(ny)])
    resv = k * np.repeat(ese, 12); acp = np.cumsum(un); mes_min = int(np.argmin(acp))
    bal = 0.0; inj = 0.0; inj_y = np.zeros(ny); T = np.zeros(ny); fondo = 0.0
    for m in range(12 * ny):
        y = m // 12; bal += un[m]
        if bal < resv[m]: inj += resv[m] - bal; inj_y[y] += resv[m] - bal; bal = resv[m]
        if m % 12 == 11:
            if t0 is not None and y >= t0: fondo = max(0.0, fondo + prov - rep[y])
            if m < mes_min: continue
            fut = np.cumsum(un[m + 1:]); minS = float(min(0.0, fut.min())) if len(fut) else 0.0
            hold = max(egr[max(0, m - 11):m + 1].sum() / 6.0, k * ese[y]) + fondo
            t = max(0.0, bal - hold + minS); T[y] = t; bal -= t
    return inj, inj_y, T, float(-min(0.0, acp.min()))
def ev(pl, full=False):
    pl = copy.deepcopy(pl); aplica_cap(pl)
    if E.get('fy') and 'PRE' in pl['b'] and not pl.get('_pre_ok'):
        ps = S.PASO6.get('PRE', 1e-3) or 1e-3; acu = np.cumsum(pl['b']['PRE']); acf = [math.floor(c * E['fy'] / ps + 1e-9) * ps for c in acu]
        pl['b']['PRE'] = [acf[0]] + [acf[i] - acf[i - 1] for i in range(1, len(acf))]; pl['_pre_ok'] = 1
    h = repara_completo(pl, max_it=12); m, d = medir_lab(pl)
    if E.get('margen_agua'):
        hh = repara_agua_seca(pl, np.array(d['R']['agua_dem'][:25]) * E['margen_agua']); h += hh
        if hh: m, d = medir_lab(pl)   # sólo se vuelve a medir si el margen hídrico cambió alguna obra
    fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
    R = d['R']; reg = slice(15, 25)
    hp = float(np.max(np.array(R['h_pico'][:25])))
    if E.get('hcap') and hp > E['hcap'] + 1e-6: fa = fa + ['contratacion']
    inj, inj_y, T, ext0 = transf(pl, d, E.get('res', 1))
    g = np.array(R['gasto_com'][:25], float); evi = np.array(R['evitado'][:25], float)
    pos = [y for y in range(25) if T[y] > 1.0]
    o = dict(ext=round(inj), ext0=round(ext0), e20=round(m['e20']), e25=round(m['e25']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 4),
             sost=m['sost60'], fallas=fa, treg=round(float(T[reg].mean())), vaT=round(float((T * DF).sum())), vainj=round(float((inj_y * DF).sum())), vaev=round(float((evi * DF).sum())),
             prim=2027 + pos[0] if pos else None, prims=next((2027 + y for y in range(25) if all(T[k] > 1.0 for k in range(y, 25))), None),
             cobT=round(float(((T + evi) / g)[reg].mean()), 4), cobM=round(float((T / g)[reg].mean()), 4),
             s60T=next((2027 + y for y in range(25) if all((T[k] + evi[k]) / g[k] >= 0.6 for k in range(y, 25))), None),
             s60M=next((2027 + y for y in range(25) if all(T[k] / g[k] >= 0.6 for k in range(y, 25))), None),
             ind=round(float(np.mean(np.array(R['jor_esp'])[reg])) / 250, 1),
             emp_prod=round(float(np.mean(R['jor_contratados'][reg] - R['com_fte'][reg] * 250)) / 250, 1), emp_com=round(float(np.mean(R['com_fte'][reg])), 1),
             hpico=round(hp), caja7=round(float(np.sum(R['caja_unidad'][:7]))), invpv=round(float((np.array(R['inversion'][:25]) * DF).sum())),
             agua=round(float(np.max(np.array(R['agua_dem'][:25])))), jor=round(float(np.mean(R['jornales'][reg]))), maizc=round(float(np.mean(np.array(R['maiz_comp'][:25])[reg]))))
    if full: return pl, o, d, T, inj_y
    return pl, o
def sh(v, k):
    n = [0.0] * len(v)
    for i, x in enumerate(v): n[min(len(v) - 1, max(0, i + k))] += x
    return n
def mueve(pl, mv):
    """mv = (bloque, 'sh'|'sc'|'rm', valor). Respeta E['desde']: los años ya ejecutados no se tocan."""
    k, t, v = mv; pl = copy.deepcopy(pl); nd = nd_(pl); YD = int(E.get('desde', 0))
    def shd(x, s): return list(x[:YD]) + sh(list(x[YD:]), s) if YD else sh(x, s)
    if k == 'loc':
        pl['com']['locales'] = {l: (min(nd - 1, max(YD, y + v)) if y >= YD else y) for l, y in pl['com']['locales'].items()}; return pl
    if k == 'pl':   # pollos con su local de Jipijapa y las obras compartidas que necesitan (sitio, camino, balanceado, pruebas)
        for a in ('POC', 'POB'):
            if a in pl['b']: pl['b'][a] = shd(pl['b'][a], v)
        if pl['fix'].get('SALm') is not None and pl['fix']['SALm'] >= YD: pl['fix']['SALm'] = min(nd - 1, max(YD, pl['fix']['SALm'] + v))
        y1 = next((i for i, x in enumerate(pl['b']['POC']) if x > 1e-9), None)
        if y1 is not None:
            for o_ in ('SIT', 'CAM', 'MOL2', 'PIL'):
                if pl['fix'].get(o_) is None or pl['fix'][o_] > y1: pl['fix'][o_] = y1
        lo = dict(pl['com']['locales'])
        if 'JIP' in lo and lo['JIP'] >= YD: lo['JIP'] = min(nd - 1, max(YD, lo['JIP'] + v))
        pl['com']['locales'] = lo; return pl
    if k == 'L1':   # un local: t = nombre, v = corrimiento en años o 'rm'
        lo = dict(pl['com']['locales'])
        if t in lo and lo[t] >= YD:
            if v == 'rm': lo.pop(t)
            else: lo[t] = min(nd - 1, max(YD, lo[t] + v))
        pl['com']['locales'] = lo; return pl
    if k == 'sw':   # reasigna q ha de una actividad a otra de la misma clase de tierra desde el primer año de la primera; t = 'DE>A'
        de, a = t.split('>'); b = pl['b']
        if de not in b or a not in b: return pl
        y1 = next((i for i, x in enumerate(b[de]) if x > 1e-9 and i >= YD), None)
        if y1 is None: return pl
        tot0 = sum(b[de]); q = min(v, b[de][y1]); b[de][y1] -= q; b[a][y1] += q
        if de == 'MNI' and 'MAN' in b and tot0 > 0:   # el tostado acompaña al maní en cáscara disponible
            ps = S.PASO6.get('MAN', 1e-3) or 1e-3; f = (tot0 - q) / tot0
            b['MAN'] = [x if i < YD else math.floor(x * f / ps + 1e-9) * ps for i, x in enumerate(b['MAN'])]
        return pl
    acts, obras = BQ[k]
    if t == 'rm':
        for a in acts:
            if a in pl['b']: pl['b'][a] = [x if i < YD else 0.0 for i, x in enumerate(pl['b'][a])]
        for o_ in obras:
            req = [a for a in FIX.get(o_, {}).get('req', []) if a in pl['b'] and sum(pl['b'][a]) > 1e-9]
            if not req and pl['fix'].get(o_) is not None and pl['fix'][o_] >= YD: pl['fix'][o_] = None
        if k in ('cer', 'cria'): pl['com']['cerdas_compradas'] = [0.0] * len(pl['com'].get('cerdas_compradas') or [])
        return pl
    if t == 'sh':
        for a in acts:
            if a in pl['b']: pl['b'][a] = shd(pl['b'][a], v)
        for o_ in obras:
            if pl['fix'].get(o_) is not None and pl['fix'][o_] >= YD: pl['fix'][o_] = min(nd - 1, max(YD, pl['fix'][o_] + v))
        if k in ('cer', 'cria'):
            cc = list(pl['com'].get('cerdas_compradas') or []); cc = cc + [0.0] * (nd - len(cc)); pl['com']['cerdas_compradas'] = shd(cc, v)[:len(cc)]
    else:
        for a in acts:
            if a in pl['b']:
                ps = S.PASO6.get(a, 1e-3) or 1e-3; pl['b'][a] = [x if i < YD else math.floor(x * v / ps + 1e-9) * ps for i, x in enumerate(pl['b'][a])]
    return pl
def score(o, tope, obj='e20'):
    if o['fallas']: return (-2, -len(o['fallas']), -o['ext'])
    if o['ext'] > tope: return (-1, -o['ext'], 0)
    return (1, 1 if o['sost'] else 0, o[obj])
def busca(pl0, tope, MV, maxi=8, obj='e20', log=None, ratio=False):
    """Ascenso por bloques. Dentro del tope maximiza obj; fuera del tope, con ratio=True elige el movimiento que menos obj pierde por dólar ahorrado
    y sin ratio el que más acerca al tope."""
    cur_raw = copy.deepcopy(pl0); _, cur = ev(cur_raw); hist = [dict(paso=0, mv=None, **cur)]; t0 = time.time()
    if log: print(0, cur, flush=True)
    for it in range(1, maxi + 1):
        best = None
        fuera = cur['ext'] > tope or cur['fallas']
        for mv in MV:
            try: cand = mueve(cur_raw, mv); p2, o = ev(cand)
            except Exception as ex: continue
            if ratio and fuera:
                if o['fallas'] or o['ext'] >= cur['ext']: continue
                rz = (cur[obj] - o[obj]) / (cur['ext'] - o['ext'])
                if best is None or rz < best[3]: best = (mv, cand, o, rz)
            elif best is None or score(o, tope, obj) > score(best[2], tope, obj): best = (mv, cand, o, None)
        if best is None: break
        if not (ratio and fuera) and score(best[2], tope, obj) <= score(cur, tope, obj): break
        cur_raw, cur = best[1], best[2]; hist.append(dict(paso=it, mv=best[0], **cur))
        if log: print(it, best[0], cur, round(time.time() - t0), flush=True)
    return cur_raw, cur, hist
def guarda(path, spec, pl, o, hist=None):
    json.dump(dict(spec=spec, plan=pl, metr=o, esc=E, hist=hist or []), open(path, 'w'), default=float)

def unicos(pl, MV, cur):
    """Evalúa cada movimiento simple: devuelve [(mv, cand, o)] sin fallas."""
    res = []
    for mv in MV:
        try: cand = mueve(pl, mv); _, o = ev(cand)
        except Exception: continue
        if os.environ.get('LOGMV'):
            open(os.environ['LOGMV'], 'a').write(json.dumps(dict(base=dict(ext=cur['ext'], e20=cur['e20'], cob=cur['cob']), mv=mv, ext=o['ext'], e20=o['e20'], cob=o['cob'], vaT=o['vaT'], fallas=o['fallas'][:2]), default=str) + '\n')
        if not o['fallas'] or (os.environ.get('HCAPX') and set(o['fallas']) <= {'contratacion'}): res.append((mv, cand, o))
    return res
def busca2(pl0, tope, MV, maxi=8, obj='e20', log=None, k=4, piso=None):
    """Intercambio marginal: cada vuelta prueba los movimientos simples y, si ninguno mejora dentro del tope, combina los k que liberan
    efectivo con menor pérdida de obj por dólar con los k que más obj suman por dólar. piso: dict de mínimos (p. ej. {'cob': 0.5})."""
    cur_raw = copy.deepcopy(pl0); _, cur = ev(cur_raw); hist = [dict(paso=0, mv=None, **cur)]; t0 = time.time()
    ok = lambda o: (not o['fallas']) and o['ext'] <= tope and all(o[q] >= v for q, v in (piso or {}).items())
    if log: print(0, cur, flush=True)
    for it in range(1, maxi + 1):
        U = unicos(cur_raw, MV, cur)
        mej = [t for t in U if ok(t[2]) and t[2][obj] > cur[obj] + 1]
        if cur['fallas'] and set(cur['fallas']) <= {'contratacion'}:   # pico de contratación sobre la capacidad del escenario: el que menos obj pierde por jornal de pico evitado
            lib = [t for t in U if t[2]['hpico'] < cur['hpico'] - 5 and t[2]['ext'] <= max(tope, cur['ext'])]
            if not lib: break
            best = min(lib, key=lambda t: (cur[obj] - t[2][obj]) / (cur['hpico'] - t[2]['hpico']))
            cur_raw, cur = best[1], best[2]; hist.append(dict(paso=it, mv=best[0], **cur))
            if log: print(it, 'pico', best[0], cur, round(time.time() - t0), flush=True)
            continue
        U = [t for t in U if not t[2]['fallas']] if not cur['fallas'] else U
        if not ok(cur):   # fuera del tope o del piso: el que menos obj pierde por dólar ahorrado
            gap = max(1.0, cur['ext'] - tope)
            lib = [t for t in U if t[2]['ext'] < cur['ext'] - min(1000.0, gap)]
            if not lib: break
            best = min(lib, key=lambda t: (cur[obj] - t[2][obj]) / (cur['ext'] - t[2]['ext']))
            cur_raw, cur = best[1], best[2]; hist.append(dict(paso=it, mv=best[0], **cur))
            if log: print(it, 'libera', best[0], cur, round(time.time() - t0), flush=True)
            continue
        if mej:
            best = max(mej, key=lambda t: t[2][obj])
        else:
            lib = sorted([t for t in U if t[2]['ext'] < cur['ext'] - 1], key=lambda t: (cur[obj] - t[2][obj]) / (cur['ext'] - t[2]['ext']))[:k]
            usa = sorted([t for t in U if t[2][obj] > cur[obj] + 1], key=lambda t: -(t[2][obj] - cur[obj]) / max(1.0, t[2]['ext'] - cur['ext']))[:k]
            best = None
            for a in lib:
                for b in usa:
                    if a[0][0] == b[0][0] and a[0][1] == b[0][1]: continue
                    try: cand = mueve(a[1], b[0]); _, o = ev(cand)
                    except Exception: continue
                    if ok(o) and o[obj] > cur[obj] + 1 and (best is None or o[obj] > best[2][obj]): best = ((a[0], b[0]), cand, o)
            if best is None: break
        cur_raw, cur = best[1], best[2]; hist.append(dict(paso=it, mv=best[0], **cur))
        if log: print(it, best[0], cur, round(time.time() - t0), flush=True)
    return cur_raw, cur, hist
