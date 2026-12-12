# -*- coding: utf-8 -*-
"""Frontera de autoabastecimiento de maíz (versión 19). Con los parámetros del modelo: rinde, costo e insumos por hectárea, jornales y
precio del maíz comprado. La tierra apta abierta es la del relevamiento: 1,9 ha planas, 4,4 ha de ladera y 1,0 ha del borde del bajo.
El bosque no se toca. Calcula cuánto maíz propio cabe y qué cuesta en tierra, jornales, efectivo y valor económico."""
import json, sys, os
sys.argv = ['x']; os.chdir('/home/claude/v6'); sys.path.insert(0, '/home/claude/v6')
import v13
from v13 import *
J0 = json.load(open('/home/claude/v13/avicola13.json')); J = J0['mod']
escenario13('cen', 'loc', avi=dict(J, obra_m2=70.0, equipo_m2=30.0, jor_m2=1.5), comercial=True)
pc = G['p_maiz_c']; JOR = 25.0
U = []
for a, n in (('MZP', 'Maíz en tierra plana'), ('MZB', 'Maíz en el borde del bajo'), ('MZL', 'Maíz en ladera con barreras vivas')):
    d = A[a]; kg = -d['maiz']; ha = LAND[d['land'][0]]
    ahorro = kg * pc - d['cost']; econ = ahorro - d['jor'] * JOR
    U.append(dict(a=a, n=n, clase=d['land'][0], ha_max=ha, kg_ha=kg, qq_ha=round(kg / 45.36, 1), costo_ha=d['cost'], jor_ha=d['jor'], inv_ha=d.get('inv', 0),
                  ahorro_efectivo_ha=round(ahorro), valor_economico_ha=round(econ), valor_por_jornal=round(ahorro / d['jor'], 1)))
U.sort(key=lambda u: -u['valor_por_jornal'])
src = sys.argv
B = json.load(open('/home/claude/v19/m_B300_v18.json'))
uso = B['maiz_comprado'] + B['maiz_propio']
fr = []; acum_kg = 0; acum = dict(ha=0, jor=0, efectivo=0, econ=0, costo=0)
for u in U:
    for paso in range(int(u['ha_max'] * 10 + 1e-9)):
        acum_kg += u['kg_ha'] / 10; acum['ha'] += 0.1; acum['jor'] += u['jor_ha'] / 10; acum['efectivo'] += u['ahorro_efectivo_ha'] / 10
        acum['econ'] += u['valor_economico_ha'] / 10; acum['costo'] += u['costo_ha'] / 10
    fr.append(dict(hasta=u['n'], ha=round(acum['ha'], 1), kg=round(acum_kg), parte=round(acum_kg / uso, 3), jornales=round(acum['jor']),
                   ahorro_efectivo=round(acum['efectivo']), valor_economico=round(acum['econ']), insumos=round(acum['costo'])))
out = dict(precio_compra=round(pc, 4), uso_anual_kg=round(uso), propio_v18_kg=round(B['maiz_propio']), unidades=U, frontera=fr,
           tierra_abierta_ha=round(sum(u['ha_max'] for u in U), 1),
           nota='Toda la tierra abierta apta en maíz cubre como máximo la parte indicada del maíz de las raciones. Esa tierra hoy lleva huerta, frutales, plátano y maní.')
json.dump(out, open('/home/claude/v19/datos/maiz19.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(U, ensure_ascii=False)); print(json.dumps(fr, ensure_ascii=False)); print(out['uso_anual_kg'])
