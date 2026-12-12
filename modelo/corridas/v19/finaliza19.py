# -*- coding: utf-8 -*-
"""Arma las tres propuestas finales de la versión 19 en /home/claude/v19b/r (A200, B300, C400) a partir de la búsqueda local, con el
historial de la búsqueda (versión 18, frontera del optimizador, búsqueda local) y escribe config.json.
Uso: python3 finaliza19.py <A json> <B json> <C json> <recomendada>"""
import sys, json, os
sys.path.insert(0, '/home/claude/v19'); import bio19
FA, FB, FC, REC = sys.argv[1:5]; OUT = os.environ.get('SSEE_BASE', '/home/claude/v19b/').rstrip('/') + '/'
TOPE = dict(A=200000, B=300000, C=400000); NOM = dict(A='A200', B='B300', C='C400')
for i, f in (('A', FA), ('B', FB), ('C', FC)):
    d = json.load(open(f)); n = NOM[i]; pl = d['plan']
    assert not bio19.vacas_ok(pl) and not bio19.cerdas_ok(pl), (i, bio19.vacas_ok(pl), bio19.cerdas_ok(pl))
    spec = dict(d['spec']); spec.update(nombre=n, tope=TOPE[i]); d['spec'] = spec; d['nombre'] = n; d['origen'] = f
    v18 = json.load(open('/home/claude/v18b/r/%s.json' % n))
    d['hist_v18'] = dict(ext=v18['ext'], aporte=v18['aporte'], van=v18['van'], anio60=v18.get('anio60'))
    json.dump(d, open(OUT + 'r/%s.json' % n, 'w'), default=float)
    print(i, n, round(d['ext']), round(d['van']), round(d.get('van_econ', 0)), round(d['aporte']))
cfg = dict(rec=REC, impl=NOM, avi={i: 'conv' for i in NOM}, metodo={i: 'mixto' for i in NOM}, prev=json.load(open('/home/claude/v18b/config.json'))['prev'], v18={i: '/home/claude/v18b/r/%s.json' % NOM[i] for i in NOM}, version='19')
json.dump(cfg, open(OUT + 'config.json', 'w'), indent=1)
