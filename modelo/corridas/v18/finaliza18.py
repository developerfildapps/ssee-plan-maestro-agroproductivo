# -*- coding: utf-8 -*-
"""Arma las corridas finales de la versión 18 (A200, B300, C400) a partir de la búsqueda local, con el historial de iteraciones del
optimizador y de la búsqueda. Uso: python3 finaliza18.py '<json {id: [archivo final, [logs del optimizador]]}>'"""
import sys, json, re, ast
cfg = json.loads(sys.argv[1]); OUT = '/home/claude/v18b/r/'
NOM = dict(A='A200', B='B300', C='C400'); TOPE = dict(A=200000, B=300000, C=400000)
for i, (f, logs, cadena) in cfg.items():
    r = json.load(open(f)); it = []
    for lg in logs:
        for l in open(lg):
            m = re.match(r'^\S+ iter (\d+) (\{.*\})\s*$', l.strip())
            if m: it.append(dict(ast.literal_eval(m.group(2)), etapa='optimizador', log=lg.split('/')[-1]))
    LS = [json.load(open(c))['ls'] for c in cadena]; ls = LS[0] if LS else []
    pasos = [x for l_ in LS for x in l_ if x.get('fase') in (1, 2)]
    if ls: it.append(dict(etapa='búsqueda local', K=None, ext=round(ls[0]['ext']), van=round(ls[0]['van']), aporte=round(ls[0]['aporte']), brecha=None, nota='plan de partida del optimizador'))
    if pasos: it.append(dict(etapa='búsqueda local', K=None, ext=round(r['ext']), van=round(r['van']), aporte=round(r['aporte']), brecha=None, nota=f'{len(pasos)} cambios de año aceptados'))
    r['nombre'] = NOM[i]; r['hist'] = it; r['ls_pasos'] = [dict(x, mov=x.get('mov')) for x in pasos]; r['spec'] = dict(r.get('spec', {}), nombre=NOM[i], tope=TOPE[i])
    json.dump(r, open(OUT + NOM[i] + '.json', 'w'), default=float)
    print(NOM[i], 'ext', round(r['ext']), 'van', round(r['van']), 'aporte', round(r['aporte']), 'pruebas', r.get('pruebas'), 'iteraciones', len(it))
