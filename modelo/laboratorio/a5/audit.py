# Auditoría física de un plan: guadúa, tilapia, rodeo y tierra. Uso: audit.py plan.json [ramp5|prop5]
import sys, json, copy; sys.path.insert(0, '/home/claude/lab')
from motor import *
src = sys.argv[1]; modo = sys.argv[2] if len(sys.argv) > 2 else 'base'
spec, pl, r = cargar(src); preparar(spec); nd = len(pl['b']['GUR'])
if modo == 'ramp5':
    for a in ('GUR', 'GUL', 'GUB', 'GUF'): A[a]['ramp'] = [0, 0, 0, 0, 0, .5, 1]
if modo == 'prop5':   # sensibilidad: desde 2029 la propagación sigue al ritmo de 2028 (5 ha nuevas por año)
    pl = copy.deepcopy(pl); gua = ['GUB', 'GUR', 'GUL']
    for y in range(2, nd - 1):
        nuevo = sum(pl['b'][a][y] for a in gua)
        if nuevo > 5 + 1e-9:
            ex = nuevo - 5
            for a in gua[::-1]:
                q = min(ex, pl['b'][a][y]); pl['b'][a][y] -= q; pl['b'][a][y + 1] += q; ex -= q
                if ex <= 1e-9: break
if modo != 'base':
    h = repara_completo(pl); m, dd = medir_lab(pl)
    import bio19; bio19.ND = nd
    fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
    print(modo, dict(ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), cob=round(m['cob'], 3), sost=m['sost60'], fallas=fa, rep=h[:5]))
d = simular(pl, detalle=True); R = d['R']; L = d['L']; b = pl['b']
Y = range(12)
print('GUADUA nuevas ha por año', {a: [round(b[a][y], 2) for y in Y] for a in ('GUB', 'GUR', 'GUL')})
cum = [round(sum(sum(b[a][:y + 1]) for a in ('GUB', 'GUR', 'GUL')), 2) for y in Y]; print('acumulada', cum)
pot = []
for y in Y:
    t = 0.0
    for a in ('GUB', 'GUR', 'GUL'):
        for c in range(y + 1):
            age = y - c; rp = A[a]['ramp']; f = rp[age] if age < len(rp) else rp[-1]
            t += b[a][c] * A[a]['out']['cana'] * f
    pot.append(round(t))
madura = [round(sum(b[a][c] * (1 if y - c >= len(A[a]['ramp']) - 1 else 0) for a in ('GUB', 'GUR', 'GUL') for c in range(y + 1)), 2) for y in Y]
print('cosechable', pot, '| cosechada', [round(x) for x in R['cana_cosecha'][:12]], '| ha maduras plenas', madura)
print('capacidad planta', [round(sum(b['PRE'][:y + 1]) * 1000) for y in Y], '| preservada', [round(x) for x in d['prod'].get('canap', [0]*12)[:12]] if 'canap' in d['prod'] else '', '| obra', [round(x) for x in R['cana_obra'][:12]], '| comprada', [round(x) for x in R['cana_comprada'][:12]])
print('TILAPIA nueva', [round(b['TIL'][y], 2) for y in Y], 'acumulada', [round(sum(b['TIL'][:y + 1]), 2) for y in Y], 'G0', S.G0.get('TIL'), 'ramp', A['TIL']['ramp'])
VA = ['VAB', 'VAK', 'VAS', 'VAF']; VR = [a + 'r' for a in VA]
prop = [sum(sum(b.get(a, [0]*nd)[:y + 1]) for a in VR) * 10 for y in Y]; comp = [sum(sum(b.get(a, [0]*nd)[:y + 1]) for a in VA) * 10 for y in Y]
ret = [sum(b.get(a, [0]*nd)[y] for a in VR) * 10 for y in Y]
tope = [(2 if y == 0 else 0) + (0.165 * (prop[y - 3] + comp[y - 3]) if y >= 3 else 0) for y in Y]
vac = [prop[y] + comp[y] for y in Y]
leche = []
for y in Y:
    t = 0.0
    for a in VA + VR:
        if a not in b: continue
        for c in range(y + 1):
            age = y - c; rp = A[a]['ramp']; t += b[a][c] * A[a]['out']['leche'] * (rp[age] if age < len(rp) else rp[-1])
    leche.append(round(t))
print('RODEO vacas propias', [round(x, 1) for x in prop], 'compradas', [round(x, 1) for x in comp], 'retenidas en el año', [round(x, 2) for x in ret], 'tope de retención', [round(x, 2) for x in tope])
print('  partos (70 %)', [round(0.7 * v, 1) for v in vac], 'terneras (35 %)', [round(0.35 * v, 1) for v in vac], 'pérdidas (10 % de las crías)', [round(0.07 * v, 1) for v in vac], 'reposición (15 %)', [round(0.15 * v, 1) for v in vac])
print('  leche L', leche, '| queso cap L', [round(sum(b['QUE'][:y + 1]) * 10000) for y in Y])
uso = {}
for cl in LAND:
    uso[cl] = [round(sum(L[a][y] * A[a]['land'][1] for a in L if a in A and A[a]['land'][0] == cl), 2) for y in (8, 11)]
print('TIERRA usada 2035 y 2038 vs disponible', {cl: (uso[cl], LAND[cl]) for cl in LAND})
