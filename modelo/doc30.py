"""Documento del plan maestro generado desde public/data/proyecto.json. Todas las cifras salen del archivo de datos.
Lleva solo el proyecto vigente. El historial de versiones queda en modelo/archivo y en Git.
Uso: python3 doc30.py <proyecto.json> <salida.md>
"""
import json
import sys

D = json.load(open(sys.argv[1], encoding='utf-8'))
SAL = sys.argv[2]
F = D['definitivo']; P = F['props']; IM = ['A', 'B', 'C']; G = D['meta']['gasto']


def miles(v, d=0):
    s = f'{abs(v):,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return ('−' if round(v, d) < 0 else '') + s


def usd(v):
    if v is None: return 'no disponible'
    return ('−' if round(v) < 0 else '') + 'USD ' + miles(abs(round(v)))


def usds(v):
    return ('+' if v >= 0 else '−') + 'USD ' + miles(abs(round(v)))


def pct(v, d=1):
    return 'no disponible' if v is None else miles(100 * v, d) + ' %'


def anio(v):
    return str(v) if v else 'no llega'


def tabla(cab, filas):
    out = ['| ' + ' | '.join(cab) + ' |', '|' + '|'.join(['---'] * len(cab)) + '|']
    for f in filas:
        out.append('| ' + ' | '.join(str(x) for x in f) + ' |')
    return '\n'.join(out)


def lista(xs):
    xs = [x for x in xs if x]
    return 'ninguna' if not xs else (xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' y ' + xs[-1])


M = {i: P[i]['m'] for i in IM}
NOM = {i: P[i]['nombre'] for i in IM}
COL = [f'{i} · {NOM[i]}' for i in IM]
L = []
add = L.append

add('# Plan Maestro Agroproductivo')
add('Seminario de Pedro Pablo Gómez · Orden de San Elías · Manabí, Ecuador')
add(f'Actualizado el {"/".join(reversed(D["meta"]["fecha"].split("-")))}. Las cifras son proyecciones del modelo del proyecto, no resultados obtenidos.')

# ---------------------------------------------------------------- 1
add('## 1. Resumen ejecutivo')
add('La explotación agropecuaria del seminario produce alimentos para la casa, vende lo que produce y transforma, genera trabajo en la zona y transfiere su excedente al seminario. El plan propone tres configuraciones, una para cada presupuesto máximo de efectivo externo: A, eficiencia económica, con hasta USD 100.000; B, mayor cobertura institucional, con hasta USD 200.000; C, máxima cobertura y empleo, con hasta USD 300.000.')
add(tabla(['Indicador'] + COL, [
    ['Presupuesto máximo', *[usd(P[i]['presupuesto']) for i in IM]], ['Efectivo externo', *[usd(M[i]['ext']) for i in IM]], ['VAN económico', *[usd(M[i]['e20']) for i in IM]],
    ['Transferencia anual', *[usd(M[i]['treg']) for i in IM]], ['Autoconsumo anual', *[usd(M[i]['evit']) for i in IM]], ['Cobertura institucional', *[pct(M[i]['cobT']) for i in IM]],
    ['Empleo remunerado (puestos)', *[miles(M[i]['emp'], 1) for i in IM]]]))
for t in F['comparacion']['hechos']:
    add('- ' + t)
add('Qué justifica elegir cada una:')
for i in IM:
    add(f'- **{i} · {NOM[i]}.** ' + F['comparacion']['justifica'][i])
add('La Orden no eligió todavía una de las tres. La selección no cambia las configuraciones.')

# ---------------------------------------------------------------- 2
add('## 2. Supuestos comunes')
add(f'- Siete trabajadores permanentes de la Orden a tiempo completo. Su trabajo no se paga en la caja de la explotación y se valora a USD {F["caso"]["valor_orden"]} por jornal en el VAN económico.')
add(f'- Jornal contratado de USD {F["caso"]["jornal"]}, el valor que se paga hoy en la zona. La sección de escenarios adversos muestra el efecto de un jornal más caro.')
add('- Transformación (chacinados, preservado de caña y maní) hecha por personal contratado especializado.')
add('- Producción y transformación propias. No se compra producto terminado para revender.')
add(f'- {miles(F["caso"]["tilapia_ha"])} ha de tilapia.')
add('- Un mes de reserva operativa, fondo de reposición financiado y la política de transferencias de la sección de transferencias.')
add(f'- Caña curada valorada a USD {F["caso"]["cana"]}, el precio relevado por la Orden. El comprador de hasta 17.000 cañas es potencial: no hay contrato.')
add(f'- Gasto del seminario en régimen de {usd(G)}: 76 residentes por USD 450 por mes durante 11 meses. VAN a {miles(100 * F["caso"]["tasa"])} % en {F["caso"]["horizonte"]} años. Régimen: promedio de 2042 a 2051.')
add('- El bosque, las riberas y las laderas muy fuertes quedan protegidos. Los galpones quedan lejos de Lepanto y del seminario.')

# ---------------------------------------------------------------- 3 y 4
T = D['territorio']
add('## 3. Caracterización del predio')
add(f'El predio tiene {miles(T["total_ha"], 2)} ha en San Plácido y Lepanto, cantón Jipijapa. Fuera de las áreas excluidas hay {miles(T["disponible_produccion"], 1)} ha aptas para producir. El seminario está a {miles(T["distancias"]["seminario"])} m del sitio de los galpones y Lepanto entre {miles(T["distancias"]["lepanto_olor"])} y {miles(T["distancias"]["lepanto_obra"])} m.')
add(tabla(['Clase de tierra', 'Disponible (ha)', *[f'Usada en {i} (ha)' for i in IM]], [[T['clase_n'].get(k, k), miles(v['disponible'], 2), *[miles(T['clases'][i][k]['usada'], 2) for i in IM]] for k, v in T['clases']['A'].items() if v['disponible'] > 0]))
add('## 4. Diagnóstico territorial')
add(f'El plano, la ladera cultivable, el bajo, el borde del bajo, las laderas fuertes y las riberas quedan usados al máximo en las propuestas de cobertura. La vegetación secundaria tiene {miles(T["clases"]["C"]["SEC"]["disponible"] - T["clases"]["C"]["SEC"]["usada"], 1)} ha libres en C. En el modelo esa tierra solo admite café y cacao, y el cacao necesita agua de seca.')
add(T['nota_bosque'])
add('Esta restricción de tierra es la que impide llegar al 60 % del gasto. La sección de oportunidades muestra qué haría falta.')

# ---------------------------------------------------------------- 5
add('## 5. Fundamentos agronómicos')
add('Cada actividad tiene unidad, rendimiento, costo, jornales, agua mensual, inversión, vida útil y clase de tierra en el catálogo del modelo. Los cultivos siguen el calendario de lluvias. Los animales crecen con reproducción propia: los cerdos en ciclo completo con madres propias y las cerdas por retención dentro de la regla biológica. La huerta tiene once especies en sectores rotados y los frutales siete especies con su curva de producción.')
add(tabla(['Actividad', 'Grupo', 'Clase de tierra', 'Unidad'], [[a['n'], a['grupo'], a['clase_n'], a['u']] for a in D['actividades']]))

# ---------------------------------------------------------------- 6
add('## 6. Comparación de las tres propuestas')
fm = lambda f, v: 'no aplica' if v is None else (usd(v) if f == 'usd' else pct(v) if f == 'pct' else str(v) if f == 'anio' else miles(v, 1) if f == 'num1' else miles(v))
add(tabla(['Indicador'] + IM, [[f['n'], *[fm(f['f'], f[i]) for i in IM]] for f in F['comparacion']['filas']]))
add('### Diferencias físicas')
X = F['diferencias']
cel = lambda a, i: f"{miles(a[i]['final'], 2)} ({a['u']}) desde {a[i]['inicio']}" if a[i] else 'no'
add(tabla(['Actividad', 'A', 'B', 'Estado de B', 'C', 'Estado de C'], [[a['n'], cel(a, 'A'), cel(a, 'B'), a['B_vs_A'] or 'no aplica', cel(a, 'C'), a['C_vs_A'] or 'no aplica'] for a in X['actividades']]))
add(tabla(['Obra', 'Costo', 'A', 'B', 'C'], [[o['n'], usd(o['c']), o['A'] or 'no', o['B'] or 'no', o['C'] or 'no'] for o in X['obras']]))
add('Locales propios: ' + '; '.join(f"{i}: " + lista([f"{X['locales_n'].get(l, l)} en {y}" for l, y in X['locales'][i].items()]) for i in IM) + '.')
add('### Qué decisiones explican la diferencia')
add('Cada fila toma el plan de C y reemplaza solo las decisiones de un grupo por las de la otra propuesta.')
for par in ('CA', 'CB'):
    sw = X['swaps'][par]
    add(tabla([f'De C a {sw["destino"]}: grupo reemplazado', 'Efectivo externo', 'VAN económico', 'Transferencia anual'], [[r['n'], usds(r['ext']), usds(r['e20']), usds(r['treg'])] for r in sw['filas'] if r['ext'] or r['e20'] or r['treg']] + [['Diferencia completa', usds(sw['total']['ext']), usds(sw['total']['e20']), usds(sw['total']['treg'])]]))

# ---------------------------------------------------------------- 7
add('## 7. Desarrollo por actividad')
add('Régimen de 2042 a 2051. El aporte de cada actividad suma su facturación y su consumo propio valuado y descuenta su costo directo.')
for i in IM:
    add(f'### Propuesta {i} · {NOM[i]}')
    fil = []
    for a in D['actividades']:
        x = a['por_impl'].get(i)
        if not x or not x.get('escala'): continue
        fil.append([a['n'], miles(x.get('escala_reg') or x['escala'], 2), a['u'], x.get('inicio') or 'no aplica', x.get('pleno') or 'no aplica', usd(x.get('facturacion') or 0), usd(x.get('ahorro') or 0), usd(x.get('aporte') or 0), miles(x.get('jornales') or 0)])
    add(tabla(['Actividad', 'Escala', 'Unidad', 'Inicio', 'Plena', 'Facturación', 'Consumo propio', 'Aporte', 'Jornales'], fil))

# ---------------------------------------------------------------- 8
add('## 8. Evolución productiva anual')
for i in IM:
    add(f'### Propuesta {i}')
    add(tabla(['Año', 'Pollitos', 'Galpón m²', 'Madres', 'Cerdos', 'Guadua ha', 'Cañas preservadas', 'Tilapia ha', 'Cacao ha', 'Chacinados t', 'Locales', 'Clientes'],
              [[f['anio'], miles(f['pollitos']), miles(f['galpon_m2']), miles(f['madres_traspatio'], 1), miles(f['cerdos']), miles(f['guadua_ha'], 2), miles(f['canas_preservadas']), miles(f['tilapia_ha'], 2), miles(f['cacao_ha'], 2), miles(f['chacinados_t'], 1), f['locales'], f['clientes']]
               for f in D['impl'][i]['fisico'] if f['anio'] in (2027, 2028, 2030, 2032, 2034, 2036, 2037, 2038, 2040, 2042, 2046, 2051)]))

# ---------------------------------------------------------------- 9 a 11
add('## 9. Distribución territorial')
add('Cada actividad ocupa su clase de tierra. El sitio de granjas sur-sudeste queda dentro del bosque del bloque sur y necesita autorización de desmonte. El segundo sitio porcino está por ubicar. La guadua ocupa riberas, laderas fuertes y bajo. La tilapia ocupa el bajo. Café y cacao van en la vegetación secundaria.')
add('El mapa interactivo de la plataforma muestra los polígonos, el uso por propuesta y la vista 3D del relieve.')
add('## 10. Infraestructura')
add(tabla(['Obra', 'Costo', 'Vida útil (años)', 'Estado', 'A', 'B', 'C'], [[x['n'], usd(x['c']), x.get('vida') or 'no aplica', x['estado'], x['anios'].get('A') or 'no', x['anios'].get('B') or 'no', x['anios'].get('C') or 'no'] for x in D['instalaciones'] if x['usada']]))
add('El galpón se proyecta de caña guadua condicionado a cálculo estructural NEC-SE-GUADÚA, cotización de la caña y prueba de preservado.')
add(tabla(['Método del galpón', *IM], [['Guadua condicionada (propuesta)', *[usd(F['variantes'][i]['mixto']['ext']) for i in IM]], ['Todo convencional', *[usd(F['variantes'][i]['convencional']['ext']) for i in IM]], ['Todo de guadua', *[usd(F['variantes'][i]['guadua']['ext']) for i in IM]]]))
add('Con todo el galpón convencional las tres propuestas pasan su presupuesto con el plan fijo. Si la guadua no se aprueba, cada sección se hace convencional solo cuando la caja la paga con un mes de reserva.')
add('## 11. Recursos hídricos')
_PA = D['agua']['param']; _p1 = _PA['pozo_m3h'] * _PA['pozo_horas'] * 30
add('La bomba de 2 HP del pozo actual llena los 10.000 litros de los dos tanques en unas 3 horas: %s m³ por hora. Con 8 horas de bombeo por día da unos %s m³ por mes. El agua está comprobada. Como margen, el modelo cuenta en la seca el 70 %%, unos %s m³ por mes. Ese caudal abastece primero a la casa. Se pueden hacer más perforaciones: el plan suma dos pozos nuevos de 600 m³ por mes con el 80 %% en la seca. Un arroyo casi permanente cruza el predio. El modelo no le asigna caudal y lo deja como margen.' % (miles(_PA['pozo_m3h'], 1), miles(round(_p1, -1)), miles(round(_p1 * _PA['f_seco_pozo'], -1))))
_WN = {x['k']: x['n'] for x in D['instalaciones'] if x.get('tipo') == 'agua'}
add(tabla(['Indicador', *IM], [['Demanda del mes más seco (m³)', *[miles(max(D['impl'][i]['agua']['demanda'])) for i in IM]], ['Capacidad de almacenamiento (m³)', *[miles(D['impl'][i]['agua']['capacidad']) for i in IM]],
                               ['Faltante anual del año de régimen (m³)', *[miles(D['impl'][i]['agua']['faltante_anual']) for i in IM]], ['Obras de agua', *[lista([f'{_WN.get(k, k).split(",")[0].split(" (")[0].lower().replace("m3", "m³")} en {y}' for k, y in D['impl'][i]['wat'].items() if y]) for i in IM]]]))
add('El balance mensual usa el caudal de los pozos en la seca y un margen hídrico de 1,1. Los pozos nuevos dependen de la licencia de agua y los estanques de la prueba de infiltración del bajo.')

# ---------------------------------------------------------------- 12
add('## 12. Autoconsumo')
add('El autoconsumo es comida propia que la casa deja de comprar, valuada a precio de compra. No es dinero disponible.')
for i in IM:
    fis = D['impl'][i]['matriz']['fis']; eco = D['impl'][i]['matriz']['eco']
    rg = lambda v: sum(v[15:25]) / 10
    fil = sorted([(p, rg(eco[p]['ahorro'])) for p in fis if p in eco and rg(eco[p]['ahorro']) > 50], key=lambda x: -x[1])
    add(f'Propuesta {i}: {usd(M[i]["evit"])} por año en régimen. Principales productos: ' + lista([f"{D['productos'].get(p, {}).get('n', p).lower()} ({usd(v)})" for p, v in fil[:8]]) + '.')
add('La casa todavía compra unos USD 13.800 por año de alimentos que la finca podría producir con más tierra: arroz, leche, queso, embutidos y maní.')

# ---------------------------------------------------------------- 13
add('## 13. Comercialización')
C = D['comercial']
add('La producción se vende a comercios minoristas independientes, instituciones y gastronomía, mayoristas, locales propios y compradores en origen. La red comercial empieza en 2037, con las carnes. Antes se vende en origen.')
add(tabla(['Indicador', *IM], [['Clientes en régimen', *[miles(D['impl'][i]['fisico'][19]['clientes']) for i in IM]], ['Locales propios', *[lista([f"{X['locales_n'].get(l, l)} {y}" for l, y in X['locales'][i].items()]) for i in IM]],
                               ['Personal comercial (puestos)', *[miles(M[i]['emp_com'], 1) for i in IM]], ['Facturación en régimen', *[usd(D['impl'][i]['resumen']['ventas']) for i in IM]]]))
add('Estrategias de canales y locales con la producción de A:')
add(tabla(['Estrategia', 'Efectivo externo', 'Ventas', 'Puestos'], [[e['n'], usd(e['ext']), usd(e['ventas']), miles(e['emp'], 1)] for e in C['estrategias']] + [[e['n'], usd(e['ext']), usd(e['ventas']), miles(e['emp'], 1)] for e in C['locales_comp']]))
add('La estrategia integrada elegida domina a las estrategias de un solo canal. Ningún contacto con establecimientos se hace en nombre de la Orden sin su autorización.')

# ---------------------------------------------------------------- 14
add('## 14. Empleo')
add(tabla(['Indicador', *IM], [['Empleo remunerado (puestos)', *[miles(M[i]['emp'], 1) for i in IM]], ['Productivos contratados', *[miles(M[i]['emp_prod'], 1) for i in IM]], ['Especializados de transformación', *[miles(M[i]['ind'], 1) for i in IM]],
                               ['Comerciales', *[miles(M[i]['emp_com'], 1) for i in IM]], ['Personas permanentes', *[miles(M[i]['perm_reg'], 1) for i in IM]], ['Personas estacionales', *[miles(M[i]['estac_reg'], 1) for i in IM]],
                               ['Pico de jornales contratados por mes', *[miles(M[i]['hpico']) for i in IM]], ['Personas en el pico', *[miles(M[i]['pers_pico'], 1) for i in IM]], ['Meses con más de 400 jornales', *[miles(M[i]['meses_400']) for i in IM]]]))
add('Ninguna automatización tiene como fin principal sustituir trabajadores. La tecnología ayuda al trabajo: ventiladores, planta de alimento y frío.')
add('Costo laboral formal por jornal, con cargas de ley de 2027 (confirmar con un contador laboral):')
add(tabla(['Caso', 'USD por jornal'], [[c['caso'], miles(c['v'], 2)] for c in F['costo_jornal']]))
add(tabla(['VAN económico con jornal contratado de', *IM], [[n, *[usd(F['jornal'][i][k]) for i in IM]] for n, k in (('USD 20', 'w20'), ('USD 25', 'w25'), ('USD 27', 'w27'), ('USD 32', 'w32'))]))

# ---------------------------------------------------------------- 15 a 18
add('## 15. Inversiones, equipos y capital de trabajo')
add(tabla(['Momento', *IM], [['Desembolso de 2027 por caja', *[usd(D['desembolsos27'][i]['T1'] + D['desembolsos27'][i]['T2'] + D['desembolsos27'][i]['S2']) for i in IM]], ['Aporte comprometido en 2027', *[usd(M[i]['inj2027']) for i in IM]],
                             ['Aporte acumulado hasta 2031', *[usd(M[i]['inj2031']) for i in IM]], ['Efectivo externo total', *[usd(M[i]['ext']) for i in IM]], ['Último año con aporte', *[anio(M[i]['inj_ultimo']) for i in IM]],
                             ['Presupuesto sin comprometer', *[usd(M[i]['holgura']) for i in IM]], ['Reserva operativa en régimen', *[usd(M[i]['reserva_reg']) for i in IM]]]))
for i in IM:
    pt = sorted(D['impl'][i]['partidas'], key=lambda p: -sum(p['v']))[:12]
    add(f'Principales partidas de inversión de {i} de 2027 a 2051, con capital de trabajo: ' + lista([f"{p['n'].lower()} ({usd(sum(p['v']))})" for p in pt]) + '.')
add('## 16. Rentabilidad')
add(tabla(['Indicador', *IM], [['VAN económico', *[usd(M[i]['e20']) for i in IM]], ['VAN monetario de la explotación', *[usd(M[i]['vancj']) for i in IM]], ['Facturación en régimen', *[usd(D['impl'][i]['resumen']['ventas']) for i in IM]],
                               ['Flujo de caja de la explotación en régimen', *[usd(D['impl'][i]['cascada']['caja']) for i in IM]], ['Beneficio institucional neto', *[usd(M[i]['bind']) for i in IM]]]))
add('El VAN económico descuenta a 10 % en 25 años el aporte anual (caja de la explotación más autoconsumo) y resta el trabajo de la Orden valuado a USD 20 por jornal. La planilla lo reproduce con fórmulas.')
add('## 17. Transferencias')
add('La Orden aporta solo el déficit de la caja mensual y lo necesario para mantener un mes de egresos operativos como reserva. Cada diciembre se transfiere lo que excede la reserva, el fondo de reposición y los déficits futuros.')
add(tabla(['Año', *[x for i in IM for x in (f'{i}: aporte de la Orden', f'{i}: transferencia')]], [[2027 + y, *[x for i in IM for x in (usd(P[i]['serie']['aporte_ext'][y]), usd(P[i]['serie']['transf'][y]))]] for y in range(25)]))
add('## 18. Cobertura')
add(tabla(['Año', 'Gasto', *[f'{i}: cobertura institucional' for i in IM]], [[2027 + y, usd(P['A']['serie']['gasto'][y]), *[pct(P[i]['serie']['cobertura'][y]) for i in IM]] for y in range(25)]))
add('Ninguna propuesta llega al 60 % del gasto. La brecha en régimen es ' + lista([f'{usd(M[i]["falta60"])} en {i}' for i in IM]) + '.')

# ---------------------------------------------------------------- 19
add('## 19. Cronograma')
for i in IM:
    gt = D['gantt'][i]
    acts = sorted([t for t in gt if t['tipo'] == 'actividad'], key=lambda t: t['inicio'])
    obras = sorted([t for t in gt if t['tipo'] == 'obra'], key=lambda t: t['inicio'])
    hitos = [t for t in gt if t['tipo'] == 'hito']
    add(f'### Propuesta {i}')
    add(tabla(['Actividad', 'Inicio', 'Plena escala'], [[t['n'], t['inicio'], t['pleno']] for t in acts]))
    add(tabla(['Obra', 'Año', 'Inversión', 'Estado'], [[t['n'], t['inicio'], usd(t['inversion']), t.get('estado', '')] for t in obras]))
    add('Hitos: ' + lista([f"{t['n'].lower()} en {t['detalle']}" for t in hitos]) + '.')

# ---------------------------------------------------------------- 20
add('## 20. Escenarios adversos')
RB = F['robustez']
add(RB['nota'])
for tp, n in (('simple', 'Escenarios simples'), ('combinado', 'Combinaciones'), ('laboral', 'Escenarios laborales')):
    add(f'### {n}')
    add(tabla(['Escenario', *[f'{i}: efectivo / VAN económico' for i in IM]], [[e['n'], *[f"{usd(RB['filas'][i][e['id']]['ext'])} / {usd(RB['filas'][i][e['id']]['e20'])}{' (resiste)' if RB['filas'][i][e['id']]['dentro'] and RB['filas'][i][e['id']]['e20'] > 0 else ''}" for i in IM]] for e in RB['escenarios'] if e['tipo'] == tp]))
add(tabla(['Resistidos dentro del presupuesto', *IM], [['Simples, de 11', *[RB['resumen'][i]['simples'] for i in IM]], ['Combinaciones, de 8', *[RB['resumen'][i]['combinados'] for i in IM]]]))
add(f"A30 con respaldo financiero: con USD 200.000 autorizados resiste {RB['resumen']['A']['simples_200']} de 11 escenarios simples y {RB['resumen']['A']['combinados_200']} de 8 combinaciones.")

# ---------------------------------------------------------------- 21
add('## 21. Plan ejecutable y decisiones condicionadas')
for i in IM:
    add(f'### Propuesta {i} · {NOM[i]}')
    add(tabla(['Etapa', 'Años', 'Empiezan', 'Obras', 'Inversión', 'Aporte externo', 'Aporte acumulado', 'Transferencias'], [[e['n'], f"{e['desde']}-{e['hasta']}", lista(e['inicia']), lista(e['obras']), usd(e['inversion']), usd(e['aporte_ext']), usd(e['aporte_acum']), usd(e['transf'])] for e in F['planes'][i]['etapas']]))
    add(tabla(['Cuándo', 'Decisión', 'Responsable', 'Depende de', 'Inversión que habilita', 'Condición', 'Si se cumple', 'Si no se cumple'], [[d['cuando'], d['decision'], d.get('resp', ''), '; '.join(d.get('depende') or []) or 'ninguna validación previa', 'no corresponde' if d.get('capital') is None else usd(d['capital']), d['condicion'], d['si'], d['no']] for d in F['planes'][i]['decisiones']]))
add('Responsables: el Superior de la Orden con dos padres decide en cada punto de decisión; el padre administrador lleva trámites, compras y cotizaciones; el encargado de granja lleva la producción y las pruebas; el responsable comercial lleva la red y las pruebas comerciales; un veterinario autorizado acompaña la sanidad.')
add('### Plan de 2027')
add(tabla(['Trimestre', 'Tarea', 'Responsable', 'Validación'], [[e['t'], (e.get('por_impl') or {}).get('A') or e['n'], e['resp'], e.get('cond') or ''] for e in D['ejecucion'] if not e.get('por_impl') or e['por_impl'].get('A')]))

# ---------------------------------------------------------------- 22
add('## 22. Validaciones pendientes')
add(tabla(['Código', 'Validación', 'Cuándo', 'Qué condiciona', 'Si sale mal'], [[v['id'], v['n'], v['cuando'], v['condiciona'], v['desfavorable']] for v in D['validaciones']]))
add('También quedan pendientes la composición del gasto de USD 450 por residente, los sueldos actuales de los siete trabajadores de la Orden, la capacitación posible en transformación y la aptitud de la vegetación secundaria.')

# ---------------------------------------------------------------- 23 a 25
add('## 23. Alternativas estratégicas')
for a in F['alternativas']:
    add(f"- **{a['n']}.** Presupuesto de {lista([usd(p) for p in a['presupuestos']])}. Efectivo externo {usd(a['ext'])}, VAN económico {usd(a['e20'])}, cobertura {pct(a['cobT'])}, {miles(a['emp'], 1)} puestos. A favor: {' '.join(a['pros'])} En contra: {' '.join(a['contras'])} {a['uso']}")
add(tabla(['Elección inicial', 'Lo que se aprende', 'Mejor decisión medida', 'Efectivo externo', 'VAN económico', 'Cobertura'], [[t['eleccion'], t['aprende'], t['decision'], usd(t['ext']), usd(t['e20']), pct(t['cobT'])] for t in F['transiciones']]))
add('## 24. Oportunidades futuras')
add('Estas mejoras no se suman a las proyecciones.')
for o in F['oportunidades']:
    add(f"- **{o['n']}.** {o['d']}")
add(tabla(['Palanca medida sobre la cobertura máxima', 'Aporte anual', 'VAN económico', 'Efectivo externo', 'Qué la limita'], [[p['n'], usds(p['apT']), usds(p['e20']), usds(p['ext']), lista(p['limita'])] for p in F['palancas']]))
add(tabla(['Combinación con más tierra y agua de seca', 'Efectivo externo', 'VAN económico', 'Cobertura', 'Pico de jornales'], [[d['n'], usd(d['ext']), usd(d['e20']), pct(d['cobT']), miles(d['hpico'])] for d in F['diag60']]))
add('## 25. Limitaciones')
for t in F['limitaciones']:
    add('- ' + t)

# ---------------------------------------------------------------- 26
add('## 26. Metodología y fuentes')
add('- El modelo simula cada propuesta mes a mes de 2027 a 2051. La escala y el año de cada actividad, obra e instalación surgen de un modelo de programación entera mixta con reglas biológicas, con restricciones de tierra, trabajo mensual, agua mensual, mercado, producción propia y efectivo. Las decisiones de inversión llegan hasta 2045 y de 2046 a 2051 la explotación sigue en régimen.')
add('- El efectivo externo son los aportes de la Orden que cubren el déficit de la caja mensual acumulada, con capital de trabajo y un mes de reserva de egresos operativos.')
add('- Los controles automáticos verifican los indicadores de las tres propuestas, los presupuestos, la cobertura, el empleo, las fuentes y usos, la caja mensual, los balances físicos, el agua, las reglas biológicas y la coincidencia entre el modelo, la planilla y la plataforma.')
add(tabla(['Fuente', 'Tipo', 'Fecha'], [[f['t'], f['tipo'], f['fecha']] for f in D['fuentes']]))

# ---------------------------------------------------------------- orden de lectura
ORDEN = ['Resumen ejecutivo', 'Supuestos comunes', 'Caracterización del predio', 'Diagnóstico territorial', 'Recursos hídricos', 'Distribución territorial', 'Infraestructura',
         'Fundamentos agronómicos', 'Desarrollo por actividad', 'Evolución productiva anual', 'Autoconsumo', 'Comercialización', 'Comparación de las tres propuestas',
         'Alternativas estratégicas', 'Inversiones, equipos y capital de trabajo', 'Rentabilidad', 'Transferencias', 'Cobertura', 'Empleo', 'Cronograma',
         'Plan ejecutable y decisiones condicionadas', 'Validaciones pendientes', 'Escenarios adversos', 'Limitaciones', 'Oportunidades futuras', 'Metodología y fuentes']
import re as _re
_pre, _sec = [], {}
_cur = None
for x in L:
    m_ = _re.match(r'## \d+\. (.+)$', x)
    if m_: _cur = m_.group(1); _sec[_cur] = []
    (_sec[_cur] if _cur else _pre).append(x)
assert set(_sec) == set(ORDEN), (set(_sec) ^ set(ORDEN))
L = _pre + [y for k, t in enumerate(ORDEN) for y in [f'## {k + 1}. {t}'] + _sec[t][1:]]

open(SAL, 'w', encoding='utf-8').write('\n\n'.join(L) + '\n')
print('documento', SAL, len('\n\n'.join(L)) // 1024, 'KB')
