# -*- coding: utf-8 -*-
"""Política adaptativa por menú (laboratorio 13/12/2026). En el año de decisión se conoce lo observado: precios y costos de los
primeros meses de venta (desde 2028), cotizaciones de obra (desde 2027), demanda de los primeros clientes y si hay compromiso
escrito de compra de caña. Con esas condiciones supuestas persistentes se elige, entre un menú fijo de ajustes, el de mayor VAN
económico que respeta el tope: postergar n años todo lo previsto desde el año Y, o achicar las ampliaciones desde Y.
No se usan datos posteriores al año de decisión. Uso: python3 adapt2.py <plan.json> <tope> <escenario> <salida.json>"""
import sys, json, copy; sys.path.insert(0, '/home/claude/lab'); sys.path.insert(0, '/home/claude/v19')
from motor import *
import regla, bio19
from adapt import ESC, estres, repara_balances
CRECE = ('POC', 'CEC', 'CEK', 'CHP', 'CHL', 'CHC', 'QUE', 'VAS', 'VAK', 'VAB', 'GAC', 'PRE', 'MAN')
def congela(pl, Y, n):
    pl = copy.deepcopy(pl); nd = len(next(iter(pl['b'].values())))
    for a in list(pl['b']):
        if a in ('HUE', 'GAP', 'MIE', 'CAF', 'CAC', 'TIL'): continue
        v = list(pl['b'][a]); w = v[:Y] + [0.0] * (nd - Y)
        for i in range(Y, nd): w[min(nd - 1, i + n)] += v[i]
        pl['b'][a] = w
    for k in pl['fix']:
        if pl['fix'][k] is not None and pl['fix'][k] >= Y: pl['fix'][k] = min(nd - 1, pl['fix'][k] + n)
    for k in pl['wat']:
        if pl['wat'][k] is not None and pl['wat'][k] >= Y: pl['wat'][k] = min(nd - 1, pl['wat'][k] + n)
    if pl.get('com'): pl['com']['locales'] = {l: (min(nd - 1, y + n) if y >= Y else y) for l, y in pl['com']['locales'].items()}
    return pl
def achica(pl, Y, f):
    pl = copy.deepcopy(pl)
    for a in CRECE:
        if a in pl['b']: pl['b'][a] = [x * (f if i >= Y else 1.0) for i, x in enumerate(pl['b'][a])]
    return pl
def evaluar(pl, tope):
    pl = copy.deepcopy(pl); repara_balances(pl); regla.repara_todo(pl, S, A, FIX)
    m, d = medir_lab(pl); bio19.ND = len(next(iter(pl['b'].values())))
    f = m['neg'] + m['reglas'] + m['falta_inst'] + list(m['tierra']) + (['vacas'] if bio19.vacas_ok(pl) else []) + (['pisos'] if bio19.pisos_ok(pl) else [])
    return m, f, pl
if __name__ == '__main__':
    src, tope, esc, dst = sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4]
    spec, pl0, _ = cargar(src); st = ESC[esc]; estres(spec, st); nd = len(next(iter(pl0['b'].values())))
    if st.get('cana') is False:                               # sin compromiso escrito de compra antes de plantar: sólo ribera, sin planta
        for a in ('GUL', 'GUB', 'GUF', 'PRE'):
            if a in pl0['b']: pl0['b'][a] = [0.0] * nd
        pl0['fix']['PRES'] = None
    y0 = 0 if (st.get('f_inv') or st.get('f_costo') or st.get('cana') is False) else 1
    menu = [('ninguno', pl0)] + [('posterga_%d_%d' % (2027 + Y, n), congela(pl0, Y, n)) for Y in range(max(1, y0), 6) for n in (1, 2)] + [('achica_%d_%.0f%%' % (2027 + Y, 100 * f), achica(pl0, Y, f)) for Y in range(max(1, y0), 5) for f in (0.8, 0.6)]
    res = []
    for nom, p in menu:
        m, f, pr = evaluar(p, tope); ok = not f and m['ext'] <= tope + 1
        res.append(dict(pol=nom, ok=ok, ext=m['ext'], e20=m['e20'], e25=m['e25'], van_cj=m['van_cj'], aporte=m['aporte'], cob=m['cob'], sost60=m['sost60'], fallas=f))
        if nom == 'ninguno' and ok: break                     # sin ajuste necesario
    okr = [r for r in res if r['ok']]; best = max(okr, key=lambda r: r['e20']) if okr else min(res, key=lambda r: r['ext'])
    json.dump(dict(esc=esc, elegida=best, menu=res), open(dst, 'w'), default=float, indent=0)
    print(esc, 'elegida', {k: (round(v) if isinstance(v, float) and abs(v) > 2 else v) for k, v in best.items()})
