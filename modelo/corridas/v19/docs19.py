# -*- coding: utf-8 -*-
"""Actualiza la documentación del repositorio web para la versión 19 con cifras de public/data/proyecto.json:
docs/limitaciones.md (sección nueva y marcas en el bloque heredado), docs/decisiones.md, docs/actualizar.md y README.md.
Uso: python3 docs19.py <raíz de la web>"""
import json, sys, re
W = sys.argv[1]
D = json.load(open(W + '/public/data/proyecto.json')); F = D['refin']; R = D['reopt']; REC = D['meta']['recomendada']; IM = 'ABC'
def miles(v, d=0): s = f'{v:,.{d}f}'; return s.replace(',', 'X').replace('.', ',').replace('X', '.')
def usd(v): return ('−' if round(v) < 0 else '') + 'USD ' + miles(abs(round(v)))
def pct(v): return miles(v * 100, 1) + ' %'
M = R['metricas']; A = F['auditoria_van']; T = F['trabajo']; I = F['institucional']; MZ = F['maiz']; K = F['cana']

L = ['## De la versión 19 (12/12/2026)', '',
     '- El VAN económico resta los jornales de la Orden. Con USD 25 el jornal es ' + '; '.join(f"{x}: {usd(M[x]['van_econ_25'])}" for x in IM) + '. Con USD 20: ' + '; '.join(f"{x}: {usd(M[x]['van_econ_20'])}" for x in IM) + '. La Orden indicó USD 20 y el modelo paga USD 25 al trabajo contratado; las dos cifras se publican.',
     '- El VAN económico es a 25 años sin valor residual. Con el valor residual del flujo de régimen como perpetuidad, a USD 25 queda en ' + '; '.join(f"{x}: {usd(A[x]['v19']['van_econ_25_res'])}" for x in IM) + '.',
     '- La frontera entre cobertura y valor económico se armó con las estructuras de cada propuesta sin uno o más grupos y con el calendario de la propuesta para lo que queda. Una estructura chica con su propio calendario podría mejorar algo.',
     '- El optimizador entero con el jornal de la Orden como costo no cerró la brecha en el tiempo dado. Sus soluciones se usan como puntos de comparación.',
     '- La búsqueda local mueve años de inversión, en pasos de uno y dos años y por actividad completa, con el VAN económico como objetivo y sin atrasar el año desde el que se sostiene el 60 %. No asegura el óptimo global.',
     '- El galpón de guadua depende del cálculo estructural según NEC-SE-GUADÚA, de la cotización de la caña y de la prueba de preservado. Si falta una condición, la sección se hace convencional. Todo convencional, el efectivo externo con el plan fijo es ' + '; '.join(f"{x}: {usd(next(e for e in F['adaptacion'][x]['escenarios'] if e['id'] == 'sin_guadua')['fijo']['ext'])}" for x in IM) + ' y con la política adaptativa ' + '; '.join(f"{x}: {usd((next(e for e in F['adaptacion'][x]['escenarios'] if e['id'] == 'sin_guadua').get('adapt') or {}).get('ext', 0))}" for x in IM) + '.',
     '- La caña de obra de 2028 a 2030 se compra a USD 3,50 por caña, el precio de compra del modelo, sin cotización.',
     f"- El equipo interior del galpón tiene dos fuentes: USD 30 por m² de referencia de la Orden y USD {miles(F['guadua']['equipo']['itemizado_m2'], 2)} por m² en el presupuesto desagregado. Las variantes conservan cada fuente.",
     '- No hay comprador confirmado de caña. Sin esa venta el aporte de régimen queda en ' + '; '.join(f"{x}: {usd(K[x]['sin_comprador']['aporte'])}" for x in IM if K[x]['sin_comprador']) + '.',
     f"- El maíz propio tiene un techo de {pct(MZ['frontera'][-1]['parte'])} del maíz de las raciones con toda la tierra abierta apta. El resto se compra.",
     f"- El jornal contratado de USD 25 queda por debajo del costo formal de un puesto permanente con el salario básico de 2027 (unos USD {miles(T[REC]['costo_formal']['2027'], 1)} por jornada).",
     '- La política adaptativa se simula congelando un año todo lo previsto desde un año dado. En la práctica cada decisión se toma con información parcial y puede llegar tarde.',
     '- La política adaptativa protege el tope de efectivo, no la cobertura. Con precios 10 % más bajos la cobertura queda en ' + '; '.join(f"{x}: {pct(next(e for e in F['adaptacion'][x]['escenarios'] if e['id'] == 'p90').get('adapt', {}).get('cobertura', 0) or next(e for e in F['adaptacion'][x]['escenarios'] if e['id'] == 'p90')['fijo']['cobertura'])}" for x in IM) + '.' + (' En el escenario combinado de precios, insumos y obra, ' + ', '.join(x for x in IM if F['adaptacion'][x]['no_cumple']) + ' pasa su tope aun con la política adaptativa.' if any(F['adaptacion'][x]['no_cumple'] for x in IM) else ''),
     '- La estructura productiva de cada propuesta no cambió frente a la versión 18: escalas, jornales de la Orden, empleo pagado, maíz comprado y planteles son los mismos. La frontera no mostró una estructura con el 60 % del gasto y mejor valor económico.',
     '- El fondo de reposición reparte en el tiempo el pago de las reposiciones. No cambia el aporte total.',
     '- La comparación de tamaños del rodeo fundador usa el mismo plan con menos vacas; no se reoptimizó cada tamaño.',
     '- El modelo no usa trabajo de seminaristas. Los jornales de la Orden son los de sus 25 trabajadores de parquización y obra.',
     '']
lim = open(W + '/docs/limitaciones.md').read()
lim = re.sub(r'^# Limitaciones conocidas de la versión \d+', '# Limitaciones conocidas de la versión 19', lim, count=1)
if '## De la versión 19' not in lim:
    lim = lim.replace('## De la reoptimización (12/12/2026)', '\n'.join(L) + '\n## De la reoptimización (versión 18, 12/12/2026)', 1)
lim = lim.replace('- El presupuesto de los galpones de caña guadua es una hipótesis. Solo el cemento tiene precio publicado. Por eso la implementación B queda condicionada',
                  '- (Versión 13.2) El presupuesto de los galpones de caña guadua es una hipótesis. Solo el cemento tiene precio publicado. Por eso la implementación B de la versión 13.2 quedaba condicionada')
lim = lim.replace('- La caña propia que va a la obra de los galpones de guadua se descuenta de la venta desde 2031.', '- (Versión 13.2) La caña propia que va a la obra de los galpones de guadua se descuenta de la venta desde 2031.')
lim = lim.replace('- Las cañas de obra de 2027 a 2030 salen del guadual existente, que no está inventariado. El modelo no carga su compra.', '- (Versión 13.2) Las cañas de obra de 2027 a 2030 salían del guadual existente, sin inventario y sin compra cargada. Desde la versión 19 esa caña se compra.')
lim = lim.replace('- El suero entra en la ración desde el año en que su ahorro cubre el manejo y los jornales: 2032 en B y C y 2038 en A.', '- (Versión 13.2) El suero entraba en la ración desde el año en que su ahorro cubría el manejo y los jornales: 2032 en B y C y 2038 en A de esa versión. En las versiones 18 y 19 no entra.')
lim = lim.replace('- El suero de la quesería no entra en la ración en ninguna propuesta. Con 730 cerdos por año o menos el ahorro no cubre el manejo diario y el suero va a la compostera.',
                  '- El suero de la quesería no entraba en la ración en ninguna propuesta de la versión 18. Con 730 cerdos por año o menos el ahorro no cubre el manejo diario y el suero va a la compostera.')
open(W + '/docs/limitaciones.md', 'w').write(lim)

dec = open(W + '/docs/decisiones.md').read()
B19 = ['## Versión 19 del 12 de diciembre de 2026', '', '| Decisión | Cómo la aplica el modelo |', '|---|---|',
       '| Valoración del trabajo de la Orden | El VAN económico resta los jornales de la Orden a USD 25 y a USD 20. Se publican los dos |',
       '| Galpón de caña guadua condicionado | Desde 2028 guadua con caña comprada hasta 2030, condicionada al cálculo estructural, la cotización y el preservado; convencional si falta una condición |',
       '| Fondo de reposición | Provisión anual constante desde la primera reposición; la cobertura sostenida se mide con y sin el fondo |',
       '| Política adaptativa | Cada ampliación tiene su condición; si el efectivo externo proyectado pasa el tope, se congela un año |',
       '| Crecimiento orgánico con excepciones explícitas | Compra única del rodeo fundador y núcleo de cachorras, justificados por su valor marginal |',
       '| Reglas biológicas y pisos aprobados en la búsqueda | La búsqueda local controla vacas, cerdas, huerta, gallinas, colmenas, café y cacao |', '']
if '## Versión 19' not in dec:
    dec = dec.replace('## Reoptimización del 12 de diciembre de 2026', '\n'.join(B19) + '\n## Reoptimización del 12 de diciembre de 2026 (versión 18)', 1)
open(W + '/docs/decisiones.md', 'w').write(dec)

act = open(W + '/docs/actualizar.md').read()
A19 = ['### Versión 19 (refinamiento económico)', '',
       '1. `modelo/corridas/v19/ls19.py` parte de la propuesta de la versión 18 corregida (reglas biológicas, pisos aprobados y galpón de guadua condicionado) y busca el calendario con el VAN económico como objetivo. `run19.py` resuelve el optimizador con el jornal de la Orden como precio sombra.',
       '2. `metricas19.py` mide cada propuesta: VAN monetario y económico a USD 25 y USD 20, valor residual, jornal de equilibrio, cobertura sostenida con fondo de reposición, trabajo por actividad y por mes, animales comprados y propios.',
       '3. `estres19.py` corre los escenarios adversos con el plan fijo y con la política adaptativa (`adapta19.py`). `frontera19.py`, `rodeo19.py`, `maiz19.py` y `guadua19.py` arman la frontera, el rodeo, el maíz y la construcción.',
       '4. `refin19.py`, `modelo/reopt_datos19.py`, `modelo/comercial_datos19.py` y `modelo/construye_datos19.py` escriben `public/data/proyecto.json`. `pipeline19.sh` encadena los pasos.', '']
if '### Versión 19' not in act:
    act = act.replace('### Versión 18 (reoptimización)', '\n'.join(A19) + '\n### Versión 18 (reoptimización)', 1)
open(W + '/docs/actualizar.md', 'w').write(act)

rd = open(W + '/README.md').read()
rd = re.sub(r'Versión 18 del 1[^.]*\.', 'Versión 19 del 12 de diciembre de 2026: refinamiento económico de las tres propuestas con tope de efectivo externo.', rd, count=1)
rd = rd.replace('- `modelo/corridas/`: listas y resultados de las corridas de la versión 18 que alimentan la base de datos; `v18/` guarda los scripts, las métricas y el estrés de la reoptimización.',
                '- `modelo/corridas/`: resultados de las corridas de la versión 19 que alimentan la base de datos; `v19/` guarda los scripts, las métricas, el estrés y la frontera del refinamiento, y `v18/` los de la reoptimización.')
open(W + '/README.md', 'w').write(rd)
print('documentación actualizada')
