# -*- coding: utf-8 -*-
"""Reparaciones posteriores al redondeo que no pueden convertir un plan factible en inválido (laboratorio, 13/12/2026).
1. Curva de aprendizaje: lo nuevo de un año no puede superar G0 más lo ya instalado; el exceso pasa al año siguiente, redondeado al paso.
2. Banco de propagación de guadúa: hasta 3 ha en 2027 y 8 ha acumuladas en 2028; el exceso pasa al año siguiente.
3. Instalaciones: la obra requerida queda el año en que arranca su actividad; una obra cuyas actividades quedaron en cero se quita.
Cada reparación sólo posterga o quita; la simulación posterior recalcula caja, trabajo, agua, balances y comercialización."""
import math

def _paso(S, a):
    paso = dict(MZP=.05, MZL=.05, MZB=.05, ARR=.05, PLA=.05, LEG=.05, HUE=.01, FRU=.05, GAL=.5, POL=1, CER=1, CAF=.25, CAC=.25, MIE=.5)
    return S.PASO6.get(a, paso.get(a, 1)) if hasattr(S, 'PASO6') else paso.get(a, 1)

def repara_aprendizaje(pl, S, A):
    cambios = []
    for a, v in pl['b'].items():
        if a not in A: continue
        g0 = S.G0.get(a)
        if g0 is None: continue
        st = _paso(S, a); v = list(v); nd = len(v)
        for y in range(nd - 1):
            cum = sum(v[:y]); lim = g0 + cum
            if v[y] > lim + 1e-6:
                nuevo = math.floor(lim / st + 1e-9) * st
                ex = v[y] - nuevo; v[y] = round(nuevo, 3); v[y + 1] = round(v[y + 1] + ex, 3); cambios.append('%s_%d' % (a, 2027 + y))
        pl['b'][a] = v
    return cambios

def repara_propagacion(pl):
    gua = [a for a in ('GUR', 'GUL', 'GUB', 'GUF') if a in pl['b']]; cambios = []
    for y, tope in ((0, 3.0), (1, 8.0)):
        tot = sum(sum(pl['b'][a][:y + 1]) for a in gua)
        if tot > tope + 1e-6:
            ex = tot - tope
            for a in gua[::-1]:
                q = min(ex, pl['b'][a][y])
                if q > 0: pl['b'][a][y] = round(pl['b'][a][y] - q, 3); pl['b'][a][y + 1] = round(pl['b'][a][y + 1] + q, 3); ex -= q
                if ex <= 1e-9: break
            cambios.append('guadua_%d' % (2027 + y))
    return cambios

def repara_instalaciones(pl, FIX, quitar=True):
    nd = len(next(iter(pl['b'].values()))); cambios = []
    for k, F_ in FIX.items():
        req = [a for a in F_.get('req', []) if a in pl['b']]
        if not req: continue
        y1 = next((y for y in range(nd) if any(sum(pl['b'][a][:y + 1]) > 1e-6 for a in req)), None)
        if y1 is None:
            if quitar and pl['fix'].get(k) is not None and F_.get('req'): pl['fix'][k] = None; cambios.append('quita_' + k)
            continue
        if k == 'MOL' and pl['fix'].get('MOL2') is not None and pl['fix']['MOL2'] <= y1: continue   # la planta grande también muele para las gallinas
        if pl['fix'].get(k) is None or pl['fix'][k] > y1:
            if not [k2 for k2, F2 in FIX.items() if k2 != k and set(F2.get('req', [])) >= set(req) and pl['fix'].get(k2) is not None and pl['fix'][k2] <= y1]:
                pl['fix'][k] = y1; cambios.append('adelanta_%s_%d' % (k, 2027 + y1))
    return cambios

def repara_cerdas(pl):
    """Plantel de cerdas: no más del triple del año anterior más las compradas ese año. El exceso pasa al año siguiente (primero el segundo sitio)."""
    b = pl['b']; nd = len(next(iter(b.values()))); cb = list((pl.get('com') or {}).get('cerdas_compradas') or []) + [0.0] * 40; hechos = []
    acts = [a for a in ('CEK', 'LEC', 'CEC') if a in b]
    lev = lambda y: 0.5 * sum(sum(b[a][:y + 1]) for a in acts)
    for y in range(1, nd - 1):
        ex = lev(y) - (3 * lev(y - 1) + cb[y])
        if ex > 1e-6:
            u = 2 * ex
            for a in acts:
                q = min(u, b[a][y])
                if q > 0: b[a][y] = round(b[a][y] - q, 3); b[a][y + 1] = round(b[a][y + 1] + q, 3); u -= q; hechos.append('cerdas_%s_%d' % (a, 2027 + y))
                if u <= 1e-9: break
    return hechos

def repara_todo(pl, S, A, FIX):
    c = repara_aprendizaje(pl, S, A) + repara_propagacion(pl) + repara_cerdas(pl)
    c += repara_aprendizaje(pl, S, A)
    c += repara_instalaciones(pl, FIX)
    return c
