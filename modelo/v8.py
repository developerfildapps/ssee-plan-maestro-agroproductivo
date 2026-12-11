# -*- coding: utf-8 -*-
"""Versión 8: precios relevados por la Orden (10/12/2026), granjas en el sitio sur-sureste, cerdos de ciclo completo con vientres propios,
rodeo lechero que crece por retención de vaquillonas y guadua multiplicada desde matas del lugar. Amplía v7."""
import sys, json, numpy as np
import v7
from v7 import *
LB = 2.20462; QQ = 45.36
# ---------------------------------------------------------------- sitio de granjas (sur-sureste)
SITIO_HA = 1.16; TECHO = 0.35 * (SITIO_HA - 0.10)          # 35 % de superficie cubierta, 0,10 ha para planta, faena y patios (supuesto)
LAND['GRJ'] = TECHO
M2 = dict(CEC=7.9, POC=2.0, GAC=16.7)                       # m2 cubiertos por unidad
for a in ('CER', 'POL', 'GAL'): UB[a] = 0.0                 # sin galpones junto a Lepanto
FIX['SIT'] = dict(n='Acondicionamiento del sitio de granjas: camino, plataformas, agua, energía y cerco', c=30000, req=['CEC', 'POC', 'GAC'], vida=30)
S.FK.append('SIT')
WAT['POZO2']['c'] = 10000; WAT['POZO3']['c'] = 10000        # relevado: pozo con bomba
FIX['MOL']['c'] = 400                                       # relevado: molino chico con mezcladora
FIX['FRIO']['c'] = 28000                                    # estimado: camión liviano con furgón térmico y equipo de frío
G['coord_costo'] = 1500 * 12 * 1.33                         # relevado: USD 1.500 por mes, más cargas legales estimadas en 33 %
G['estructura'] = 1500.0
G['p_N'] = 0.95 / 0.46                                      # urea a USD 47,50 el saco de 50 kg
for a in ('MZP', 'MZL', 'MZB'): A[a]['cost'] = 700
A['PV']['cost'] = 24200                                     # alquiler 300 x 12 + 2 vendedores a 550 x 12 x 1,33 + USD 3.000 de servicios y traslados
# ---------------------------------------------------------------- retención de vientres en la lechería
RET = {}
for a in ('VAB', 'VAK', 'VAS', 'VAF'):
    r = a + 'r'; A[r] = dict(A[a]); A[r]['n'] = A[a]['n'] + ', por retención de vaquillonas'
    S.AK.append(r); FAM[r] = r; S.FAMK.append(r); G0[r] = 1; UB[r] = UB[a]; S.PASO6[r] = 0.1; S.PASO6[a] = 0.5; RET[a] = r
VACAS = list(RET) + list(RET.values())
FUND = 2.0             # rodeo fundador: hasta 20 vientres comprados (supuesto de diseño)
G_RET = 0.165          # vaquillonas disponibles para crecer por vaca y por año: 70 % de parición, mitad hembras, 10 % de pérdidas, menos 15 % de reposición
GUA = ['GUR', 'GUL', 'GUB', 'GUF']
for a in GUA: A[a]['inv'] = 150; A[a]['invj'] = 45          # chusquines sacados de matas del lugar: bolsas, sustrato y jornales de vivero
def extra(lp, b, Lx, add):
    for y in range(ND):
        e = {}
        for r in RET.values(): add(e, b[(r, y)], 1.0)
        if y >= 3:
            for a in VACAS: Lx(a, y-3, -G_RET, e)
        lp.con(e, hi=0.2 if y == 0 else 0.0)                 # 0,2 = las dos vaquillonas preñadas de la Orden
    e = {}
    for a in RET:
        for y in range(ND): add(e, b[(a, y)], 1.0)
    lp.con(e, hi=FUND)                                       # compra de vientres limitada al rodeo fundador
    for y, tope in ((0, 3.0), (1, 8.0)):                     # banco de propagación: 3 ha el primer año y 8 ha acumuladas el segundo (supuesto)
        e = {}
        for a in GUA: Lx(a, y, 1.0, e)
        lp.con(e, hi=tope)
# ---------------------------------------------------------------- escenarios de precios
P_SOYA = 32.0 / QQ; P_NUC = 1.60                            # estimados: pasta de soya a USD 32 el quintal y núcleo a USD 1,60 por kg
def escenario8(nombre, bosque):
    pr, fa = nombre == 'prudente', nombre == 'favorable'
    fd = 0.90 if pr else 1.0                                 # precios puntuales de venta directa
    rng = lambda lo, hi: lo if pr else (hi if fa else (lo + hi) / 2)          # rangos de venta directa
    may = lambda lo, hi: (lo + hi) / 2 if fa else lo                          # venta en volumen al por mayor
    com = lambda lo, hi: hi if pr else (lo if fa else (lo + hi) / 2)          # compras
    fc = 1.10 if pr else 1.0                                 # costo de insumos estimados
    tec = not pr
    # --- venta directa y gasto evitado (precio al público relevado)
    cerdo = rng(2.00, 2.50) * 0.85 * LB                      # la canal vale 85 % del precio de la carne (supuesto de despiece)
    P = dict(cerdo=cerdo, pollo=1.70*LB*fd, huevo=(4.00-0.10)*fd, queso=3.00*fd, tilapia=6.00*fd, chac=5.00*LB*fd, mani=2.00*fd,
             cafe=(13.0-1.2)*0.84*fd, miel=20.0/1.4*fd)
    for p, v in P.items(): PROD[p]['s1'] = (PROD[p]['s1'][0], v)
    PA = dict(cerdo=rng(2.00, 2.50)*0.85*LB, pollo=1.70*LB, huevo=4.00, queso=3.00, tilapia=6.00, chac=5.00*LB, mani=2.00, cafe=(13.0-1.2)*0.84, miel=20.0/1.4,
              leche=1.00, arroz=0.70*LB, legum=0.78*LB, plat=0.55)
    for p, v in PA.items(): PROD[p]['pa'] = v
    # --- venta al por mayor
    PROD['cerdo']['s2'] = may(1.00, 1.50) * LB / 0.75        # cerdo en pie, llevado a kg de canal con 75 % de rinde
    PROD['huevo']['s2'] = 2.80 if pr else 3.20
    PROD['queso']['s2'] = 1.80 if pr else 2.00
    PROD['tilapia']['s2'] = 3.60 * fd
    PROD['cana']['s2'] = 2.00 * fd; PROD['canap']['s2'] = 7.00 * fd
    PROD['cacao']['s2'] = may(130, 150)
    PROD['cafe']['s2'] = (220.0 if pr else 274.0) / 46.0
    PROD['miel']['s2'] = 4.0
    G['p_maiz_v'] = 12.0 / QQ; G['p_maiz_c'] = (19.5 if pr else (14.0 if fa else 16.0)) / QQ
    pg = may(2.00, 2.50)                                     # ganado en pie por kg (el relevado se toma por kg)
    gan = 3.5*180*pg + 1.65*180*pg + 1.5*400*pg
    vaca = com(1000, 1500)
    for a, r in RET.items():
        A[a]['inv'] = 10*vaca + 4000; A[a]['out'] = dict(leche=18980, ganado=gan)
        A[r]['inv'] = 4000 + 10*(120 + 180*pg); A[r]['out'] = dict(leche=18980, ganado=gan)
    # --- granjas: ciclo completo de cerdos con vientres propios, pollos y ponedoras con balanceado propio
    A['CEC'].update(land=('GRJ', M2['CEC']/1e4), maiz=1980, agua=1.5,
                    cost=10*fc*(69*P_SOYA + 14.4*P_NUC + 10*29/20 + 8 + 5), inv=720*(1.2 if tec else 1.0), jor=12.5 if tec else 19.5,
                    n='Cerdos de ciclo completo con vientres propios')
    A['POC'].update(land=('GRJ', M2['POC']/1e4), cost=fc*(103*0.65 + 136*P_SOYA + 22.6*P_NUC + 15 + 5), inv=160*(1.25 if tec else 1.0), jor=3.0 if tec else 4.5)      # incluye 1,5 jornales de faena por cada 100 pollos
    A['GAC'].update(land=('GRJ', M2['GAC']/1e4), cost=fc*(1000*P_SOYA + 360*0.12 + 240*P_NUC + 67*6.75 + 30 + 88), inv=2100*(1.25 if tec else 1.0), jor=5 if tec else 10)
    A['TIL']['cost'] = fc*(6000*1.5*1.02 + 17650*0.07 + 500)
    LAND['BO2'] = 17.9 if bosque else 0.0

def modelo8(**kw):
    m = modelo(5e6, pv=40, tlim=170); m['extra'] = extra; m['ub'] = dict(m['ub'], CER=0.0, POL=0.0, GAL=0.0); m.update(kw); return m

if __name__ == '__main__':
    fn = 'res_v8.json'
    try: out = json.load(open(fn))
    except Exception: out = {}
    for arg in sys.argv[1:]:
        esc, bos = arg.split('_'); escenario8(esc, bos == 'bosque')
        try:
            pl = redondear(optimizar(modelo8())); o = informe(pl); out[arg] = o; k = o['K']
            print(arg, 'reg', round(o['regimen']), 'cob', round(o['cob']*100, 1), 'VAN', round(k['van_aporte']), 'inv10', round(k['inv_10a']), 'pico', round(k['max_capital']), 'a60', o['anio60'], 'PV', o['pv'],
                  'jor', round(o['jor_reg']), 'jorc', round(o['jorc_reg']), 'ventas', round(o['ventas_reg']), 'maiz_t', round(o['maizc_reg']/1000), flush=True)
            print('   L2036', {a: o['L'][a][9] for a in AK if o['L'][a][9] > 0}, flush=True)
            print('   aporte', [round(x/1000) for x in o['R']['aporte'][:16]], 'fix', pl['fix'], 'wat', pl['wat'], flush=True)
            print('   estres', {q: round(v[0]) for q, v in o['estres'].items()}, flush=True)
        except Exception as ex:
            import traceback; traceback.print_exc(); print(arg, 'ERROR', repr(ex), flush=True)
        try: prev = json.load(open(fn))
        except Exception: prev = {}
        prev.update({arg: out[arg]} if arg in out else {}); json.dump(prev, open(fn, 'w'), indent=1)
