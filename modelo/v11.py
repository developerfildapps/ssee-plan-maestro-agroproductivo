# -*- coding: utf-8 -*-
"""Versión 11 (10/12/2026): bloque de granjas en módulos y alternativas tercerizadas, capital de trabajo dentro de la caja,
agua de estanques, existencias de arranque y registro del solucionador. Amplía v10 sin borrar nada."""
import os, sys, json, copy, time, numpy as np
import v10
from v10 import *
# ---------------------------------------------------------------- parámetros nuevos (todos clase G salvo indicación)
P11 = dict(
 bal_pollo=32/40.0,            # balanceado de engorde relevado por la Orden, USD/kg (clase E)
 bal_cerdo=32/40.0,            # balanceado de cerdos de engorde relevado (clase E)
 bal_ponedora=30/40.0,         # balanceado de ponedoras relevado (clase E)
 lechon=57.5,                  # lechón destetado relevado, USD 55 a 60 (clase E)
 alim_engorde=255.0,           # kg de alimento por cerdo de engorde con lechón comprado (presupuesto de dietas v11)
 alim_ciclo=300.0,             # kg de alimento por cerdo vendido en ciclo completo (presupuesto de dietas v11)
 sitio_fijo=8000.0,            # acometida de agua y luz y cerco mínimo del sitio de granjas
 sitio_m2=5.1,                 # plataforma y cerco por m2 de galpón
 molino_harina=(3470.26+3119.85+1000)*1.15,   # molino de martillos y mezcladora vertical, sin peletizadora (precio publicado sin verificar)
 sala_avicola=6000.0,          # faena avícola básica con frío chico
 sala_cerdo=23000.0,           # sala de despiece y chacinados con contingencia
 flete_extra=4800.0,           # flete contratado por 1.000 consumidores y año, por encima del transporte ya incluido
 camion=28000.0,
 til_agua=1500.0,              # m3 por hectárea de espejo y por mes seco: 5 mm por día de evaporación e infiltración
 pv_existencias=2000.0,        # existencias de un punto de venta
 f_ciclo=0.6)                  # parte del costo de un ciclo inmovilizada en promedio
CICLO = dict(POC=45, POB=45, CEC=180, CEE=120, CEB=120, GAC=30, GAB=30, TIL=210, PRE=60, QUE=10, CHA=10, MAN=30)
NUEVAS = ('POB', 'CEE', 'CEB', 'GAB', 'FLE')
for a, base in (('POB', 'POC'), ('CEE', 'CEC'), ('CEB', 'CEC'), ('GAB', 'GAC'), ('FLE', 'MAN')):
    if a not in A:
        A[a] = copy.deepcopy(A[base]); S.AK.append(a); FAM[a] = a; S.FAMK.append(a); G0[a] = 1; UB[a] = UB[base]; S.PASO6[a] = S.PASO6.get(base, 1)
A['POB']['n'] = 'Pollos parrilleros con balanceado comprado'; A['CEE']['n'] = 'Engorde de cerdos con lechón comprado y alimento propio'
A['CEB']['n'] = 'Engorde de cerdos con lechón y balanceado comprados'; A['GAB']['n'] = 'Gallinas ponedoras con balanceado comprado'
A['FLE']['n'] = 'Camión propio en lugar de flete contratado'; A['FLE']['u'] = '1.000 consumidores'; S.PASO6['FLE'] = 0.05; UB['FLE'] = 15; UB['CEC'] = 600; UB['CEE'] = 600; UB['CEB'] = 600
if 'SALm' not in FIX: S.FK.append('SALm')
WCU = {}
INVB = {}
WAT0 = {q: WAT[q]['m3mes'] for q in WAT}
def escenario11(tec, precio, bosque=False, til_agua=None, pedidos=False, **kw):
    v10.escenario10(tec, precio, bosque, **kw)
    for q in WAT: WAT[q]['m3mes'] = WAT0[q]
    if not INVB: INVB.update({a: A[a]['inv'] for a in ('PV', 'CHA', 'MAN', 'QUE', 'PRE', 'TIL')})   # inversiones que los escenarios anteriores no reponen
    for a, v in INVB.items(): A[a]['inv'] = v
    leg = v9.LEG[tec]; fc = 1.10 if tec == 'con' else 1.0; pb = dict(prudente=0.90, central=0.825, favorable=0.75)[leg]; pm = G['p_maiz_c']
    pp = dict(prudente=2.00, central=1.90, favorable=1.80)[leg] + 5.85
    # ---- cerdo de ciclo completo con el presupuesto de alimento de las dietas
    f = P11['alim_ciclo'] / 281.4
    A['CEC']['maiz'] = 1980 * f; A['CEC']['cost'] = 10*fc*(f*(69*v82.P_SOYA + 14.4*v82.P_NUC) + 14.5 + 8 + 5)
    # ---- alternativas modulares
    A['POB'].update(maiz=0.0, cost=100*pb + fc*(435*P11['bal_pollo'] + 15 + 5), out=dict(A['POC']['out']), jor=A['POC']['jor'], inv=200.0)
    fe = P11['alim_engorde'] / 281.4
    A['CEE'].update(maiz=1980*fe, cost=10*fc*(P11['lechon'] + fe*(69*v82.P_SOYA + 14.4*v82.P_NUC) + 14.5 + 8 + 5), jor=A['CEC']['jor']/1.3, inv=A['CEC']['inv']*0.6, out=dict(cerdo=735))
    A['CEB'].update(maiz=0.0, cost=10*fc*(P11['lechon'] + P11['alim_engorde']*P11['bal_cerdo'] + 14.5 + 8 + 5), jor=A['CEC']['jor']/1.3, inv=A['CEC']['inv']*0.6, out=dict(cerdo=735))
    A['GAB'].update(maiz=0.0, cost=67*pp + fc*(3650*P11['bal_ponedora'] + 30 + 88), out=dict(A['GAC']['out']), jor=A['GAC']['jor'], inv=A['GAC']['inv'])
    A['FLE'].update(land=(None, 0), maiz=0.0, cost=-P11['flete_extra'], jor=0.0, inv=0.0, invj=0, agua=0.0, out={}, ramp=[1], N=0)
    A['PV']['cost'] = v9.val('pv_costo', tec) + P11['flete_extra']
    if pedidos:                                              # distribución por pedidos sin local: un repartidor, flete, frío y administración
        A['PV']['cost'] = 7800 + 7800 + 1200 + 1200 + 3000; A['PV']['inv'] = 2000
    # ---- inversiones fijas partidas
    FIX['SIT']['c'] = P11['sitio_fijo']; FIX['SIT']['req'] = ['CEC', 'POC', 'GAC', 'POB', 'CEE', 'CEB', 'GAB']; FIX['CAM']['req'] = list(FIX['SIT']['req']); FIX['BOD']['req'] = ['ARR'] + FIX['SIT']['req']
    FIX['MOL2']['c'] = round(P11['molino_harina'] * (25/18.0 if tec == 'con' else 1.0)); FIX['MOL2']['req'] = ['CEC', 'POC', 'GAC', 'CEE']
    FIX['SALm'] = dict(n='Faena avícola básica con frío chico', c=P11['sala_avicola'], req=['POC', 'POB'], vida=FIX['SALA'].get('vida', 15))
    FIX['SALA']['req'] = ['CHA']; FIX['FRIO']['req'] = ['FLE']; FIX['FRIO']['c'] = P11['camion']
    m2 = dict(POC=2.0, POB=2.0, CEC=7.9, CEE=7.9*0.6, CEB=7.9*0.6, GAC=16.7, GAB=16.7)
    for a in ('CEE', 'CEB'): A[a]['land'] = ('GRJ', 0.00079*0.6)
    for a, m in m2.items(): A[a]['inv'] = A[a]['inv'] + P11['sitio_m2']*m
    # ---- agua de los estanques
    A['TIL']['agua'] = P11['til_agua'] if til_agua is None else til_agua
    # ---- capital de trabajo dentro de la inversión de cada unidad: se paga al sumar la unidad
    WCU.clear()
    for a, dias in CICLO.items():
        w = (A[a]['cost'] + A[a].get('maiz', 0)*pm) * dias/365.0 * P11['f_ciclo'] + A[a].get('maiz', 0)*pm/12.0
        if a == 'PRE': w += 1000 * (PROD['canap']['s2'] or 0) / 12.0   # cobro a 30 días de la caña curada
        WCU[a] = w
    WCU['PV'] = P11['pv_existencias']
    for a, w in WCU.items(): A[a]['inv'] = A[a]['inv'] + w

def extra11(piso=True):
    def f(lp, b, Lx, add):
        v10.extra10(piso)(lp, b, Lx, add)
        for y in range(ND):                                  # el camión propio no reemplaza más flete que el de los puntos de venta
            e = Lx('FLE', y); Lx('PV', y, -1.0, e); lp.con(e, hi=0.0)
    return f

def modelo11(K=None, piso=True, tlim=80, **kw):
    m = v10.modelo10(K, piso, tlim); m['extra'] = extra11(piso); m.update(kw); return m

CONS = dict(leche='QUE', cana='PRE', cerdo='CHA')
def ajustar(pl):
    """Existencias: ninguna planta procesa más insumo propio del que hay. Si falta, la unidad pasa al año siguiente."""
    pl = copy.deepcopy(pl); movs = 0
    cap = dict(LAND)                                         # tierra: el redondeo no puede usar más superficie de la que existe
    for _ in range(12):
        use = {}
        for a in AK:
            cl, ha = A[a]['land']
            if cl and ha > 0: use.setdefault(cl, []).append((sum(pl['b'][a])*ha, a, ha))
        over = [(cl, sum(u for u, _, _ in v) - cap[cl], v) for cl, v in use.items() if cl in cap and sum(u for u, _, _ in v) > cap[cl] + 1e-6]
        if not over: break
        cl, exc, v = over[0]; u, a, ha = max(v); red = exc/ha * 1.001; k = ND - 1
        while red > 1e-9 and k >= 0:
            t = min(red, pl['b'][a][k]); pl['b'][a][k] = round(pl['b'][a][k] - t, 4); red -= t; k -= 1
    for _ in range(80):
        d = simular(pl, detalle=True); mal = None
        for p, a in CONS.items():
            for y in range(ND):
                if d['prod'][p][y] < -0.5: mal = (p, a, y); break
            if mal: break
        if not mal: break
        p, a, y = mal; red = min(-d['prod'][p][y] / (-A[a]['out'][p]) * 1.03 + 1e-3, float(sum(pl['b'][a][:y+1]))); r = red; k = y
        while r > 1e-9 and k >= 0:
            t = min(r, pl['b'][a][k]); pl['b'][a][k] = round(pl['b'][a][k] - t, 4); r -= t; k -= 1
        if y + 1 < ND: pl['b'][a][y+1] = round(pl['b'][a][y+1] + red, 4)
        movs += 1
    pl['ajustes'] = movs
    return pl

def medir11(pl):
    r = v10.medir(pl); d = simular(pl, detalle=True); R = d['R']; L = d['L']
    r['wc_incluido'] = float(sum(L[a][-1]*w for a, w in WCU.items() if a in L)); r['wc'] = 0.0
    r['primer_ingreso'] = int(2027 + next((i for i in range(NY) if R['ventas'][i] > 1000), NY-1))
    ac = np.cumsum(caja_mensual(pl, meses=180)['unidad']); neg = np.where(ac < 0)[0]
    r['meses_exposicion'] = int(neg.max() + 1) if len(neg) else 0
    r['acum10'] = float(np.sum(R['aporte'][:10])); r['caja_acum10'] = float(np.sum(R['caja_unidad'][:10]))
    r['milp'] = pl.get('milp'); r['ajustes'] = pl.get('ajustes', 0)
    return r

if __name__ == '__main__':
    fn = os.environ.get('RES', '/home/claude/v11/res.json'); tl = int(os.environ.get('TL', '80'))
    for arg in sys.argv[1:]:
        nom, tec, pre, K, fl = (arg.split(':') + ['-', ''])[:5]; fl = set(fl.split(',')) if fl else set(); t0 = time.time()
        escenario11(tec, pre, til_agua=(0.0 if 'tilagua0' in fl else None), pedidos=('pedidos' in fl))
        mk = {}
        if 'nopiso' in fl: mk['piso'] = False
        if 'aguaex' in fl:
            for q in WAT: WAT[q]['m3mes'] = 0.0
            mk['piso'] = False
        if 'noguadua' in fl:
            for a in GUA + ['PRE']: UB[a] = 0.0
        ubs = None
        if 'base' in fl: ubs = {a: UB[a] for a in ('POC', 'POB', 'CEC', 'CEE', 'CEB', 'GAC', 'GAB', 'PV')}; [UB.__setitem__(a, 0.0) for a in ubs]
        try:
            m = modelo11(None if K == '-' else float(K), tlim=tl, **mk)
            emp = [x for x in fl if x.startswith('emp')]
            if emp: m['obj'] = 'empleo'; m['van_aporte_min'] = float(emp[0][3:5])/100 * json.load(open(fn))[emp[0].split('@')[1]]['van']
            pl = ajustar(redondear(optimizar(m))); r = medir11(pl); r['plan'] = pl; r['arg'] = arg; r['seg'] = round(time.time()-t0)
            g = r['milp'] or {}
            print(nom, 'aporte', round(r['aporte']), f"{r['aporte']/4950:.1f}%", 'caja', round(r['caja']), 'econ', round(r['econ']), 'ext_mes', round(r['cap_mes']), 'mes', r['mes_min'], 'wc', round(r['wc_incluido']), 'inv1', round(r['inv1']), 'inv10', round(r['inv10']),
                  'jorc', round(r['jorc']), 'fte', round(r['fte'], 1), 'PV', round(r['pv'], 2), 'ingreso', r['primer_ingreso'], 'madura', r['madura'], 'acum10', round(r['acum10']), 'brecha', None if g.get('brecha') is None else round(g['brecha']*100, 1), 'aj', r['ajustes'], 'pruebas', r['pruebas'][:2], r['seg'], 's', flush=True)
            print('   L', {a: round(v, 2) for a, v in r['L'].items()}, 'fix', {k: v for k, v in r['fix'].items() if v is not None}, flush=True)
        except Exception as e:
            r = dict(noviable=True, arg=arg, error=repr(e)[:200]); print(nom, 'SIN SOLUCIÓN:', repr(e)[:150], flush=True)
        finally:
            if ubs: UB.update(ubs)
            if 'noguadua' in fl:
                for a in GUA + ['PRE']: UB[a] = 60 if a == 'PRE' else 30
        try: prev = json.load(open(fn))
        except Exception: prev = {}
        prev[nom] = r; json.dump(prev, open(fn, 'w'), indent=1)
