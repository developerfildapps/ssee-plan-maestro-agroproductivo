# -*- coding: utf-8 -*-
"""Archivo permanente de soluciones del laboratorio (13/12/2026). Cada entrada guarda la copia completa del plan y sus métricas.
No se borra nada: una solución dominada queda marcada, no eliminada. Frontera por presupuesto: efectivo externo (menos es mejor),
VAN económico a USD 20, aporte anual y VAN económico con caña a USD 5 (más es mejor). Sólo entran a la frontera las factibles."""
import json, os, shutil, time
D = '/home/claude/lab/archivo'; IDX = D + '/indice.json'
TOPES = dict(A=100000, B=200000, C=300000)
def cargar():
    return json.load(open(IDX)) if os.path.exists(IDX) else {}
def registrar(id_, plan_path, metr, estado, notas='', presupuesto=None):
    idx = cargar(); dst = '%s/%s.json' % (D, id_)
    if os.path.abspath(plan_path) != os.path.abspath(dst): shutil.copy(plan_path, dst)
    ext = metr.get('ext')
    if presupuesto is None: presupuesto = next((k for k, t in sorted(TOPES.items(), key=lambda x: x[1]) if ext is not None and ext <= t + 1), None)
    idx[id_] = dict(plan=dst, presupuesto=presupuesto, estado=estado, notas=notas, fecha=time.strftime('%Y-%m-%d %H:%M'), **metr)
    json.dump(idx, open(IDX, 'w'), indent=1, default=float); return idx[id_]
def frontera(pres):
    idx = cargar(); f = {k: v for k, v in idx.items() if v['estado'] == 'factible' and v.get('ext', 1e12) <= TOPES[pres] + 1}
    # iteración 23: suma VAN monetario, VAN económico a USD 25, año del 60 % sostenido (antes es mejor) y valor actual de las transferencias
    claves = (('ext', -1), ('e20', 1), ('e25', 1), ('vancj', 1), ('aporte', 1), ('e20_c5', 1), ('e20_sc', 1), ('sost60', -1), ('va_transf', 1))
    def domina(a, b):
        g_ = lambda d, k: (d.get(k) if d.get(k) is not None else (9999 if k == 'sost60' else -1e12))
        ge = all(g_(a, k) * s >= g_(b, k) * s - 1e-6 for k, s in claves)
        gt = any(g_(a, k) * s > g_(b, k) * s + 1e-6 for k, s in claves)
        return ge and gt
    return {k: v for k, v in f.items() if not any(domina(w, v) for j, w in f.items() if j != k)}
