import os
ND = 10

def nivel(b, a, y):
    return sum((b.get(a) or [0.0] * ND)[:y + 1])

def cerdas_ok(pl, tol=1e-06):
    b = pl['b']
    cb = list(pl['com'].get('cerdas_compradas') or []) + [0.0] * 40
    lev = lambda y: 0.5 * sum((nivel(b, a, y) for a in ('CEC', 'CEK', 'LEC')))
    return [(2027 + y, round(lev(y), 2), round(3 * lev(y - 1) + cb[y], 2)) for y in range(1, ND) if lev(y) > 3 * lev(y - 1) + cb[y] + tol]
if __name__ == '__main__':
    import sys, json
    for f in sys.argv[1:]:
        pl = json.load(open(f))['plan']
        print(f.split('/')[-1], 'cerdas', cerdas_ok(pl) or 'ok')

def pisos_ok(pl, tol=1e-06):
    b = pl['b']
    mal = []
    for y in range(ND):
        for a, lo in (('HUE', 0.15 if y == 0 else 0.23), ('GAP', 0.0 if __import__('sistema').G.get('granjas_aves') else 1.0), ('MIE', 5.0 if y >= 4 else 0.0), ('CAF', min(1.0, 0.5 * (y + 1))), ('CAC', min(1.75, 0.5 * y) if y >= 1 else 0.0)):
            if lo > 0 and nivel(b, a, y) < lo - tol:
                mal.append((a, 2027 + y, round(nivel(b, a, y), 3), lo))
    if nivel(b, 'TIL', ND - 1) < 2.0 - tol:
        mal.append(('TIL', 2036, round(nivel(b, 'TIL', ND - 1), 3), 2.0))
    return mal

def repara_pisos(pl):
    import copy
    pl = copy.deepcopy(pl)
    b = pl['b']
    movs = []
    for _ in range(40):
        m = pisos_ok(pl)
        if not m:
            break
        a, y, v, lo = m[0]
        y -= 2027
        falta = lo - v
        b[a] = list(b.get(a) or [0.0] * ND)
        for yy in range(y + 1, ND):
            if falta <= 1e-09:
                break
            q = min(falta, b[a][yy])
            if q > 0:
                b[a][yy] -= q
                b[a][y] += q
                falta -= q
                movs.append((a, 2027 + yy, 2027 + y, round(q, 3)))
        if falta > 1e-09:
            b[a][y] += falta
            movs.append((a, 'nuevo', 2027 + y, round(falta, 3)))
    return (pl, movs)
