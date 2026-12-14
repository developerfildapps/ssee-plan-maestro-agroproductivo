# -*- coding: utf-8 -*-
"""Búsqueda por ascenso con movimientos integrados (escala de actividad, escala de cadena, calendario) evaluados por simulación completa.
Objetivo: VAN económico con el jornal de la Orden a USD 25 (25 años, 10 %). Factibilidad: balances físicos sin faltantes, agua, tope de
efectivo externo de la caja mensual, reglas biológicas de vacas y cerdas, pisos aprobados, tilapia 2 ha y 60 % sostenido desde 2037.
Uso: python3 busca.py <corrida_base.json> <salida_prefijo> <rondas> [plan_inicial.json]"""
import sys, json, os, copy, time
from multiprocessing import Pool
sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
BASE, OUTP, RONDAS = sys.argv[1], sys.argv[2], int(sys.argv[3]); INI = sys.argv[4] if len(sys.argv) > 4 else None
FAC = float(os.environ.get('FAC', '0.15'))
CADENAS = dict(cana=('GUR', 'GUL', 'GUB', 'PRE'), cerdo=('CEK', 'CEC', 'LEC', 'CHP', 'CHL', 'CHC'), leche=('VAB', 'VAS', 'VAK', 'VABr', 'VAKr', 'VASr', 'QUE'),
               maiz=('MZP', 'MZB'), mani=('MNI', 'MAN'))
FIJAS = ('TIL',)
def TOPES_ESC():
    # versión 19: la venta de caña preservada no tiene comprador confirmado; no se deja crecer por encima de la escala de la propuesta base
    return json.loads(os.environ.get('TOPES', '{}'))
def _init():
    global M, SPEC, bio
    import motor as M
    import bio19 as bio
    SPEC = json.load(open(BASE))['spec']; M.preparar(SPEC)
    M.G.update(json.loads(os.environ.get('G_OVR', '{}'))); M.C17.P.update(json.loads(os.environ.get('C17_OVR', '{}'))); M.C17._MEMO.clear()
    if os.environ.get('TOPE_X'): SPEC['tope'] = float(os.environ['TOPE_X'])
CLASES = {}
def _clases():
    global CLASES
    import motor as M_
    for a in M_.S.AK:
        c, ha = M_.A[a]['land']
        if c and ha > 0: CLASES.setdefault(c, []).append((a, ha))
def _repara_inst(pl):
    nd = len(next(iter(pl['b'].values())))
    for k, F_ in M.FIX.items():
        req = [a for a in F_.get('req', []) if a in pl['b']]
        y1 = next((y for y in range(nd) if any(sum(pl['b'][a][:y+1]) > 1e-6 for a in req)), None)
        if y1 is not None and (pl['fix'].get(k) is None or pl['fix'][k] > y1):
            if not [k2 for k2, F2 in M.FIX.items() if k2 != k and set(F2.get('req', [])) >= set(req) and pl['fix'].get(k2) is not None and pl['fix'][k2] <= y1]: pl['fix'][k] = y1
def _eval(pl):
    import regla; regla.repara_instalaciones(pl, M.FIX, quitar=True)   # 13/12: también quita obras sin actividad
    try:
        m, d = M.medir_lab(pl); R = d['R']
        nd = len(next(iter(pl['b'].values()))); bio.ND = nd
        f = ['balance_' + p for p in m['neg']] + ['tierra_' + c for c in m['tierra']] + ([] if m['contrat_ok'] else ['contratados']) + ['instalacion_' + k for k in m['falta_inst']] + m['reglas']
        if not all(R['agua_dem'][y] <= R['agua_disp'][y] + 1e-6 for y in range(25)): f.append('agua')
        if SPEC.get('tope') and m['ext'] > SPEC['tope'] + 1: f.append('tope')
        if m['e20'] < float(os.environ.get('E20MIN', '-1e12')): f.append('e20')
        if bio.vacas_ok(pl): f.append('vacas')
        if bio.cerdas_ok(pl): f.append('cerdas')
        if bio.pisos_ok(pl): f.append('pisos')
        if int(os.environ.get('SOST', '2037')) and (m['sost60'] is None or m['sost60'] > int(os.environ.get('SOST', '2037'))): f.append('sost60')
        tp = TOPES_ESC()
        for a, mx in tp.items():
            if sum(pl['b'].get(a, [0.0])) > mx + 1e-6: f.append('tope_' + a)
        for k_ in ('neg', 'tierra', 'falta_inst', 'reglas'): m.pop(k_, None)
        m['fallas'] = f
        if os.environ.get('ROB') and not [x for x in f if x not in BLANDAS]:   # robustez dentro de la búsqueda: mismo plan con precios y costos adversos
            st = json.loads(os.environ['ROB'])
            M.preparar(SPEC, st); M.G.update(json.loads(os.environ.get('G_OVR', '{}'))); M.C17.P.update(json.loads(os.environ.get('C17_OVR', '{}'))); M.C17._MEMO.clear()
            mr, _ = M.medir_lab(pl); m['e20rob'] = mr['e20']; m['extrob'] = mr['ext']
            M.preparar(SPEC); M.G.update(json.loads(os.environ.get('G_OVR', '{}'))); M.C17.P.update(json.loads(os.environ.get('C17_OVR', '{}'))); M.C17._MEMO.clear()
        return m
    except Exception as e:
        return dict(error=str(e)[:200], fallas=['error'])
BLANDAS = ('tope', 'e20', 'sost60')
def puntaje(m):
    if m.get('error') or any(f not in BLANDAS for f in m['fallas']): return -1e15
    v = 0.0
    if 'tope' in m['fallas']: v += m['ext'] - (SPEC_T or 0)
    if 'e20' in m['fallas']: v += float(os.environ.get('E20MIN', '0')) - m['e20']
    if 'sost60' in m['fallas']: v += 20000.0 * (((m['sost60'] or 2052) - int(os.environ.get('SOST', '2037'))))
    if v > 0: return -1e9 - v
    return m[os.environ.get('OBJ', 'e25')]
SPEC_T = float(os.environ['TOPE_X']) if os.environ.get('TOPE_X') else None
def movs(pl):
    b = pl['b']; act = [a for a, v in b.items() if sum(v) > 1e-9 and a not in FIJAS]; out = []
    for a in act:
        for f in (1 - FAC, 1 + FAC):
            p = copy.deepcopy(pl); p['b'][a] = [x * f for x in p['b'][a]]; out.append((f'{a}x{round(f, 2)}', p))
    for n, g in CADENAS.items():
        if not any(a in b and sum(b[a]) > 0 for a in g): continue
        for f in (1 - FAC, 1 + FAC):
            p = copy.deepcopy(pl)
            for a in g:
                if a in p['b']: p['b'][a] = [x * f for x in p['b'][a]]
            out.append((f'cadena_{n}x{round(f, 2)}', p))
    # intercambios de superficie dentro de una misma clase de tierra (la tierra está ocupada: crecer exige liberar)
    for c, lst in CLASES.items():
        acts = [(a, ha) for a, ha in lst if a in b and sum(b[a]) > 1e-9]
        for a, ha in acts:
            for r, hr in acts:
                if r == a or a in FIJAS or r in FIJAS: continue
                da = FAC * sum(b[a]) * ha; fr = 1 + da / (sum(b[r]) * hr)
                p = copy.deepcopy(pl); p['b'][a] = [x * (1 - FAC) for x in p['b'][a]]; p['b'][r] = [x * fr for x in p['b'][r]]
                out.append((f'{a}->{r}', p))
    for a in act:
        v = b[a]; nd = len(v)
        for s in (-1, 1):
            nv = [0.0] * nd
            for i, x in enumerate(v):
                j = min(max(i + s, 0), nd - 1); nv[j] += x
            if nv != v:
                p = copy.deepcopy(pl); p['b'][a] = nv; out.append((f'{a}{"+" if s > 0 else "-"}1año', p))
    return out
if __name__ == '__main__':
    import motor as M0; M0.preparar(json.load(open(BASE))['spec']); _clases()
    r0 = json.load(open(BASE)); pl = copy.deepcopy(r0['plan'])
    if INI: pl = copy.deepcopy(json.load(open(INI))['plan'])
    log = open(OUTP + '.log', 'a')
    with Pool(int(os.environ.get('NW', '2')), initializer=_init) as P:
        cur = P.map(_eval, [pl])[0]
        print('inicio', {k: cur.get(k) for k in ('ext', 'e20', 'e25', 'aporte', 'van_ap', 'van_cj', 'sost60', 'fallas')}, file=log, flush=True)
        for rd in range(RONDAS):
            t = time.time(); cands = movs(pl)
            res = P.map(_eval, [c[1] for c in cands])
            pc = puntaje(cur)
            ok = [(c, r) for c, r in zip(cands, res) if puntaje(r) > pc + (500 if pc > -1e9 else 50)]
            ok.sort(key=lambda x: -puntaje(x[1]))
            print(f'ronda {rd}: {len(cands)} movimientos, {len(ok)} mejoran, {round(time.time() - t)} s', file=log, flush=True)
            for c, r in ok[:5]: print('   ', c[0], round(r['e20']), round(r.get('e20rob', 0)), round(r['ext']), round(r['aporte']), round(r['van_ap']), r['sost60'], r['fallas'], file=log, flush=True)
            if not ok: break
            # compuesto: aplica juntos los movimientos que mejoran y no tocan la misma actividad; si el compuesto no es mejor, queda el mejor simple
            usados = set(); comp = copy.deepcopy(pl); nombres = []
            for (nm_, p_), r_ in ok[:8]:
                ac_ = set(a for a in p_['b'] if p_['b'][a] != pl['b'].get(a))
                if ac_ & usados: continue
                for a in ac_: comp['b'][a] = p_['b'][a]
                usados |= ac_; nombres.append(nm_)
            rc = P.map(_eval, [comp])[0] if len(nombres) > 1 else None
            if rc is not None and puntaje(rc) > puntaje(ok[0][1]):
                nm, pl, cur = '+'.join(nombres), comp, rc
            else:
                (nm, pl), cur = ok[0][0], ok[0][1]
            json.dump(dict(plan=pl, spec=json.load(open(BASE))['spec'], metr=cur, mov=nm), open(OUTP + '_mejor.json', 'w'), default=float)
            print(f'  -> aplica {nm}: e20 {round(cur["e20"])} e20rob {round(cur.get("e20rob", 0))} e25 {round(cur["e25"])} ext {round(cur["ext"])} aporte {round(cur["aporte"])} van_ap {round(cur["van_ap"])} vancj {round(cur["van_cj"])} sost {cur["sost60"]} fallas {cur["fallas"]}', file=log, flush=True)
