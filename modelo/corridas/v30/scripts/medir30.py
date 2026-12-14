# -*- coding: utf-8 -*-
"""Versión 30 (14/12/2026, cierre del laboratorio). Mide un plan definitivo con el escenario del laboratorio (siete trabajadores de la Orden,
transformación por personal contratado especializado, calendario real, margen hídrico 1,1, propagación desde 2028, caña curada a USD 7,
reserva de un mes y política de transferencias P0) y escribe la corrida en el formato de la plataforma.
Uso: python3 medir30.py <plan.json> <salida.json> <nombre> [E json]"""
import sys, json, os, copy
f_in, f_out, nombre = sys.argv[1], sys.argv[2], sys.argv[3]
EX = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
sys.argv = ['x']
sys.path.insert(0, '/home/claude/lab/a9'); import lib9; L = lib9.L
lib9.instala()
E = dict(lib9.E9); E.update(EX); SPU = E.pop('_spec', None)
spec, pl0 = L.setup(os.path.abspath(f_in), E, SPU)
if E.get('jw'): L.G['jornal'] = float(E['jw'])          # costo del jornal contratado (escenario)
p, o, d, T, inj_y = L.ev(pl0, full=True)
r = L.medir13(p)
src = json.load(open(f_in))
R = d['R']; np = L.np
ese = [float((R['costos'][y] + R['mo_contratada'][y] + R['estructura'][y] + R['coord'][y] + R['com_personal'][y]) / 12.0) for y in range(25)]   # un mes de egresos operativos (reserva)
out = dict(r)
serie25 = {k: [round(float(x), 2) for x in R[k][:25]] for k in ('aporte', 'caja_unidad', 'evitado', 'jor_hundidos', 'jornales', 'jor_contratados', 'inversion', 'reposicion', 'ventas') if k in R}
out.update(serie25=serie25, spec=dict(spec, E30=dict(E, **({'_spec': SPU} if SPU else {}))), plan=p, nombre=nombre, origen=os.path.abspath(f_in), lab=o,
           transf=[round(float(x), 2) for x in T], ese=ese, inj=[round(float(x), 2) for x in inj_y],
           ext=float(o['ext']), ext_sin_reserva=float(o['ext0']), hist_lab=src.get('hist'), metr_lab=src.get('metr'))
import sistema6 as _S6                                   # caja mensual del modelo en todo el horizonte de evaluación (2027-2051, 300 meses)
_cm = _S6.caja_mensual(p, meses=300)['unidad']
assert max(abs(float(a) - float(b)) for a, b in zip(_cm[:240], r['mensual'])) < 0.5, 'la caja mensual de 300 meses no coincide con la de 240'
out['mensual'] = [round(float(x), 2) for x in _cm]
json.dump(out, open(f_out, 'w'), default=float)
print(nombre, {k: o[k] for k in ('ext', 'ext0', 'e20', 'vancj', 'treg', 'evit', 'apT', 'cobT', 'emp_prod', 'emp_com', 'ind', 'hpico', 'prims', 'fallas')}, 'medir13:', round(r['ext']), round(r['van']), round(r['van_econ']), round(r['aporte']))
