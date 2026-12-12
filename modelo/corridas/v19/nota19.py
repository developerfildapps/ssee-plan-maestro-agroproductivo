# -*- coding: utf-8 -*-
"""Nota del proyecto para la versión 19 (claude/plan-maestro-ssee-v19.md), con cifras de public/data/proyecto.json.
Uso: python3 nota19.py <proyecto.json> <salida.md>"""
import json, sys
D = json.load(open(sys.argv[1])); OUT = sys.argv[2]
R = D['reopt']; F = D['refin']; M = R['metricas']; REC = D['meta']['recomendada']; IM = 'ABC'
def miles(v, d=0): s = f'{v:,.{d}f}'; return s.replace(',', 'X').replace('.', ',').replace('X', '.')
def usd(v): return 'no aplica' if v is None else ('−' if round(v) < 0 else '') + 'USD ' + miles(abs(round(v)))
def pct(v): return miles(v * 100, 1) + ' %'
def anio(v): return str(v) if v else 'no llega'
def tab(c, f): return '\n'.join(['| ' + ' | '.join(c) + ' |', '| ' + ' | '.join(['---'] * len(c)) + ' |'] + ['| ' + ' | '.join(str(x) for x in r) + ' |' for r in f])
S = {c['id']: c for c in F['seleccion']['criterios']}; I = F['institucional']
t = ['# Plan Maestro SSEE · Versión 19 (12/12/2026)', '',
     'Complementa claude/plan-maestro-ssee.md y claude/plan-maestro-ssee-v18.md. La versión 18 queda como historial.', '',
     'La Orden pidió refinar las tres propuestas de la versión 18: auditar el VAN económico, reducir la dependencia del trabajo gratuito de la Orden, revisar el autoabastecimiento, el crecimiento de animales y plantas, la construcción con guadua, la fragilidad financiera y la dependencia del comprador de caña, y comparar con la versión 18 sin cambiar parámetros confirmados.', '',
     'Método: auditoría de las dos medidas del VAN; frontera entre cobertura y valor económico con las estructuras de cada propuesta y con el optimizador usando el jornal de la Orden como precio sombra; corrección de dos reglas que la búsqueda local de la versión 18 no controlaba; galpón de guadua condicionado; búsqueda local con el VAN económico como objetivo; escenarios adversos con plan fijo y con política adaptativa.', '',
     tab(['Indicador'] + list(IM), [
         ['Efectivo externo máximo'] + [usd(S[x]['ext']) for x in IM],
         ['Reserva bajo el tope'] + [usd(S[x]['reserva']) for x in IM],
         ['VAN monetario de la explotación'] + [usd(S[x]['van_expl']) for x in IM],
         ['VAN económico, Orden a USD 25'] + [usd(S[x]['van_econ_25']) for x in IM],
         ['VAN económico, Orden a USD 20'] + [usd(S[x]['van_econ_20']) for x in IM],
         ['Jornal de equilibrio'] + ['USD ' + miles(S[x]['jeq'], 1) for x in IM],
         ['Aporte de régimen'] + [usd(S[x]['aporte']) for x in IM],
         ['Cobertura promedio'] + [pct(S[x]['cobertura']) for x in IM],
         ['60 % sostenido con fondo desde'] + [anio(S[x]['sost60_f']) for x in IM],
         ['Empleo pagado (puestos)'] + [miles(S[x]['emp'], 1) for x in IM],
         ['Jornales de la Orden por año'] + [miles(S[x]['jor_orden']) for x in IM]]), '',
     f'Recomendación: propuesta {REC}.', '']
t += ['- ' + p for p in F['seleccion']['puntos']] + ['']
t += ['## Hallazgos', '',
      '- La versión 18 tenía dos errores de la búsqueda local: adelantaba vaquillonas propias a 2028, contra la regla biológica, y postergaba pisos aprobados (gallinas de la casa en A y B, café de 2028 en A). Corregidos, la versión 18 de A pasaba su tope.',
      '- Ninguna estructura probada con el 60 % del gasto tiene VAN económico positivo con el jornal de la Orden a USD 25. La operación es positiva; el valor se pierde en la inversión de los primeros años.',
      '- El galpón de caña guadua condicionado desde 2028, con caña comprada hasta 2030, baja el efectivo externo y sube el VAN; depende del cálculo estructural según NEC-SE-GUADÚA, la cotización de la caña y la prueba de preservado. Sin guadua, A pasa su tope; B vuelve bajo el tope con la política adaptativa; C queda bajo el tope.',
      '- La cobertura anual cae en los años de reposiciones grandes. Con un fondo de reposición la transferencia se sostiene.',
      '- El maíz propio tiene un techo de 12 % con toda la tierra abierta apta.',
      '- No hay comprador confirmado de caña; la planta de preservado espera un compromiso escrito.', '']
t += ['## Escenarios adversos de la recomendada', '', tab(['Escenario', 'Plan fijo', 'Adaptativa', 'Cobertura adaptativa'],
      [[e['n'], usd(e['fijo']['ext']) + ('' if e['fijo']['cumple'] else ' (supera el tope)'), usd((e.get('adapt') or e['fijo'])['ext']), pct((e.get('adapt') or e['fijo'])['cobertura'])] for e in F['adaptacion'][REC]['escenarios']]), '']
t += ['## Archivos', '', '- Plataforma: https://developerfildapps.github.io/ssee-plan-maestro-agroproductivo/ con las secciones Propuestas vigentes y Refinamiento económico.',
      '- Descargas: SSEE modelo financiero v19.xlsx, SSEE plan maestro v19 consolidado (docx y md) y SSEE modelo python v19.zip.',
      '- Repositorio: rama `version-antes-v19` con la versión 18; corridas de la versión 18 en `modelo/corridas/historico_v18`.', '']
t += ['## Pendientes de la Orden', '', '- Confirmar el jornal contratado (USD 25 del modelo o USD 20 indicado).', '- Cálculo estructural, cotización de la caña y prueba de preservado para el galpón de guadua.',
      '- Comprador profesional de caña preservada con compromiso escrito.', '- Inventario del guadual existente y de los frutales del predio.', '- Cotización del equipo interior del galpón.', '']
open(OUT, 'w').write('\n'.join(t))
print('nota escrita', OUT)
