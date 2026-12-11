# -*- coding: utf-8 -*-
"""Valúa los planes de la versión 13 con la unidad avícola optimizada, sin cambiar ninguna otra actividad ni fecha.
Solo se permite adelantar o agregar obras de agua si el balance mensual no cierra con el consumo avícola recalculado."""
import sys, json
import v13
from v13 import *
nombre, origen = sys.argv[1], sys.argv[2]
escenario13(avi='/home/claude/v13/avicola13.json')
src = json.load(open(origen)); pl = src['plan']
for a in S.AK: pl['b'].setdefault(a, [0.0]*ND)
for k in S.FK: pl['fix'].setdefault(k, None)
for k in S.WK: pl['wat'].setdefault(k, None)
w0 = dict(pl['wat']); pl = cerrar_agua(pl); r = medir13(pl); r['plan'] = pl; r['milp'] = None
r.update(nombre=nombre, origen=origen, agua_cambios={k: [w0.get(k), pl['wat'][k]] for k in pl['wat'] if w0.get(k) != pl['wat'][k]})
json.dump(r, open('/home/claude/v13/ra/%s.json' % nombre, 'w'), default=float)
print(nombre, 'aporte', round(r['aporte']), 'caja', round(r['caja']), 'ext', round(r['ext']), 'mes', r['mes_ext'], 'van', round(r['van']), 'tir', round(r.get('tir') or 0, 3), 'a60', r['anio60'], 'mad', r['madura'], 'inv10', round(r['inv10']),
      'ac5', round(r['ac5']), 'emp', r['emp'], 'ventas', round(r['ventas']), 'evitado', round(r['evitado']), 'falta', r['agua13']['faltante_anual'], 'cambios agua', r['agua_cambios'], 'propia', r['propia'])
