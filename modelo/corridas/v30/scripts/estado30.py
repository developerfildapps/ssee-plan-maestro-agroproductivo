# -*- coding: utf-8 -*-
"""Versión 30: deja el modelo en el estado del laboratorio para una corrida definitiva (siete trabajadores de la Orden, transformación por
personal contratado, calendario real, caña curada a USD 7). Lo usan exporta30.py, analisis30.py y metricas30.py antes de simular."""
import sys, json
def prepara(run_path, extra=None):
    sys.path.insert(0, '/home/claude/lab/a9'); import lib9
    r = json.load(open(run_path)); E = dict(r['spec'].get('E30') or lib9.E9); E.update(extra or {}); SPU = E.pop('_spec', None)
    spec, pl = lib9.L.setup(run_path, E, SPU)
    if E.get('jw'): lib9.L.G['jornal'] = float(E['jw'])
    return r, pl, lib9.L
def ajusta(d, pl):
    """Los planes del laboratorio deciden 19 años (2027 a 2045): los niveles de actividad se recortan al horizonte de evaluación
    y los módulos derivados usan los 19 años de decisión."""
    import flujos132, sistema6 as S
    nd = len(pl['b']['GUR']); flujos132.ND = nd
    for a in d['L']: d['L'][a] = d['L'][a][:S.NY]
    return nd
