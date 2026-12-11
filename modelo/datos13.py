# -*- coding: utf-8 -*-
"""Reúne los resultados de la versión 13 en un solo archivo para el Excel y el documento."""
import json, glob, sys
import numpy as np
D = '/home/claude/v13/'; REC = sys.argv[1] if len(sys.argv) > 1 else 'B_250'
RR = {}
for f in glob.glob(D + 'r/*.json'):
    r = json.load(open(f)); RR[r['nombre']] = r
def res(n):
    r = RR.get(n)
    if not r or r.get('noviable'): return None
    L = r['L']; mi = r.get('milp') or {}
    return dict(nombre=n, aporte=r['aporte'], caja=r['caja'], evitado=r['evitado'], econ=r['econ'], ext=r['ext'], mes_ext=r['mes_ext'], bruto=r['bruto'], meses_neg=r['meses_neg'], emp=r['emp'], jor=r['jor'], jorc=r['jorc'], ventas=r['ventas'],
                van=r['van'], van_caja=r['van_caja'], tir=r.get('tir'), ac3=r['ac3'], ac5=r['ac5'], ac10=r['ac10'], inv10=r['inv10'], primer_ingreso=r['primer_ingreso'], primer_flujo=r['primer_flujo'], transferible=r['primer_transferible'],
                anio60=r['anio60'], anio75=r.get('anio75'), anio100=r['anio100'], madura=r['madura'], brecha=mi.get('brecha'), objetivo=mi.get('objetivo'), cota=mi.get('cota'), nodos=mi.get('nodos'), mensaje=mi.get('mensaje'), seg=r.get('seg'),
                pruebas=r['pruebas'], propia=r.get('propia'), agua_falta=r['agua13']['faltante_anual'], cons=L.get('PD', 0)+L.get('PD2', 0)+L.get('PV', 0), pollos=100*(L.get('POC', 0)+L.get('POB', 0)),
                cerdos=10*(L.get('CEC', 0)+L.get('CEK', 0)+L.get('CEE', 0)+L.get('CEB', 0)), til=L.get('TIL', 0), spec=r['spec'])
out = dict(rec=REC, res={n: res(n) for n in RR if res(n)}, sinplan=[n for n in RR if RR[n].get('noviable')])
r = RR[REC]; F = json.load(open(D + 'fichas_R.json')); out['R'] = dict(anual=r['R'], ap=r['ap'], cj=r['cj'], mensual=r['mensual'], Ly=r['Ly'], fix=r['fix'], wat=r['wat'], agua=r['agua13'], tierra=F['tierra'], fichas=F['fichas'], prod=F['prod'], activas=F['activas'],
                                                             dietas=F['dietas'], nombres_fix=F['nombres_fix'], nombres_wat=F['nombres_wat'], L=r['L'])
# inversiones por año y rubro del plan recomendado
inv = {}
for a, b in F['b'].items():
    for y, v in enumerate(b):
        if v*F['inv_unit'][a] > 0.5: inv.setdefault(a, [0.0]*14)[y] += v*F['inv_unit'][a]
for k, y in list(F['fix'].items()) + list(F['wat'].items()):
    if y: inv.setdefault(k, [0.0]*14)[y-2027] += F['inv_fix'].get(k) or F['inv_wat'].get(k)
nom = {f['a']: f['n'] for f in F['fichas']}; nom.update(F['nombres_fix']); nom.update(F['nombres_wat'])
out['R']['inv'] = {k: dict(n=nom.get(k, k), v=[round(x) for x in v]) for k, v in sorted(inv.items(), key=lambda kv: -sum(kv[1]))}
Q1 = ('VAS', 'VAB', 'VAK', 'VASr', 'CAF', 'MIE', 'HUE', 'VIV', 'BEN', 'EXT', 'RIE', 'FRU', 'PLA', 'GUR', 'ARR', 'TOS'); Q2 = ('SIT', 'CAM', 'MOL2', 'BOD', 'SALm', 'CEC', 'GAP', 'PD', 'PIL')
i0 = {k: v['v'][0] for k, v in out['R']['inv'].items()}; q1 = sum(v for k, v in i0.items() if k in Q1); q2 = sum(v for k, v in i0.items() if k in Q2) + 0.5*i0.get('POC', 0); tot = lambda y: sum(v['v'][y] for v in out['R']['inv'].values())
L = r['L']; Ly = r['Ly']; P = F['prod']; f0 = lambda v: f"{v:,.0f}".replace(',', '.'); f1 = lambda v: f"{v:,.1f}".replace(',', 'X').replace('.', ',').replace('X', '.')
g = lambda n, k: out['res'][n][k] if n in out['res'] else float('nan')
out['fmt'] = dict(pollos=f0(100*(L.get('POC', 0)+L.get('POB', 0))), gallinas=f0(100*(L.get('GAP', 0)+L.get('GAC', 0)+L.get('GAB', 0))), cerdos=f0(10*(L.get('CEC', 0)+L.get('CEK', 0))), cerdos_t=f0(10*L.get('CEC', 0)), cerdos_k=f0(10*L.get('CEK', 0)),
    vacas=f0(10*sum(L.get(a, 0) for a in ('VAK', 'VAS', 'VAB', 'VAKr', 'VASr', 'VABr'))), leche=f0(P['leche']['producido']), queso=f0(P['queso']['producido']), til_ha=f1(L.get('TIL', 0)), til_t=f1(P['tilapia']['producido']/1000),
    gua_ha=f1(L.get('GUR', 0)+L.get('GUL', 0)+L.get('GUB', 0)), canas=f0(P['canap']['producido']), mani=f0(P['mani']['producido']) if 'mani' in P else '0', maiz=f1(L.get('MZP', 0)+L.get('MZL', 0)+L.get('MZB', 0)), arroz=f1(L.get('ARR', 0)),
    plat=f1(L.get('PLA', 0)), hue=f1(L.get('HUE', 0)).replace(',2', ',23'), fru=f1(L.get('FRU', 0)), maiz_t=f0(sum(f['maiz_kg'] for f in F['fichas'] if f['maiz_kg'] > 0)/1000), chac=f1(sum(L.get(a, 0) for a in ('CHP', 'CHL', 'CHC'))), chp=f1(L.get('CHP', 0)),
    chl=f1(L.get('CHL', 0)), chc=f1(L.get('CHC', 0)), cons=f0(1000*(L.get('PD', 0)+L.get('PD2', 0)+L.get('PV', 0))), gx75='USD ' + f0(g('H_v12_GX75', 'aporte')), d_mercado='USD ' + f0(g('A', 'aporte') - g('A_m50', 'aporte')),
    d_cerdos='USD ' + f0(g('A_van', 'aporte') - g('A_sincek', 'aporte')), d_tilapia='USD ' + f0(g('A_van', 'aporte') - g('A_til025', 'aporte')), inv_agua='USD ' + f0(sum(sum(v['v']) for k, v in out['R']['inv'].items() if k in ('RES1', 'RES2', 'TEC', 'POZO2', 'POZO3', 'ALB'))),
    d_techo='USD ' + f0(g('A_t10', 'aporte') - g('A_van', 'aporte')), puestos=f1(r['emp']), d_q1='USD ' + f0(q1), d_q2='USD ' + f0(q2), d_s2='USD ' + f0(tot(0) - q1 - q2), d_2028='USD ' + f0(tot(1)), d_2029='USD ' + f0(tot(2)), d_3031='USD ' + f0(tot(3) + tot(4)),
    pollos_2027=f0(100*Ly['POC'][0]), techo_2028=f0(2*Ly['POC'][1]), techo_2029=f0(2*Ly['POC'][2]), techo_2031=f0(2*Ly['POC'][4]), cerdos_2029=f0(10*Ly.get('CEK', [0]*14)[2]), anio_regimen=str(r['madura']))
json.dump(out, open(D + 'datos13.json', 'w'), default=float); print('datos ok', REC, len(out['res']), 'corridas;', 'sin plan', out['sinplan']); print({k: v for k, v in out['fmt'].items()})
