# -*- coding: utf-8 -*-
"""Evalúa variantes de un plan base por simulación completa y las registra (lab/reg/registro.jsonl).
Uso: python3 evalua.py <corrida_base.json> <lista_variantes.json> [salida_registro]
Cada variante: {"id":..., "escala":{act:f}, "escala_desde":{act:[f, año]}, "b":{act:[...]}, "fix":{k:año|null}, "wat":{..},
"p18":{..}, "c17":{..}, "g":{..}, "nota":...}. La huella incluye el código del modelo y el plan: no se repiten corridas."""
import sys, time
sys.path.insert(0, '/home/claude/lab')
from motor import *
base_f, var_f = sys.argv[1], sys.argv[2]; REG = sys.argv[3] if len(sys.argv) > 3 else '/home/claude/lab/reg/registro.jsonl'
spec0, pl0, r0 = cargar(base_f)
VARS = json.load(open(var_f))
hechos = {}
if os.path.exists(REG):
    for l in open(REG):
        try: x = json.loads(l); hechos[x['huella']] = x
        except Exception: pass
P180 = copy.deepcopy(dict(com18.P18)); C170 = copy.deepcopy(dict(C17.P))
for v in VARS:
    com18.P18.clear(); com18.P18.update(copy.deepcopy(P180)); C17.P.clear(); C17.P.update(copy.deepcopy(C170))
    sp_ = dict(spec0); sp_.update(v.get('spec') or {}); sp_['esc'] = dict(spec0.get('esc', {}), **(v.get('esc') or {}))
    preparar(sp_, v.get('stress'))
    pl = copy.deepcopy(pl0)
    for a, f in (v.get('escala') or {}).items():
        if a in pl['b']: pl['b'][a] = [x * f for x in pl['b'][a]]
    for a, (f, y0) in (v.get('escala_desde') or {}).items():
        if a in pl['b']: pl['b'][a] = [x * (f if i >= y0 else 1.0) for i, x in enumerate(pl['b'][a])]
    for a, bb in (v.get('b') or {}).items(): pl['b'][a] = list(bb) + [0.0] * (ND - len(bb))
    for k, y in (v.get('fix') or {}).items(): pl['fix'][k] = y
    for k, y in (v.get('wat') or {}).items(): pl['wat'][k] = y
    for k, y in (v.get('com') or {}).items(): pl['com'][k] = y
    com18.P18.update(v.get('p18') or {}); C17.P.update(v.get('c17') or {}); G.update(v.get('g') or {})
    st_ = v.get('stress') or {}
    if st_.get('f_inv'):                                       # inversiones y reposiciones más caras (actividades, instalaciones, agua, galpón)
        for a_ in S.AK: A[a_]['inv'] = A[a_]['inv'] * st_['f_inv']
        for k_ in FIX: FIX[k_]['c'] = FIX[k_]['c'] * st_['f_inv']
        for k_ in WAT: WAT[k_]['c'] = WAT[k_]['c'] * st_['f_inv']
        if G.get('poc_mixto'): G['poc_mixto'] = dict(G['poc_mixto'], dinv=G['poc_mixto']['dinv'] * st_['f_inv'])
        if G.get('poc_sec'): G['poc_sec'] = dict(G['poc_sec'], cg=G['poc_sec']['cg'] * st_['f_inv'])
    for Y_, n_ in (v.get('congela') or []):                   # posterga n años todo lo previsto desde el año Y (política adaptativa)
        for a_ in list(pl['b']):
            vv_ = list(pl['b'][a_]); nd_ = len(vv_); w_ = list(vv_[:Y_]) + [0.0] * (nd_ - Y_)
            for i_ in range(Y_, nd_): w_[min(nd_ - 1, i_ + n_)] += vv_[i_]
            pl['b'][a_] = w_
        for k_ in pl['fix']:
            if pl['fix'][k_] is not None and pl['fix'][k_] >= Y_: pl['fix'][k_] = min(ND - 1, pl['fix'][k_] + n_)
        for k_ in pl['wat']:
            if pl['wat'][k_] is not None and pl['wat'][k_] >= Y_: pl['wat'][k_] = min(ND - 1, pl['wat'][k_] + n_)
        if pl.get('com'):
            pl['com']['locales'] = {l_: (min(ND - 1, y_ + n_) if y_ >= Y_ else y_) for l_, y_ in pl['com']['locales'].items()}
            if pl['com'].get('srv_fijo'): pl['com']['srv_fijo'] = {l_: (min(ND - 1, y_ + n_) if y_ >= Y_ else y_) for l_, y_ in pl['com']['srv_fijo'].items()}
    if st_.get('demora_todo'):                                 # todo entra un año más tarde
        n_ = st_['demora_todo']
        for a_ in list(pl['b']):
            vv_ = list(pl['b'][a_]); nd_ = len(vv_); w_ = ([0.0] * n_ + vv_)[:nd_]; w_[-1] += sum(vv_) - sum(w_); pl['b'][a_] = w_
        for k_ in pl['fix']:
            if pl['fix'][k_] is not None: pl['fix'][k_] = min(ND - 1, pl['fix'][k_] + n_)
        for k_ in pl['wat']:
            if pl['wat'][k_] is not None: pl['wat'][k_] = min(ND - 1, pl['wat'][k_] + n_)
        if pl.get('com'): pl['com']['locales'] = {l_: min(ND - 1, y_ + n_) for l_, y_ in pl['com']['locales'].items()}
    C17._MEMO.clear()
    hv = huella(dict(sp_, _p18=v.get('p18'), _c17=v.get('c17'), _g=v.get('g'), _st=v.get('stress')), pl)
    if hv in hechos:
        print('ya evaluada', v['id'], hv, flush=True); continue
    t = time.time()
    try:
        m, d = medir_lab(pl)
        R = d['R']; L = d['L']
        esc_fin = {a: round(float(L[a][-1]), 3) for a in L if float(L[a][-1]) > 1e-6}
        fallas = ['balance_' + p for p in m['neg']] + ['tierra_%s %s' % (c, v) for c, v in m['tierra'].items()] + ([] if m['contrat_ok'] else ['contratados']) + ['instalacion_' + k for k in m['falta_inst']] + m['reglas']
        if not bool(np.all(np.array(R['agua_dem']) <= np.array(R['agua_disp']) + 1e-6)): fallas.append('agua')
        tope = spec0.get('tope')
        if tope and m['ext'] > tope + 1: fallas.append('tope')
        m = {k_: v_ for k_, v_ in m.items() if k_ not in ('neg', 'tierra', 'falta_inst', 'reglas')}
        rec = dict(id=v['id'], huella=hv, base=os.path.basename(base_f), tope=tope, mods={k: v[k] for k in v if k not in ('id', 'nota')}, nota=v.get('nota'),
                   **{k: (round(x, 1) if isinstance(x, float) else x) for k, x in m.items()}, escala_final=esc_fin, fallas=fallas,
                   seg=round(time.time() - t, 1))
    except Exception as e:
        m = {k_: v_ for k_, v_ in m.items() if k_ not in ('neg', 'tierra', 'falta_inst', 'reglas')}
        rec = dict(id=v['id'], huella=hv, base=os.path.basename(base_f), mods=v, error=str(e)[:300], seg=round(time.time() - t, 1))
    open(REG, 'a').write(json.dumps(rec, default=float) + '\n'); hechos[hv] = rec
    print(v['id'], {k: rec.get(k) for k in ('ext', 'e25', 'e20', 'van_cj', 'aporte', 'cob', 'sost60', 'emp', 'fallas', 'error')}, flush=True)
