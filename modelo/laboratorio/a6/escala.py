# Efecto de escalar una actividad sobre un plan fijo (con reparaciones). Uso: escala.py plan.json act factor[,act2 factor2]
import sys, json, copy, math; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import bio19
P_ = sys.argv[1]; spec, pl0, r = cargar(P_); preparar(spec); nd = len(pl0['b']['GUR'])
M = S.COM17['M']; print('precios pollo', {k: v for k, v in M['pollo']['precios'].items()}, 'cerdo', M['cerdo']['precios'], 'queso', M['queso']['precios'])
def run(mods):
    pl = copy.deepcopy(pl0)
    for a, f in mods:
        ps = S.PASO6.get(a, 1e-3) or 1e-3; pl['b'][a] = [math.floor(x * f / ps + 1e-9) * ps for x in pl['b'][a]]
    h = repara_completo(pl, max_it=12); m, d = medir_lab(pl); bio19.ND = nd
    fa = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['cerdas'] if bio19.cerdas_ok(pl) else [])
    c = d['com'][18]; x = c['x']
    canal = {}
    for (p, ch, l), v in x.items():
        if p == 'pollo': canal[ch + '-' + l] = round(v)
    return dict(mods=mods, ext=round(m['ext']), e20=round(m['e20']), vancj=round(m['van_cj']), aporte=round(m['aporte']), fallas=fa, rep=[z for z in h if 'agua' in z or 'balance' in z][:4], pollo_canal=canal)
for mods in ([], [('POC', 1.25)], [('POC', 1.5)], [('CEK', 1.5), ('CEC', 1.5)], [('QUE', 1.5)]):
    print(json.dumps(run(mods)))
