# -*- coding: utf-8 -*-
"""Balance nutricional (dietas de mínimo costo y presupuesto de alimento), margen por producto y canal, logística y análisis condicionado de las 500 ha."""
import json, numpy as np, v11
from v11 import *
from scipy.optimize import linprog
escenario11('cen', 'loc'); pm = G['p_maiz_c']; ps = v82.P_SOYA; pn = v82.P_NUC; out = {}
# ingredientes: EM aves, EM cerdos (kcal/kg), proteína %, lisina %, precio USD/kg, máximo de inclusión. Composición de tablas generales (clase D); precios de la base
ING = dict(maiz=(3350, 3300, 8.0, 0.24, pm, 1.0), soya=(2300, 3250, 46.0, 2.80, ps, 1.0), polvillo=(2600, 2900, 12.5, 0.55, 0.25, 0.15), aceite=(8800, 8300, 0, 0, 1.40, 0.06), nucleo=(0, 0, 0, 3.0, pn, 0.05))
REQ = dict(pollo_inicio=('a', 3000, 22.0, 1.25), pollo_engorde=('a', 3100, 19.0, 1.05), ponedora=('a', 2750, 16.5, 0.80), cerdo_crecimiento=('c', 3250, 17.0, 0.95), cerdo_engorde=('c', 3200, 14.5, 0.75),
           cerda_gestacion=('c', 3000, 13.0, 0.55), cerda_lactacion=('c', 3250, 17.5, 0.95))
K = list(ING); D = {}
for d, (esp, em, pb, lys) in REQ.items():
    ie = 0 if esp == 'a' else 1; nuc = 0.05 if d != 'ponedora' else 0.05
    c = [ING[k][4] for k in K]
    Aub = [[-ING[k][ie] for k in K], [-ING[k][2] for k in K], [-ING[k][3] for k in K]]; bub = [-em, -pb, -lys]
    Aeq = [[1.0]*len(K), [1.0 if k == 'nucleo' else 0.0 for k in K]]; beq = [1.0, nuc]
    r = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=[(0, ING[k][5]) for k in K])
    D[d] = dict(ok=bool(r.success), costo=float(r.fun) if r.success else None, mezcla={k: round(float(x)*100, 1) for k, x in zip(K, r.x)} if r.success else None)
    print(d, D[d])
out['dietas'] = D
# presupuesto de alimento
pol = dict(inicio=95*1.0 + 5*0.4, engorde=95*3.55)          # kg por lote de 100 pollitos: 1,0 kg hasta 21 días y 3,55 kg después; los muertos comen 0,4 kg
fcr = (pol['inicio'] + pol['engorde']) / (95*1.8/0.735)
cer = dict(gestacion=2.4*300/22, lactacion=5.5*65/22, padrillo=3.0, lechon=30.0, crecimiento=(60-25)*2.5, engorde=(100-60)*3.1)
tot_cer = sum(cer.values()) * 1.03
print('pollos kg/lote', pol, round(sum(pol.values())), 'conversión sobre peso vivo', round(fcr, 2)); print('cerdo kg por animal vendido', {k: round(v, 1) for k, v in cer.items()}, 'total con 3 % de mortalidad', round(tot_cer))
c_pollo = (pol['inicio']*D['pollo_inicio']['costo'] + pol['engorde']*D['pollo_engorde']['costo']) / sum(pol.values())
c_cerdo = ((cer['gestacion']+cer['padrillo'])*D['cerda_gestacion']['costo'] + cer['lactacion']*D['cerda_lactacion']['costo'] + (cer['lechon']+cer['crecimiento'])*D['cerdo_crecimiento']['costo'] + cer['engorde']*D['cerdo_engorde']['costo']) / sum(cer.values())
print('costo USD/kg de alimento: pollo propio %.3f (modelo %.3f, comprado %.2f) | cerdo propio %.3f (modelo %.3f, comprado %.2f) | ponedora propio %.3f (comprado %.2f)' % (
    c_pollo, (A['POC']['cost'] - 100*0.825 - 20 + A['POC']['maiz']*pm)/435, P11['bal_pollo'], c_cerdo, ((A['CEC']['cost']/10 - 27.5) + A['CEC']['maiz']/10*pm)/P11['alim_ciclo'], P11['bal_cerdo'], D['ponedora']['costo'], P11['bal_ponedora']))
out['presupuesto'] = dict(pollo_lote=pol, fcr_pollo=fcr, cerdo=cer, cerdo_total=tot_cer, c_pollo=c_pollo, c_cerdo=c_cerdo)
# costo por kg de producto y margen por canal
jr = G['jornal']
def fila(nom, costo_kg, jor_kg, precio_loc, precio_ref):
    can = dict(punto_propio_flete=(1.0, (A['PV']['cost'])/50043.0), punto_propio_camion=(1.0, (A['PV']['cost']-P11['flete_extra'])/50043.0 + 2800/ (7.65*50043.0)), pedidos_sin_local=(1.0, 21000/50043.0), comercio_asociado=(0.80, 7800/50043.0))
    r = {}
    for c, (f, cc) in can.items(): r[c] = dict(loc=round(precio_loc*f - cc - costo_kg, 2), ref=round(precio_ref*f - cc - costo_kg, 2), loc_jornal=round(precio_loc*f - cc - costo_kg - jor_kg*jr, 2))
    print(nom, 'costo %.2f USD/kg, trabajo %.3f jornales/kg' % (costo_kg, jor_kg), r); return dict(costo=costo_kg, jor=jor_kg, canales=r)
LBK = v9.LBK; M = {}
M['pollo_alimento_propio'] = fila('pollo alimento propio', (A['POC']['cost'] + A['POC']['maiz']*pm)/171, A['POC']['jor']/171, 1.70*LBK, 1.25*LBK)
M['pollo_balanceado_comprado'] = fila('pollo balanceado comprado', A['POB']['cost']/171, A['POB']['jor']/171, 1.70*LBK, 1.25*LBK)
M['cerdo_ciclo_completo'] = fila('cerdo ciclo completo (canal)', (A['CEC']['cost'] + A['CEC']['maiz']*pm)/735, A['CEC']['jor']/735, 2.25*0.85*LBK, 1.90*0.85*LBK)
M['cerdo_engorde'] = fila('cerdo engorde lechón comprado', (A['CEE']['cost'] + A['CEE']['maiz']*pm)/735, A['CEE']['jor']/735, 2.25*0.85*LBK, 1.90*0.85*LBK)
M['cerdo_engorde_bal'] = fila('cerdo engorde todo comprado', A['CEB']['cost']/735, A['CEB']['jor']/735, 2.25*0.85*LBK, 1.90*0.85*LBK)
for a, n in (('CEC', 'ciclo completo'), ('CEE', 'engorde lechón comprado'), ('CEB', 'engorde todo comprado')):
    c = (A[a]['cost'] + A[a].get('maiz', 0)*pm)/10; j = A[a]['jor']/10
    print('cerdo en pie', n, 'costo %.0f jornales %.2f | margen a 1,00: %.0f / %.0f con jornal | a 1,25: %.0f / %.0f | empate %.2f / %.2f USD/lb | capital de trabajo %.0f' % (c, j, 216-c, 216-c-j*jr, 270-c, 270-c-j*jr, c/216, (c+j*jr)/216, v11.WCU[a]/10))
out['margen'] = M
# 500 ha
mz = A['MZP']; need = 650.0; print('MZP', {k: mz[k] for k in ('cost', 'jor', 'inv', 'out')})
for rinde in (4.1, 4.75, 5.4):
    ha = need/rinde; costo_t = (mz['cost'] + mz['jor']*jr)/rinde
    print('500 ha: rinde %.2f t/ha -> %.0f ha para 650 t; costo propio %.0f USD/t con jornal pago; ahorro anual frente a 408 USD/t: %.0f; frente a 353: %.0f; frente a 281: %.0f; jornales %.0f' % (rinde, ha, costo_t, (408.5-costo_t)*need, (352.7-costo_t)*need, (281.1-costo_t)*need, ha*mz['jor']))
json.dump(out, open('/home/claude/v11/analisis11.json', 'w'), indent=1, default=float)
