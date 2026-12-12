# -*- coding: utf-8 -*-
"""Versión 10 (10/12/2026): auditoría de la v9, doble contabilidad, empleo como objetivo, tope de capital sobre la caja de la explotación,
franja oficial del maíz, leche de la Costa ESPAC 2025 y correcciones de la auditoría. Amplía v9 sin borrar nada."""
import os, sys, json, numpy as np
import v8, v81, v82, v9, params9
from v9 import *
QQ100 = 45.359237                                            # kg por quintal de 100 libras
MAIZ = dict(con=19.61, cen=18.53, opt=17.45)                 # franja oficial MAG 2026, USD por quintal en bodega del vendedor (clase C)
LECHE_CON = 4.2                                              # ESPAC 2025, Costa (clase C)
F_POLLO = 0.96                                               # alimento del lote de 100 pollitos con 5 % de mortalidad frente al lote anterior (clase G)
F_CERDO = 310.0 / 281.4                                      # conversión global de granja de ciclo completo: 310 kg de alimento por cerdo vendido (clase D, a confirmar)
PRECIOS10 = ('loc', 'ref', 'est')                            # los niveles se muestran por separado; no se promedian
def escenario10(tec, precio, bosque=False, maiz=None, enpie=None, leche=None):
    v9.escenario9(tec, precio, bosque)
    leg = v9.LEG[tec]; fc = 1.10 if tec == 'con' else 1.0
    G['p_maiz_c'] = (maiz if maiz else MAIZ[tec]) / QQ100
    pb = dict(prudente=0.90, central=0.825, favorable=0.75)[leg]
    # lote de pollos: 100 pollitos ingresados, 5 % de mortalidad, 1,8 kg faenados
    A['POC']['out'] = dict(pollo=100 * (1 - v9.val('pollo_mort', tec)) * v9.val('pollo_kg', tec))
    A['POC']['maiz'] = 294 * F_POLLO
    A['POC']['cost'] = 100*pb + fc*(F_POLLO*(136*v82.P_SOYA + 22.6*v82.P_NUC) + 15 + 5)
    # cerdos de ciclo completo: alimento con conversión global de granja
    A['CEC']['maiz'] = 1980 * F_CERDO
    A['CEC']['cost'] = 10*fc*(F_CERDO*(69*v82.P_SOYA + 14.4*v82.P_NUC) + 10*29/20/10*10/10 + 14.5 - 14.5 + 8 + 5) if False else 10*fc*(F_CERDO*(69*v82.P_SOYA + 14.4*v82.P_NUC) + 14.5 + 8 + 5)
    if tec == 'con' or leche:
        lt = leche or LECHE_CON
        for a, r_ in RET.items():
            for z in (a, r_): A[z]['out'] = dict(A[z]['out'], leche=18980*lt/8)
    if enpie: PROD['cerdo']['s2'] = enpie * v8.LB / 0.75     # USD por libra en pie a kg de canal

def extra10(piso=True):
    def f(lp, b, Lx, add):
        v8.extra(lp, b, Lx, add)
        if piso:                                             # café y cacao aprobados: escala a 2036, el año de plantación queda libre
            lp.con(Lx('CAF', 9), lo=1.0); lp.con(Lx('CAC', 9), lo=1.75)
    return f

def modelo10(K=None, piso=True, tlim=100, **kw):
    m = modelo81({}); m['extra'] = extra10(piso); m['ub_hasta'] = {('CAF', 3): 1.0}; m['tlim'] = tlim
    if K is not None: m['K'] = K; m['K_caja'] = True
    m.update(kw); return m

# ---------------------------------------------------------------- pruebas automáticas de consistencia
def pruebas(pl, tol=1.0):
    d = simular(pl, detalle=True); R = d['R']; L = d['L']; err = []
    for p in PK:
        for y in range(NY):
            bal = d['prod'][p][y] - d['v1'][p][y] - d['v2'][p][y] - d['auto'][p][y] - d['desp'][p][y]
            if abs(bal) > tol + 1e-6*abs(d['prod'][p][y]): err.append(f'destino {p} año {y}: {bal:.1f}')
            if min(d['prod'][p][y], d['v1'][p][y], d['v2'][p][y], d['auto'][p][y], d['desp'][p][y]) < -tol: err.append(f'negativo {p} año {y}')
    # insumos intermedios: lo que consumen las plantas no supera lo producido
    for y in range(NY):
        for p in PK:
            cons = sum(-A[a]['out'][p] * L[a][y] * (A[a].get('ramp', [1])[-1]) for a in AK if A[a]['out'].get(p, 0) < 0)
            if cons > 0:
                bruto = sum(A[a]['out'][p] * L[a][y] for a in AK if A[a]['out'].get(p, 0) > 0)
                if cons > bruto * 1.02 + tol and y >= 12: err.append(f'insumo {p} año {y}: consume {cons:.0f} y produce {bruto:.0f}')
    cap = dict(LAND) if isinstance(LAND, dict) else {}
    use = {}
    for a in AK:
        cl, ha = A[a]['land']
        if cl: use[cl] = use.get(cl, 0) + L[a][-1]*ha
    for cl, u in use.items():
        if cl in cap and u > cap[cl] + 1e-6: err.append(f'tierra {cl}: usa {u:.2f} de {cap[cl]:.2f}')
    if (np.array(R['agua_dem']) > np.array(R['agua_disp']) + 1).any(): err.append('agua: demanda mayor que la disponible')
    ident = R['ventas'] - R['costos'] - R['mo_contratada'] - R['estructura'] - R['coord'] - R['inversion'] - R['reposicion'] - R['caja_unidad']
    if np.abs(ident).max() > tol: err.append('identidad de caja')
    if np.abs(R['caja_unidad'] + R['evitado'] - R['aporte']).max() > tol: err.append('identidad de aporte')
    return err

def medir(pl):
    d = simular(pl, detalle=True); R = d['R']; L = d['L']; reg = slice(15, 25); m = lambda q: float(np.mean(R[q][reg]))
    cm = caja_mensual(pl, meses=120); un = cm['unidad']; acu = np.cumsum(un)
    jm = np.array(d['jm'])[15]; cap = cap_hundido(); contr = np.maximum(jm - cap, 0)
    # capital de trabajo (clase G): costo en proceso por ciclo, existencias de maíz de 30 días y cobro a 30 días de las ventas al por mayor
    y = 16
    ciclo = dict(POC=45, CEC=180, GAC=30, TIL=210, PRE=60, QUE=7, CHA=7)
    wc = sum(L[a][y]*A[a]['cost']*ciclo[a]/365*0.5 for a in ciclo) + R['maiz_comp'][y]*G['p_maiz_c']/12 + sum(d['v2'][p][y]*(PROD[p]['s2'] or 0) for p in ('canap', 'cerdo', 'queso', 'tilapia', 'cacao'))/12
    return dict(caja=m('caja_unidad'), evitado=m('evitado'), aporte=m('aporte'), econ=m('economico'), ventas=m('ventas'), costos=m('costos'), mo=m('mo_contratada'),
                jor=m('jornales'), jorc=m('jor_contratados'), fte=m('jor_contratados')/250, fte_perm=float(contr.min()*12/250), fte_temp=float((contr.sum()-contr.min()*12)/250),
                cap_mes=float(-min(0.0, acu.min())), mes_min=int(np.argmin(acu))+1, cap_anual=float(-min(0.0, np.cumsum(R['caja_unidad']).min())), cap_aporte=float(-min(0.0, np.cumsum(R['aporte']).min())),
                wc=float(wc), inv10=float((R['inversion'][:10]+R['reposicion'][:10]).sum()), inv1=float(R['inversion'][0]), van=float(d['K']['van_aporte']), van_econ=float(d['K']['van_econ']),
                van_caja=float(sum(R['caja_unidad'][t]/1.1**t for t in range(NY))), tir_caja=v9.tir(list(R['caja_unidad'])), tir=v9.tir(list(R['aporte'])),
                madura=int(2027 + next((i for i in range(NY) if R['aporte'][i] >= 0.9*m('aporte')), NY-1)), rec=int(2027 + next((i for i in range(NY) if np.cumsum(R['caja_unidad'])[i] > 0 and i >= int(np.argmin(np.cumsum(R['caja_unidad'])))), NY-1)),
                agua_dem=m('agua_dem'), agua_disp=m('agua_disp'), maizc=m('maiz_comp'),
                L={a: float(L[a][-1]) for a in AK if L[a][-1] > 0}, pv=float(L['PV'][-1]), caja_ruta=[round(float(x)) for x in R['caja_unidad'][:12]], aporte_ruta=[round(float(x)) for x in R['aporte'][:12]],
                inv_ruta=[round(float(x)) for x in (R['inversion']+R['reposicion'])[:10]], fix=pl['fix'], wat=pl['wat'], pruebas=pruebas(pl))

if __name__ == '__main__':
    fn = os.environ.get('RES', '/home/claude/v10/res.json'); os.makedirs('/home/claude/v10', exist_ok=True)
    for arg in sys.argv[1:]:
        # formato: nombre:tec:precio:K(o -):extra  ; extra en {emp90, emp80, enpie125, aguaex, mloc}
        nom, tec, pre, K, ex = (arg.split(':') + ['-', '-'])[:5]
        kw = {}; mk = {}
        if ex == 'enpie125': kw['enpie'] = 1.25
        if ex == 'mloc': kw['maiz'] = 16.0
        escenario10(tec, pre, ex == 'bosque', **kw)
        if ex == 'aguaex':
            for q in WAT: WAT[q]['m3mes'] = 0.0
            mk['piso'] = False
        try:
            Kv = None if K == '-' else float(K) * 0.85
            m = modelo10(Kv, tlim=int(os.environ.get('TL', '100')), **mk)
            if ex.startswith('emp'):
                base = json.load(open(fn))[ex.split('@')[1]]['van']; m['obj'] = 'empleo'; m['van_aporte_min'] = float(ex[3:5])/100 * base
            pl = redondear(optimizar(m)); r = medir(pl); r['plan'] = pl; r['arg'] = arg
            print(nom, 'aporte', round(r['aporte']), f"{r['aporte']/4950:.1f}%", 'caja', round(r['caja']), 'econ', round(r['econ']), 'cap_mes', round(r['cap_mes']), 'cap_anual', round(r['cap_anual']), 'wc', round(r['wc']), 'inv1', round(r['inv1']), 'inv10', round(r['inv10']),
                  'jorc', round(r['jorc']), 'fte', round(r['fte'], 1), 'PV', r['pv'], 'madura', r['madura'], 'VAN', round(r['van']), 'pruebas', r['pruebas'][:3], flush=True)
            print('   L', {a: round(v, 2) for a, v in r['L'].items()}, flush=True)
            try: prev = json.load(open(fn))
            except Exception: prev = {}
            prev[nom] = r; json.dump(prev, open(fn, 'w'), indent=1)
        except Exception as e:
            print(nom, 'NO VIABLE o error:', repr(e)[:160], flush=True)
            try: prev = json.load(open(fn))
            except Exception: prev = {}
            prev[nom] = dict(noviable=True, arg=arg, error=repr(e)[:200]); json.dump(prev, open(fn, 'w'), indent=1)
