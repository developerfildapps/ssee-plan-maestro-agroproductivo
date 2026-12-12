# -*- coding: utf-8 -*-
"""Versión 12 (11/12/2026). Amplía v11 sin borrarla: dietas factibles dentro del modelo, administración escalable, caja al cierre de cada
trimestre dentro del optimizador, horizonte de decisiones hasta 2040, venta por pedidos como canal, piloto antes del bloque comercial,
lechones como actividad. Cada corrida se ejecuta en un proceso propio (ver corre12.py)."""
import os, sys, json, copy, time
os.environ.setdefault('SSEE_ND', '14')
import numpy as np
import sistema6 as S6
import v11
from v11 import *
from scipy.optimize import linprog
ND = S6.ND; HO = S6.HO
# ------------------------------------------------------------------ parámetros nuevos de la versión 12 (clase entre paréntesis)
P12 = dict(
 aceite=dict(con=1.45, cen=1.25, opt=1.05),      # aceite crudo de palma puesto en finca, USD/kg (G; crudo a USD 1,02 en enero de 2026, clase E)
 polvillo=dict(con=0.30, cen=0.25, opt=0.20),    # polvillo de arroz, USD/kg (G, sin cotización)
 carbonato=0.12,                                  # carbonato de calcio, USD/kg (G)
 preinicio=1.20,                                  # preiniciador de lechones comprado, USD/kg (G)
 adm_jornal=23940.0/250.0,                        # costo de un jornal administrativo: administrador relevado a USD 1.500 por mes más 33 % (E y G)
 adm_fijo=36.0, adm_frac=0.02, adm_orden=100.0,   # jornales administrativos: 3 por mes más 2 % de los jornales; la Orden cubre los primeros 100 (G)
 piloto=2000.0,                                   # pérdida neta máxima de las pruebas piloto si se vende a precio de referencia (G)
 lechon_venta=55.0, lechon_tope=30.0,             # lechón destetado: extremo bajo del relevado (E); tope de 300 por año (G)
 pollo_mayor=1.15, flete_compra=0.10, faena_cerdo=8.0, madres_tope=10.0, cerdos_tope=110.0,   # pollo faenado al por mayor USD/lb (G, a partir del pollo en pie oficial de 0,66 a 0,78); flete de compra USD/kg (G); topes de traspatio comercial de la Resolución 0287 (C)
 chac_mezcla=3.30,                                # chacinados: 70 % longaniza a USD 2,75 y 30 % chorizo artesanal a USD 4,50 la libra (E: Portoviejo y Guayaquil, octubre a diciembre de 2026)
 mercado=5.0,                                    # consumidores equivalentes alcanzables por todos los canales, en miles (G): 30 % de la parroquia y 8 % de la ciudad de Jipijapa
 # venta por pedidos con entrega en puntos comunitarios, por cada 1.000 consumidores (todo G salvo combustible)
 ped=dict(hogar=4.0, kg_cons=42.0, min_pedido=2.0, min_armado=4.0, pedidos_punto=40.0, km_ruta=80.0, usd_km=0.081+0.06+0.10, hielo_ruta=5.0,
          bolsa=0.10, merma=0.03, jor_capt=52.0, jor_fact=26.0, com=300.0, inv=2000.0, existencias=2000.0, ventas=180300.0))
REQ = dict(  # especie, EM kcal/kg, proteína %, lisina digestible %, calcio %, fibra máx %, polvillo máx, aceite máx, núcleo
 pollo_inicio=('a', 2975, 22.0, 1.28, 0.95, 4.0, 0.00, 0.05, 0.05), pollo_crecimiento=('a', 3050, 20.0, 1.15, 0.85, 4.0, 0.05, 0.05, 0.05), pollo_terminacion=('a', 3100, 18.5, 1.03, 0.78, 4.5, 0.08, 0.05, 0.05),
 ponedora=('a', 2750, 16.5, 0.75, 3.80, 5.0, 0.10, 0.04, 0.05), cerdo_crecimiento=('c', 3250, 17.0, 0.90, 0.65, 5.5, 0.15, 0.05, 0.04), cerdo_engorde=('c', 3200, 14.5, 0.70, 0.55, 6.0, 0.20, 0.05, 0.04),
 cerda_gestacion=('c', 3000, 13.0, 0.50, 0.75, 8.0, 0.25, 0.03, 0.04), cerda_lactacion=('c', 3250, 17.5, 0.90, 0.80, 5.0, 0.10, 0.05, 0.04))
def dietas(tec, pm):
    """Dieta de mínimo costo por etapa con requerimientos obligatorios. Devuelve costo por kg, parte de maíz y costo del resto."""
    ps = v82.P_SOYA; pn = v82.P_NUC
    ING = dict(maiz=(3350, 3300, 8.0, 0.20, 0.02, 2.2, pm), soya=(2300, 3250, 46.0, 2.55, 0.30, 4.0, ps), polvillo=(2500, 2900, 12.5, 0.45, 0.08, 8.0, P12['polvillo'][tec]),
               aceite=(8800, 8300, 0.0, 0.0, 0.0, 0.0, P12['aceite'][tec]), nucleo=(0, 0, 0.0, 2.0, 16.0, 0.0, pn), carbonato=(0, 0, 0.0, 0.0, 38.0, 0.0, P12['carbonato']))
    K = list(ING); out = {}
    for d, (esp, em, pb, lys, ca, fb, pol, ace, nuc) in REQ.items():
        ie = 0 if esp == 'a' else 1
        Aub = [[-ING[k][ie] for k in K], [-ING[k][2] for k in K], [-ING[k][3] for k in K], [-ING[k][4] for k in K], [ING[k][5] for k in K]]; bub = [-em, -pb, -lys, -ca, fb]
        Aeq = [[1.0]*len(K), [1.0 if k == 'nucleo' else 0.0 for k in K]]; beq = [1.0, nuc]
        bd = [(0, dict(polvillo=pol, aceite=ace, carbonato=0.10).get(k, 1.0)) for k in K]
        r = linprog([ING[k][6] for k in K], A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=bd)
        if not r.success: raise RuntimeError('dieta no factible: ' + d)
        x = dict(zip(K, r.x)); out[d] = dict(costo=float(r.fun), maiz=float(x['maiz']), resto=float(r.fun - x['maiz']*pm), mezcla={k: round(float(v)*100, 1) for k, v in x.items()},
                                             em=float(sum(x[k]*ING[k][ie] for k in K)), pb=float(sum(x[k]*ING[k][2] for k in K)), lys=float(sum(x[k]*ING[k][3] for k in K)))
    return out
PRES = dict(pollo=dict(pollo_inicio=97.5*0.30, pollo_crecimiento=96*1.25, pollo_terminacion=434.0 - 97.5*0.30 - 96*1.25),   # kg por lote de 100 pollitos
            cerdo=dict(cerda_gestacion=2.4*300/22 + 3.0, cerda_lactacion=5.5*65/22, cerdo_crecimiento=22.0 + (60-25)*2.5, cerdo_engorde=(100-60)*3.1),  # kg por cerdo vendido, sin preiniciador
            engorde=dict(cerdo_crecimiento=20.0 + (60-25)*2.5, cerdo_engorde=(100-60)*3.1 + 23.5), preinicio=8.0, mort_cerdo=1.03)
INVB12 = {}
BLOQUE = ['POC', 'POB', 'CEC', 'CEE', 'CEB', 'GAC', 'GAB', 'PV', 'PD', 'CHA', 'MAN', 'FLE', 'LEC', 'POX', 'CEX']
for a, base in (('PD', 'PV'), ('LEC', 'CEC'), ('POX', 'MAN'), ('CEX', 'MAN')):
    if a not in A:
        A[a] = copy.deepcopy(A[base]); S.AK.append(a); FAM[a] = a; S.FAMK.append(a); G0[a] = 1; UB[a] = UB[base]; S.PASO6[a] = S.PASO6.get(base, 1)
A['POX']['n'] = 'Pollo faenado comprado a terceros habilitados'; A['POX']['u'] = '171 kg'; A['CEX']['n'] = 'Cerdo en pie comprado y faenado en camal'; A['CEX']['u'] = '10 cerdos'
A['PD']['n'] = 'Venta por pedidos con entrega en puntos comunitarios'; A['LEC']['n'] = 'Lechones destetados para la venta'; A['LEC']['u'] = '10 lechones'
if 'lechon' not in PROD: PROD['lechon'] = dict(n='Lechón destetado', u='cabeza', dem=0, pa=0, s1=(0, 0), s2=P12['lechon_venta']); S.PK.append('lechon')
if 'PIL' not in FIX: S.FK.append('PIL')
# Histórico (11/12/2026): la Orden eliminó la venta por pedidos individuales. Con escenario13(comercial=True) su tope es 0,
# los planes valuados la ponen en cero y la venta sale de comercial17. Se conserva para reproducir las versiones anteriores.
def ped_costo(n_mil=1.0, modalidad='puntos', km_ruta=None):
    """Costo anual y jornales de la venta por pedidos para n_mil miles de consumidores. Sirve al modelo y a las curvas por volumen."""
    p = P12['ped']; pedidos = n_mil*1000/p['hogar']                      # pedidos por semana
    j_toma = pedidos*p['min_pedido']/60/8*52; j_arma = pedidos*p['min_armado']/60/8*52
    km = p['km_ruta'] if km_ruta is None else km_ruta
    if modalidad == 'puntos': rutas = np.ceil(pedidos/(p['pedidos_punto']*6))
    elif modalidad == 'domicilio': rutas = np.ceil(pedidos/25.0)
    elif modalidad == 'retiro': rutas = 0.0
    else: rutas = np.ceil(pedidos/(p['pedidos_punto']*6))
    j_rep = rutas*52*(1.0 if modalidad != 'retiro' else 0.0); usd_rep = rutas*52*(km*p['usd_km'] + p['hielo_ruta'])
    jor = j_toma + j_arma + j_rep + (p['jor_capt'] + p['jor_fact'])*max(n_mil, 0.25)
    usd = pedidos*52*p['bolsa'] + usd_rep + p['merma']*p['ventas']*n_mil + p['com']
    return dict(jor=float(jor), usd=float(usd), rutas=float(rutas), pedidos=float(pedidos), total_pago=float(usd + jor*G['jornal']))
def escenario12(tec, precio, canal='local', bosque=False, adm=1.0, ped_f=1.0, chac=None, pollo=None, cerdo=None, jornales_orden=None, mortalidad=None, compra=False, mercado=None, pollo_mayor=None, **kw):
    if mercado is not None: P12['mercado'] = mercado
    if pollo_mayor is not None: P12['pollo_mayor'] = pollo_mayor
    v11.escenario11(tec, precio, bosque, **kw)
    S6.CANALES[:] = ['PV', 'PD']
    if not INVB12: INVB12.update({a: A[a]['inv'] for a in ('MAN',)})
    pm = G['p_maiz_c']; fc = 1.10 if tec == 'con' else 1.0; leg = v9.LEG[tec]; pb = dict(prudente=0.90, central=0.825, favorable=0.75)[leg]
    # ---- nutrición: la dieta factible es obligatoria; el costo sale de la dieta de mínimo costo por etapa
    D = dietas(tec, pm); G['dietas'] = D
    def alim(pres, f=1.0):
        return (sum(kg*D[d]['maiz'] for d, kg in pres.items())*f, sum(kg*D[d]['resto'] for d, kg in pres.items())*f, sum(pres.values())*f)
    mz, rs, kg = alim(PRES['pollo'], fc); mm = 1.0 if mortalidad is None else mortalidad
    wc_old = {a: v11.WCU.get(a, 0.0) for a in ('POC', 'CEC', 'CEE', 'POB', 'CEB')}
    A['POC'].update(maiz=mz, cost=100*pb + rs + fc*20)
    A['POC']['out'] = {'pollo': 171.0*mm}; A['POB']['out'] = {'pollo': 171.0*mm}
    mz, rs, kg = alim(PRES['cerdo'], PRES['mort_cerdo']*fc)
    A['CEC'].update(maiz=10*mz, cost=10*(rs + fc*(PRES['preinicio']*P12['preinicio'] + 14.5 + 8 + 5)))
    mz, rs, kg = alim(PRES['engorde'], PRES['mort_cerdo']*fc)
    A['CEE'].update(maiz=10*mz, cost=10*(rs + fc*(P11['lechon'] + 14.5 + 8 + 5)))
    A['CEB']['cost'] = 10*fc*(P11['lechon'] + kg/fc*P11['bal_cerdo'] + 14.5 + 8 + 5)
    for a in ('POC', 'CEC', 'CEE', 'CEB'):                    # el capital de trabajo sigue al costo corregido
        w = (A[a]['cost'] + A[a].get('maiz', 0)*pm) * v11.CICLO[a]/365.0 * P11['f_ciclo'] + A[a].get('maiz', 0)*pm/12.0
        A[a]['inv'] += w - wc_old[a]; v11.WCU[a] = w
    # ---- lechones para la venta: la parte de cría del ciclo completo
    cria = dict(cerda_gestacion=PRES['cerdo']['cerda_gestacion'], cerda_lactacion=PRES['cerdo']['cerda_lactacion'])
    mz, rs, kg = alim(cria, fc)
    A['LEC'].update(maiz=10*mz, cost=10*(rs + fc*(PRES['preinicio']*P12['preinicio'] + 6.0)), jor=A['CEC']['jor']*0.4, out={'lechon': 10.0}, land=('GRJ', 0.00079*0.4), agua=A['CEC'].get('agua', 0)*0.4, ramp=[1])
    A['LEC']['inv'] = (A['CEC']['inv'] - v11.WCU['CEC']) * 0.4 + (A['LEC']['cost'] + 10*mz*pm) * 60/365.0; UB['LEC'] = P12['lechon_tope']; S.PASO6['LEC'] = 1
    PROD['lechon']['s2'] = P12['lechon_venta']
    # ---- producto comprado a terceros para vender o procesar: no usa tierra ni granja; inmoviliza una semana de compra
    for a, out, costo in (('POX', {'pollo': 171.0}, 171.0*(P12['pollo_mayor']*v9.LBK + P12['flete_compra'])), ('CEX', {'cerdo': 735.0}, 10*(216.0*PROD['cerdo']['s2']*0.75/v9.LBK/ (PROD['cerdo']['s2']*0.75/v9.LBK) * 1.0) if False else 10*(216.0*1.00 + P12['faena_cerdo']) + 735.0*P12['flete_compra'])):
        A[a].update(land=(None, 0), maiz=0.0, cost=costo, jor=0.3, inv=costo*7/365.0, invj=0, agua=0.0, out=dict(out), ramp=[1], N=0, fert=0); A[a]['mes'] = np.array([1/12.0]*12)
        UB[a] = (3000.0 if a == 'POX' else 600.0) if compra else 0.0; S.PASO6[a] = 1; v11.WCU[a] = costo*7/365.0
    # ---- administración escalable en lugar del umbral de 1.750 jornales
    G['coord_umbral'] = 1e12; G['adm_jornal'] = P12['adm_jornal']*adm; G['adm_fijo'] = P12['adm_fijo']; G['adm_frac'] = P12['adm_frac']; G['adm_orden'] = P12['adm_orden']
    # ---- canales
    pc = ped_costo(1.0)
    A['PD'].update(land=(None, 0), maiz=0.0, cost=pc['usd']*ped_f, jor=pc['jor']*ped_f, inv=P12['ped']['inv'] + P12['ped']['existencias'], invj=0, agua=0.0, out={}, ramp=list(A['PV']['ramp']), N=0)
    A['PD']['mes'] = np.array([1/12.0]*12); UB['PD'] = P12['mercado'] if canal in ('pedidos', 'mixto') else 0.0; UB['PV'] = P12['mercado'] if canal in ('local', 'mixto') else 0.0
    if canal == 'mixto': UB['PD'] = 4.0
    v11.WCU['PD'] = P12['ped']['existencias']
    for k in ('SIT', 'CAM', 'BOD'):
        if 'LEC' not in FIX[k]['req']: FIX[k]['req'] = list(FIX[k]['req']) + ['LEC']
    if 'LEC' not in FIX['MOL2']['req']: FIX['MOL2']['req'] = list(FIX['MOL2']['req']) + ['LEC']
    FIX['PIL'] = dict(n='Pruebas piloto comercial y productiva', c=P12['piloto'], req=[a for a in BLOQUE if a != 'LEC'], vida=99)
    # ---- precios independientes y disponibilidad de la Orden
    LBK = v9.LBK
    if pollo is not None: PROD['pollo']['s1'] = (PROD['pollo']['s1'][0], pollo*LBK); PROD['pollo']['pa'] = pollo*LBK
    if cerdo is not None: PROD['cerdo']['s1'] = (PROD['cerdo']['s1'][0], cerdo*0.85*LBK)
    if chac is None and precio == 'loc': chac = P12['chac_mezcla']
    if chac is not None: PROD['chac']['pa'] = chac*LBK
    if chac is not None: PROD['chac']['s1'] = (PROD['chac']['s1'][0], chac*LBK)
    G['sunk_frac'] = 1.0 if jornales_orden is None else jornales_orden; G['obra_frac'] = 1.0 if jornales_orden is None else jornales_orden
def extra12(piso=True, cerdo_com=False):
    def f(lp, b, Lx, add):
        v11.extra11(piso)(lp, b, Lx, add)
        for y in range(ND):
            e = Lx('PV', y); Lx('PD', y, 1.0, e); lp.con(e, hi=P12['mercado'])
            if not cerdo_com:                                 # Resolución 0287: sin excepción por barreras, la granja porcina junto a la avícola queda en traspatio comercial
                e = Lx('CEC', y, 0.5); Lx('LEC', y, 0.5, e); lp.con(e, hi=P12['madres_tope'])
                e = Lx('CEC', y, 5.5); Lx('LEC', y, 0.5, e); Lx('CEE', y, 3.3, e); Lx('CEB', y, 3.3, e); lp.con(e, hi=P12['cerdos_tope'])
    return f
def modelo12(K=None, piso=True, tlim=60, obj='van', piloto=True, cerdo_com=False, **kw):
    m = v10.modelo10(None, piso, tlim); m['extra'] = extra12(piso, cerdo_com); m['sin_coord'] = True
    uh = dict(m.get('ub_hasta') or {})
    if piloto:
        for a in BLOQUE: uh[(a, 0)] = 0.0                     # 2027 es el año de las pruebas: el bloque comercial empieza en 2028
        m['fix_desde'] = {k: 1 for k in ('SIT', 'CAM', 'MOL2', 'SALA', 'SALm', 'FRIO', 'TOS')}
    m['ub_hasta'] = uh
    if K is not None: m['K'] = K; m['K_caja'] = True; m['K_mes'] = True
    else: m['K'] = 1e9
    df = 1/(1.1)**np.arange(1, S6.NY+1)
    if obj == 'regimen': m['wobj'] = [1e-3*df[y] for y in range(HO-1)] + [1.0]
    elif obj == 'ac5': m['wobj'] = [1.0]*5 + [1e-2*df[y] for y in range(5, HO)]
    elif obj == 'caja': m['obj'] = 'caja'
    elif obj == 'empleo': m['obj'] = 'empleo'
    m.update(kw); return m
CONS = dict(leche='QUE', cana='PRE', cerdo='CHA')
def medir12(pl):
    d = simular(pl, detalle=True); R = d['R']; L = d['L']; reg = slice(15, 25); un = np.array(caja_mensual(pl, meses=240)['unidad']); ac = np.cumsum(un)
    ap = np.array(R['aporte'], float); cj = np.array(R['caja_unidad'], float); neg = np.where(ac < -1)[0]
    df = 1/(1.1)**np.arange(1, S6.NY+1); adm_j = np.array([G['adm_fijo'] + G['adm_frac']*t for t in R['jornales']])
    r = dict(aporte=float(ap[reg].mean()), caja=float(cj[reg].mean()), evitado=float(np.mean(R['evitado'][reg])), econ=float(np.mean(R['economico'][reg]) - G['jornal']*np.minimum(adm_j, G['adm_orden'])[reg].mean()),
             ext=float(-min(0.0, ac.min())), mes_ext=int(np.argmin(ac))+1, meses_neg=int(neg.max()+1) if len(neg) else 0, bruto=float(-np.minimum(un, 0)[:int(np.argmin(ac))+1].sum()),
             inv1=float(R['inversion'][0]), inv10=float(np.sum(R['inversion'][:10])), jor=float(np.mean(R['jornales'][reg])), jorc=float(np.mean(R['jor_contratados'][reg])),
             adm_j=float(adm_j[reg].mean()), adm_usd=float(np.mean(R['coord'][reg])), ventas=float(np.mean(R['ventas'][reg])),
             van=float((ap*df).sum()), van_caja=float((cj*df).sum()), ac3=float(ap[:3].sum()), ac5=float(ap[:5].sum()), ac10=float(ap[:10].sum()), cj5=float(cj[:5].sum()), cj10=float(cj[:10].sum()),
             primer_ingreso=int(2027 + next((i for i in range(S6.NY) if R['ventas'][i] > 1000), 24)), primer_flujo=int(2027 + next((i for i in range(S6.NY) if cj[i] > 0), 24)),
             primer_transferible=int(2027 + (neg.max()+1)//12) if len(neg) else 2027,
             anio60=next((int(2027+i) for i in range(S6.NY) if ap[i] >= 0.60*R['gasto_com'][i]), None), anio75=next((int(2027+i) for i in range(S6.NY) if ap[i] >= 0.75*R['gasto_com'][i]), None), anio100=next((int(2027+i) for i in range(S6.NY) if ap[i] >= R['gasto_com'][i]), None),
             gasto=float(np.mean(R['gasto_com'][reg])), gasto_serie=[round(float(x), 2) for x in R['gasto_com']], pers_serie=[round(float(x), 4) for x in S6.personas()], evitado_serie=[round(float(x), 2) for x in R['evitado']],
             madura=next((int(2027+i) for i in range(S6.NY) if ap[i] >= 0.95*ap[reg].mean()), None),
             L={a: float(L[a][-1]) for a in L if L[a][-1] > 1e-6}, fix={k: (None if v is None else int(2027+v)) for k, v in pl['fix'].items()}, wat={k: (None if v is None else int(2027+v)) for k, v in pl['wat'].items()},
             ap=[round(float(x)) for x in ap], cj=[round(float(x)) for x in cj], mensual=[round(float(x)) for x in un], emp=float(np.mean(R['jor_contratados'][reg]))/250.0 + float(max(0.0, adm_j[reg].mean() - G['adm_orden']))/250.0)
    pr = []
    for p, a in CONS.items():
        m_ = min(d['prod'][p][:ND+2])
        if m_ < -0.5: pr.append(f'existencias {p} {m_:.0f}')
    for cl, av in LAND.items():
        u = max(sum(L[a][y]*A[a]['land'][1] for a in L if A[a]['land'][0] == cl) for y in range(ND))
        if u > av + 5e-3: pr.append(f'tierra {cl} {u:.2f} de {av:.2f}')
    if max(np.array(R['agua_dem']) - np.array(R['agua_disp'])) > 1.0: pr.append('agua')
    r['pruebas'] = pr; return r
def ajustar12(pl):
    pl = copy.deepcopy(pl); cap = dict(LAND)
    for _ in range(20):
        use = {}
        for a in AK:
            cl, ha = A[a]['land']
            if cl and ha > 0: use.setdefault(cl, []).append((sum(pl['b'][a])*ha, a, ha))
        over = [(cl, sum(u for u, _, _ in v) - cap[cl], v) for cl, v in use.items() if cl in cap and sum(u for u, _, _ in v) > cap[cl] + 1e-6]
        if not over: break
        cl, exc, v = over[0]; u, a, ha = max(v); red = exc/ha*1.001; k = ND-1
        while red > 1e-9 and k >= 0:
            t = min(red, pl['b'][a][k]); pl['b'][a][k] = round(pl['b'][a][k]-t, 4); red -= t; k -= 1
    for _ in range(120):
        d = simular(pl, detalle=True); mal = None
        for p, a in CONS.items():
            for y in range(ND):
                if d['prod'][p][y] < -0.5: mal = (p, a, y); break
            if mal: break
        if not mal: break
        p, a, y = mal; red = min(-d['prod'][p][y]/(-A[a]['out'][p])*1.03 + 1e-3, float(sum(pl['b'][a][:y+1]))); r = red; k = y
        while r > 1e-9 and k >= 0:
            t = min(r, pl['b'][a][k]); pl['b'][a][k] = round(pl['b'][a][k]-t, 4); r -= t; k -= 1
        if y+1 < ND: pl['b'][a][y+1] = round(pl['b'][a][y+1]+red, 4)
    return pl
def correr(spec):
    """spec: dict(nombre, tec, precio, canal, K, obj, tl, esc={...}, mod={...}, flags=[...]). Devuelve el resultado medido."""
    t0 = time.time(); fl = set(spec.get('flags', []))
    escenario12(spec.get('tec', 'cen'), spec.get('precio', 'loc'), spec.get('canal', 'local'), **spec.get('esc', {}))
    mk = dict(spec.get('mod', {}))
    if 'aguaex' in fl:
        for q in WAT: WAT[q]['m3mes'] = 0.0
    if 'noguadua' in fl: PROD['canap']['s2'] = None; UB['PRE'] = 0.0
    if 'canacruda' in fl: UB['PRE'] = 0.0
    if 'base' in fl:
        for a in BLOQUE: UB[a] = 0.0
    if 'chica' in fl:
        for a in ('PV', 'PD'): UB[a] = 1.0
    K = spec.get('K'); Kef = K; best = None; hist = []
    for it in range(3 if (K is not None and spec.get('iter')) else 1):
        m = modelo12(Kef, tlim=spec.get('tl', 60), obj=spec.get('obj', 'van'), piso=('nopiso' not in fl) and ('aguaex' not in fl), piloto=('sinpiloto' not in fl), cerdo_com=('cerdocom' in fl), **mk)
        try: pl = ajustar12(redondear(optimizar(m)))
        except RuntimeError as e:
            hist.append(dict(K=Kef, error=str(e)[:80])); break
        r = medir12(pl); r['plan'] = pl; r['milp'] = pl.get('milp'); hist.append(dict(K=Kef, ext=r['ext'], aporte=r['aporte'], brecha=(pl.get('milp') or {}).get('brecha')))
        if K is None or r['ext'] <= K + 1.0 or not spec.get('iter'):
            best = r; break
        Kef = Kef * K / r['ext'] * 0.995                      # el optimizador mira el cierre de trimestre; si el mes a mes se pasa, se ajusta el tope y se repite
    if best is None: return dict(nombre=spec['nombre'], noviable=True, hist=hist, spec=spec, seg=round(time.time()-t0))
    best.update(nombre=spec['nombre'], spec=spec, hist=hist, seg=round(time.time()-t0)); return best
if __name__ == '__main__':
    spec = json.loads(sys.argv[1]); out = sys.argv[2]
    r = correr(spec); json.dump(r, open(os.path.join(out, spec['nombre'] + '.json'), 'w'))
    if r.get('noviable'): print(spec['nombre'], 'SIN PLAN', r['hist'], r['seg'], 's', flush=True)
    else: print(spec['nombre'], 'aporte', round(r['aporte']), f"{r['aporte']/4950:.1f}%", 'caja', round(r['caja']), 'ext', round(r['ext']), 'mes', r['mes_ext'], 'neg', r['meses_neg'], 'emp', round(r['emp'], 1), 'ac5', round(r['ac5']), 'van', round(r['van']),
               'a60', r['anio60'], 'mad', r['madura'], 'brecha', None if not r['milp'] or r['milp']['brecha'] is None else round(r['milp']['brecha']*100, 1), 'it', len(r['hist']), 'pr', r['pruebas'][:2], r['seg'], 's',
               '| L', {a: round(v, 2) for a, v in r['L'].items() if a in ('PV', 'PD', 'POC', 'POB', 'POX', 'CEC', 'CEX', 'CHA', 'LEC', 'TIL', 'PRE', 'QUE', 'FLE')}, flush=True)
