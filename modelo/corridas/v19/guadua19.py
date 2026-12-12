# -*- coding: utf-8 -*-
"""Comparación constructiva del galpón avícola en condiciones equivalentes (versión 19). Sale del presupuesto de guadua de la versión 13.1
(avicola13.json) y de la referencia convencional de la Orden (USD 70 por m² de obra y USD 30 por m² de equipo, sin cotización). El equipo
interior no depende del material de la estructura: se compara la obra con el mismo equipo y se muestra aparte la diferencia de equipo."""
import json
J0 = json.load(open('/home/claude/v13/avicola13.json')); P = J0['pres']
M2 = P['m2']; JOR = 25.0; JOR20 = 20.0
canas = P['canas']; extra_cana_m2 = P['cana_comprada_extra_m2']            # compra de caña cuando no hay caña propia (USD por m²)
jor_cana = next(t['jor'] for t in P['jornales'] if t['tarea'].startswith('Corte'))
eq_item = P['equipo_m2']; eq_ref = 30.0
op = []
def fila(n, obra_m2, jor_m2, jor_pagos, cana, disp, nota):
    cash = obra_m2 + (jor_m2 * JOR if jor_pagos else 0.0)
    return dict(opcion=n, obra_m2=round(obra_m2, 2), jor_m2=round(jor_m2, 3), mano_obra=('contratada' if jor_pagos else 'Orden'),
                efectivo_obra_m2=round(cash, 2), economico_obra_m2=round(obra_m2 + jor_m2 * JOR, 2), economico_obra_m2_20=round(obra_m2 + jor_m2 * JOR20, 2),
                efectivo_galpon=round(cash * M2), economico_galpon=round((obra_m2 + jor_m2 * JOR) * M2), canas=cana, disponible=disp, nota=nota)
op.append(fila('Convencional, mano de obra de la Orden', 70.0, 1.5, False, 0, 'Desde 2027', 'Referencia de obra relevada por la Orden, sin cotización. Jornales de obra: hipótesis del modelo.'))
op.append(fila('Convencional, mano de obra contratada', 70.0, 1.5, True, 0, 'Desde 2027', 'Misma obra con los jornales pagos a USD 25.'))
op.append(fila('Guadua comprada, mano de obra de la Orden', P['obra_m2'] + extra_cana_m2, P['jor_m2'] - jor_cana / M2, False, canas, 'Desde 2027 si hay proveedor',
               'Presupuesto desagregado del diseño avícola del 11/12/2026 con la caña comprada en lugar del corte y preservado propios. Falta cotización de la caña y cálculo estructural.'))
op.append(fila('Guadua del guadual existente, mano de obra de la Orden', P['obra_m2'], P['jor_m2'], False, canas, 'Si el inventario confirma cañas maduras',
               'El guadual existente no está inventariado. Sin inventario no se cuenta con esta caña.'))
op.append(fila('Guadua de la plantación propia, mano de obra de la Orden', P['obra_m2'], P['jor_m2'], False, canas, 'Desde 2031',
               'La plantación propia da caña madura desde el cuarto año.'))
op.append(fila('Guadua de la plantación propia, mano de obra contratada', P['obra_m2'], P['jor_m2'], True, canas, 'Desde 2031', 'Misma obra con los jornales pagos a USD 25.'))
out = dict(m2_galpon=M2, secciones=3, m2_seccion=M2 / 3, opciones=op, equipo=dict(itemizado_m2=eq_item, referencia_m2=eq_ref, diferencia_galpon=round((eq_ref - eq_item) * M2),
           nota='El equipo interior es el mismo con cualquier estructura. El presupuesto desagregado del diseño avícola da USD %.2f por m²; la referencia de la Orden, USD 30. La diferencia no se debe al material.' % eq_item),
           jor_cana=jor_cana, pendientes=['Cálculo estructural de pórticos de guadua para 12 m de luz', 'Cotización de caña rolliza y preservada en la zona', 'Inventario del guadual existente',
                                          'Cotización de la obra convencional', 'Cotización del equipo interior'])
json.dump(out, open('/home/claude/v19/datos/guadua19.json', 'w'), ensure_ascii=False, indent=1)
for o in op: print(o['opcion'], o['efectivo_obra_m2'], o['economico_obra_m2'], o['efectivo_galpon'], o['economico_galpon'])
print(out['equipo'])
