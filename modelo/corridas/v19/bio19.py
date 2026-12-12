# -*- coding: utf-8 -*-
"""Reglas biológicas del optimizador verificadas sobre un plan (versión 19). Vacas: la retención de vaquillonas de un año no supera las dos
vaquillonas preñadas de la Orden en 2027 ni, desde el cuarto año, el 16,5 % de las vacas de tres años antes. Cerdas: el plantel de un año no
supera el triple del anterior más las cerdas compradas ese año. Uso como módulo: vacas_ok(pl), cerdas_ok(pl)."""
ND = 10
VA = ['VAB', 'VAK', 'VAS', 'VAF']; VR = ['VABr', 'VAKr', 'VASr', 'VAFr']; G_RET = 0.165
def nivel(b, a, y): return sum((b.get(a) or [0.0] * ND)[:y + 1])
def vacas_ok(pl, tol=1e-6):
    b = pl['b']; malos = []
    for y in range(ND):
        ret = sum((b.get(r) or [0.0] * ND)[y] for r in VR)
        tope = 0.2 if y == 0 else 0.0
        if y >= 3: tope += G_RET * sum(nivel(b, a, y - 3) for a in VA + VR)
        if ret > tope + tol: malos.append((2027 + y, round(ret, 3), round(tope, 3)))
    return malos
def cerdas_ok(pl, tol=1e-6):
    b = pl['b']; cb = list(pl['com'].get('cerdas_compradas') or []) + [0.0] * 40
    lev = lambda y: 0.5 * sum(nivel(b, a, y) for a in ('CEC', 'CEK', 'LEC'))
    return [(2027 + y, round(lev(y), 2), round(3 * lev(y - 1) + cb[y], 2)) for y in range(1, ND) if lev(y) > 3 * lev(y - 1) + cb[y] + tol]
if __name__ == '__main__':
    import sys, json
    for f in sys.argv[1:]:
        pl = json.load(open(f))['plan']; print(f.split('/')[-1], 'vacas', vacas_ok(pl) or 'ok', 'cerdas', cerdas_ok(pl) or 'ok')
def repara_vacas(pl):
    """Posterga al primer año posible la retención de vaquillonas que supera la regla (devuelve el plan corregido y los movimientos)."""
    import copy
    pl = copy.deepcopy(pl); b = pl['b']; movs = []
    for r in VR:
        if r in b: b[r] = list(b[r])
    for y in range(ND - 1):
        ret = sum((b.get(r) or [0.0] * ND)[y] for r in VR)
        tope = (0.2 if y == 0 else 0.0) + (G_RET * sum(nivel(b, a, y - 3) for a in VA + VR) if y >= 3 else 0.0)
        exc = ret - tope
        if exc > 1e-9:
            for r in VR:
                if r in b and b[r][y] > 1e-9:
                    q = exc * b[r][y] / ret; b[r][y] -= q; b[r][y + 1] += q; movs.append((r, 2027 + y, 2028 + y, round(q, 3)))
    return pl, movs
# Pisos aprobados del optimizador (v13.extra13): huerta 0,15 ha en 2027 y 0,23 ha desde 2028; gallinas 1 unidad desde 2027; colmenas 5 desde 2031;
# café min(1, 0,5 (y+1)); cacao min(1,75, 0,5 y) desde 2028; tilapia 2 ha al final.
def pisos_ok(pl, tol=1e-6):
    b = pl['b']; mal = []
    for y in range(ND):
        for a, lo in (('HUE', 0.15 if y == 0 else 0.23), ('GAP', 1.0), ('MIE', 5.0 if y >= 4 else 0.0), ('CAF', min(1.0, 0.5 * (y + 1))), ('CAC', min(1.75, 0.5 * y) if y >= 1 else 0.0)):
            if lo > 0 and nivel(b, a, y) < lo - tol: mal.append((a, 2027 + y, round(nivel(b, a, y), 3), lo))
    if nivel(b, 'TIL', ND - 1) < 2.0 - tol: mal.append(('TIL', 2036, round(nivel(b, 'TIL', ND - 1), 3), 2.0))
    return mal
def repara_pisos(pl):
    """Adelanta lo necesario para cumplir los pisos aprobados: toma la inversión del primer año posterior y la trae al año del piso."""
    import copy
    pl = copy.deepcopy(pl); b = pl['b']; movs = []
    for _ in range(40):
        m = pisos_ok(pl)
        if not m: break
        a, y, v, lo = m[0]; y -= 2027; falta = lo - v; b[a] = list(b.get(a) or [0.0] * ND)
        for yy in range(y + 1, ND):
            if falta <= 1e-9: break
            q = min(falta, b[a][yy])
            if q > 0: b[a][yy] -= q; b[a][y] += q; falta -= q; movs.append((a, 2027 + yy, 2027 + y, round(q, 3)))
        if falta > 1e-9: b[a][y] += falta; movs.append((a, 'nuevo', 2027 + y, round(falta, 3)))
    return pl, movs
