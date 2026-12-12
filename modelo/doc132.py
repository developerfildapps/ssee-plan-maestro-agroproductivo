"""Documento consolidado de la versión 13.2 generado desde public/data/proyecto.json.
Uso: python3 doc132.py <proyecto.json> <limitaciones.md> <salida.md>
"""
import json
import sys

D = json.load(open(sys.argv[1], encoding='utf-8'))
LIM = open(sys.argv[2], encoding='utf-8').read().split('\n', 2)[2].strip()
SAL = sys.argv[3]


def miles(v, d=0):
    s = f'{v:,.{d}f}'
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def usd(v):
    return ('−' if round(v) < 0 else '') + 'USD ' + miles(abs(round(v)))


def pct(v):
    return miles(v * 100, 1) + ' %'


def tabla(cab, filas):
    t = ['| ' + ' | '.join(cab) + ' |', '| ' + ' | '.join(['---'] * len(cab)) + ' |']
    t += ['| ' + ' | '.join(str(c) for c in f) + ' |' for f in filas]
    return '\n'.join(t)


I = D['impl']
R = {i: I[i]['resumen'] for i in D['orden']}
inc = {(x['de'], x['a']): x for x in D['incremental']}
comp = D['avicola']['comparacion']
t = []
t.append('# Plan Maestro Agroproductivo · versión 13.2, documento consolidado')
t.append(f"Seminario de Pedro Pablo Gómez, Orden de San Elías. Sitio San Plácido, Jipijapa, Manabí. {D['meta']['fecha'][8:10]} de diciembre de 2026.")
t.append('Las cifras son proyecciones del modelo del proyecto. No son resultados obtenidos. El ahorro alimentario es comida que la casa deja de comprar y nunca se cuenta como efectivo disponible. Este documento reemplaza las cifras publicadas antes de la auditoría de cierre y de la corrección demográfica del 11 de diciembre de 2026. Las versiones anteriores se conservan.')

t.append('## Resultado de la versión 13.2 con la auditoría de cierre, la corrección demográfica y el sistema comercial profesional')
c, g = comp['conv'], comp['guad']
t.append(f"La unidad avícola queda en tres galpones de 12 × 90 m divididos en nueve secciones, con {miles(c['m2'])} m² de crianza. El techo sale de la densidad por mes, el ciclo de 60 días y la mortalidad para {miles(c['pollitos'])} pollitos ingresados y {miles(c['faenados'])} pollos faenados por año. Los 3.710 m² que admite el sitio quedan como capacidad disponible.")
t.append(f"El presupuesto de galpones de caña guadua con mano de obra de la Orden es una hipótesis: solo el cemento tiene precio publicado. Las implementaciones A y C usan el presupuesto de referencia de USD 70 por m² de obra relevado por la Orden y USD 30 por m² de equipo, sin cotización. La implementación B usa la guadua y queda condicionada a cotizaciones, cálculo estructural e inventario de caña.")
filas = []
for i in D['orden']:
    r = R[i]
    filas.append([f"{i} · {I[i]['nombre']}", D['metodos'][I[i]['metodo']]['n'], usd(r['ext']), r['mes_ext_txt'], usd(r['aporte']), usd(r['caja']), pct(r['cobertura']), r['anio60'], r['anio100'] or 'no llega', r['madura'], miles(r['emp'], 1)])
t.append(tabla(['Implementación', 'Construcción avícola', 'Efectivo externo máximo', 'Mes del pico', 'Aporte en régimen', 'Flujo monetario', 'Cobertura del gasto', 'Año del 60 %', 'Año del 100 %', 'Plena producción', 'Puestos'], filas))
t.append(f"Régimen: {D['meta']['regimen']}. Gasto anual del seminario en régimen: {usd(D['meta']['gasto'])}, con {miles(D['demografia']['central']['anual']['residentes'][20])} residentes. La cobertura de régimen usa ese gasto. Los años del 60 % y del 100 % comparan el aporte de cada año con el gasto de ese año. El efectivo externo máximo es el mayor déficit de la caja mensual acumulada, con capital de trabajo. En 2027 la inversión sigue el plan trimestral y la primera venta es en agosto. Desde 2028 el modelo carga la inversión de cada año en el primer trimestre, por eso los picos caen en marzo. La obra avícola se paga por secciones enteras de 360 m².")
t.append('Los topes nominales de las versiones anteriores ya no se usan como nombre. Cada implementación se nombra por el efectivo externo que el modelo mide.')

# ---- sistema comercial profesional (11/12/2026)
CM = D['comercial']; CN_ = {c['id']: c['n'] for c in CM['canales']}; LN_ = {l['id']: l['n'] for l in CM['localidades']}; LN_['FIN'] = 'Finca'
t.append('## Sistema comercial profesional')
t.append('La Orden eliminó la venta por pedidos individuales el 11 de diciembre de 2026. La producción propia se vende por cinco canales: comercio minorista independiente (carnicerías, pollerías, tiendas, minimercados, verdulerías y mercados municipales), institucional y gastronómico (restaurantes, hoteles, comedores, instituciones y comunidades religiosas), mayoristas y distribuidores, locales propios que venden solo productos de la finca y venta de grandes volúmenes en origen con retiro del comprador. Las escalas productivas no cambian.')
t.append('El modelo resuelve cada año la mezcla de canales que deja más excedente con la producción fija. Usa el precio neto de cada canal y localidad, la merma y las devoluciones, los incobrables, el costo financiero del plazo de pago, un camión liviano con furgón refrigerado, chofer y ayudante, el flete contratado para cargas de mayorista, el personal comercial y los locales con alquiler, adecuación, equipos, servicios, permisos y personal. Primero decide la red con el mercado maduro y después opera el año con la rampa real de clientes. Ningún local abre en 2027.')
t.append('El consumo por persona multiplicado por la población del área de compra da el mercado potencial de cada localidad. La parte que la Orden puede abastecer en cada canal es una hipótesis: no hay compradores identificados, compras validadas ni compromisos.')
AD = {i: {r['n']: r for r in I[i]['antes_comercial']} for i in D['orden']}
_f = lambda r, k: ('no llega' if r[k] is None else (pct(r[k]) if r['tipo'] == 'pct' else ('USD ' + miles(r[k], 2) if r['tipo'] == 'usd2' else (miles(r[k], 1) if r['tipo'] == 'n1' else (str(r[k]) if r['tipo'] == 'anio' else usd(r[k]))))))
for i in D['orden']:
    t.append(f"Implementación {i} · {I[i]['nombre']}: modelo anterior y modelo comercial profesional.")
    t.append(tabla(['Indicador', 'Modelo anterior', 'Modelo comercial profesional', 'Causa'], [[r['n'], _f(r, 'antes'), _f(r, 'despues'), r['causa']] for r in I[i]['antes_comercial']]))
t.append('Matriz de precios de los productos principales, en USD por unidad, para Pedro Pablo Gómez, Jipijapa, Paján y Puerto López.')
_p = lambda r, c: ('USD ' + miles(r['precios'][c]['pueblo'], 2)) if c in r['precios'] else 'no se vende'
t.append(tabla(['Producto', 'Unidad', 'Mayorista', 'Comercio', 'Institucional', 'Local propio', 'Origen', 'Certeza'], [[r['n'], r['u'], _p(r, 'MAY'), _p(r, 'MIN'), _p(r, 'INS'), _p(r, 'LOC'), _p(r, 'ORI'), r['cert']] for r in CM['matriz'][:12]]))
t.append('Red comercial de la implementación recomendada, promedio de 2042 a 2046.')
t.append(tabla(['Canal', 'Localidad', 'Clientes', 'Ventas por año', 'Costo comercial', 'Margen', 'Plazo de pago'], [[CN_[r['canal']], LN_[r['loc']], ('un local' if r['canal'] == 'LOC' else miles(r['clientes'], 1)), usd(r['ing']), usd(r['costo']), usd(r['margen']), (f"{r['plazo']} días" if r['plazo'] else 'contado')] for r in CM['impl']['C']['red']]))
t.append('Locales propios evaluados con la implementación C.')
t.append(tabla(['Localidad', 'Costo fijo por año', 'Margen adicional', 'Venta de equilibrio', 'Capacidad', 'Venta proyectada', 'Decisión'], [[e['n'], usd(e['fijo']), pct(e['tasa']), usd(e['equilibrio']) if e['equilibrio'] else 'no se alcanza', usd(e['capacidad']), usd(e['ventas']), e['decision']] for e in CM['locales_eval']]))
G_ = CM['impl']['C']['logistica']
t.append(f"Logística de la implementación C en régimen: {miles(G_['camiones'])} camión, {miles(G_['km'])} km y {miles(G_['viajes'])} viajes por año, USD {miles(G_['por_km'], 2)} por km y USD {miles(G_['por_kg'], 2)} por kg entregado. Con flete contratado el mismo recorrido costaría {usd(G_['flete_todo'])}. El camión propio conviene por encima de {miles(G_['km_equilibrio'])} km por año.")
t.append('Estrategias con la producción de la implementación C.')
t.append(tabla(['Estrategia', 'Aporte por año', 'VAN a 10 %', 'Efectivo externo', 'Locales'], [[e['n'], usd(e['aporte']), usd(e['van']), usd(e['ext']), ', '.join(f"{LN_[x[0]]} {x[1]}" for x in e['locales']) or 'ninguno'] for e in CM['estrategias'] + CM['locales_comp']]))
t.append('Sensibilidad de la implementación C a las hipótesis comerciales.')
t.append(tabla(['Cambio', 'Aporte por año', 'VAN a 10 %', 'Efectivo externo'], [[e['n'], usd(e['aporte']), usd(e['van']), usd(e['ext'])] for e in CM['sensibilidad']]))
t.append('Hoja de ruta: de agosto a diciembre de 2027 se ofrecen lotes propios a establecimientos reales de Pedro Pablo Gómez, Jipijapa, Paján y Puerto López, con precio por escrito y una planilla por establecimiento. Ningún establecimiento se contacta en nombre de la Orden sin su autorización. El primer local abre en Jipijapa en 2028 si se cumplen sus condiciones: un año de ventas a comercios de la localidad, tres locales relevados con contrato modelo, permisos y venta proyectada por encima del equilibrio.')

DM = D['demografia']; DP = DM['param']; AN = DM['central']['anual']
t.append('## Evolución del seminario y corrección demográfica')
t.append(f"Hoy viven en el seminario {DP['seminaristas0'] + DP['padres']} personas: {DP['seminaristas0']} seminaristas y {DP['padres']} padres. El gasto actual es {usd(DP['gasto_actual'])} por año, a {usd(DP['gasto_mes'])} por persona y por mes durante {DP['meses']} meses. Entran {DP['ingreso']} seminaristas por año y cada uno se forma durante {DP['duracion']} años. Los egresados no se quedan como padres residentes. Desde 2034 egresa por año la misma cantidad que entra y la casa queda en {miles(AN['residentes'][20])} residentes, con un gasto de {usd(DP['gasto_reg'])} por año. Los {DP['tope']} residentes son la capacidad máxima de la casa y no una meta: con 100 personas el gasto sería {usd(DP['gasto_max'])}.")
t.append(f"En diciembre la casa queda vacía por vacaciones. Ese mes no tiene gasto ni consumo y no cuenta como egreso. La población de cada año es el promedio de los {DP['meses']} meses con la casa ocupada.")
t.append(tabla(['Año', 'Seminaristas', 'Padres', 'Ingresos', 'Egresos', 'Población', 'Gasto'],
               [[str(2027 + y), miles(AN['seminaristas'][y], 1), miles(AN['padres'][y]), miles(AN['ingresos'][y]), miles(AN['egresos'][y]), miles(AN['residentes'][y], 1), usd(AN['gasto'][y])] for y in range(10)]))
t.append('Antes de la corrección el modelo comparaba el aporte con un gasto fijo de USD 495.000. El cálculo A deja los flujos productivos como estaban y cambia solo el gasto. El cálculo B suma los efectos directos de la nueva población: desde 2034 la casa consume menos, se vende más producto en el mercado local y baja el ahorro alimentario. Las decisiones productivas, las escalas, las superficies, las obras y el calendario de las cuatro implementaciones no cambian.')
t.append(tabla(['Implementación', 'Cobertura antes', 'Cálculo A', 'Cálculo B', 'Monetaria B', 'Año del 60 % antes y B', 'Año del 100 % antes y B', 'Efectivo externo antes y B'],
               [[f"{i} · {I[i]['nombre']}", pct(I[i]['antes_demo']['cobertura']), pct(I[i]['calculo_a']['cobertura']), pct(R[i]['cobertura']), pct(R[i]['cobertura_caja']),
                 f"{I[i]['antes_demo']['anio60']} y {R[i]['anio60']}", f"{I[i]['antes_demo']['anio100'] or 'no llega'} y {R[i]['anio100'] or 'no llega'}", f"{usd(I[i]['antes_demo']['ext'])} y {usd(R[i]['ext'])}"] for i in D['orden']]))
t.append("El efectivo externo sube un poco porque entre 2027 y 2033 la serie nueva tiene unas dos personas más que la anterior. El menor gasto institucional no se convierte en efectivo disponible para invertir. El empleo remunerado no cambia: el trabajo de la Orden no depende de la cantidad de seminaristas.")
t.append('Supuestos de la evolución demográfica:')
t.append('\n'.join('- ' + s for s in DM['supuestos']))

# ---- huerta, frutales y suero (11/12/2026)
AG = D['agro']; E = AG['especies']; reg5 = lambda v: sum(v[15:20]) / 5.0
t.append('## Huerta y frutales por especie y suero en la ración porcina')
t.append(f"La huerta de {miles(AG['huerta']['m2'])} m² rota once hortalizas en sectores con siembras escalonadas: {', '.join(E[e]['n'].lower() for e in E if E[e]['g'] == 'huerta')}. Los frutales llevan siete especies: {', '.join(E[e]['n'].lower() for e in E if E[e]['g'] == 'fruta')}. Cada especie tiene marco, rendimiento, calendario, precio, merma, acondicionamiento y consumo de la casa mes a mes. El suero de la quesería entra líquido en la ración de los cerdos que lo admiten por formulación de mínimo costo. Las superficies, las escalas, las obras y los calendarios aprobados no cambian.")
t.append(tabla(['Implementación', 'Aporte', 'Flujo monetario', 'Efectivo externo', 'VAN', 'Cobertura'],
               [[f"{i} · {I[i]['nombre']}", f"{usd(I[i]['antes_agro']['aporte'])} → {usd(R[i]['aporte'])}", f"{usd(I[i]['antes_agro']['caja'])} → {usd(R[i]['caja'])}",
                 f"{usd(I[i]['antes_agro']['ext'])} → {usd(R[i]['ext'])}", f"{usd(I[i]['antes_agro']['van'])} → {usd(R[i]['van'])}", f"{pct(I[i]['antes_agro']['cobertura'])} → {pct(R[i]['cobertura'])}"] for i in D['orden']]))
SC = I['C']['agro']['especies']; fruC = I['C']['agro']['fru_ha'][15]
t.append(f"Matriz por especie de la implementación recomendada, régimen (promedio de 2042 a 2046), en kg por año. Frutales en régimen: {miles(fruC, 2)} ha.")
t.append(tabla(['Especie', 'Superficie', 'Producción', 'Casa', 'Venta', 'Merma', 'Precio al comercio', 'Clase', 'Margen'],
               [[E[e]['n'], (f"{miles(sum(c['m2'] for c in E[e]['ciclos']))} m² sembrados" if E[e]['g'] == 'huerta' else f"{miles(next(f['share'] for f in AG['frutales']['especies'] if f['e'] == e) * fruC, 2)} ha"),
                 miles(SC[e]['prod']), miles(SC[e]['casa']), miles(SC[e]['venta']), miles(SC[e]['merma']), 'USD ' + miles(E[e]['pv'], 2), E[e]['clase'], usd(SC[e]['margen'])] for e in E if e in SC]))
t.append('Las especies evaluadas que no entran son ' + '; '.join(f"{x['n'].lower()}: {x['por'][0].lower() + x['por'][1:]}" for x in AG['huerta']['no_elegidas'] + AG['frutales']['no_elegidas']))
t.append(AG['frutales']['inventario']['nota'])
SUC = I['C']['suero']
desde_ = lambda u: next((str(2027 + y) for y, v in enumerate(u) if v > 0.5), 'no se usa')
t.append(f"Suero de la implementación recomendada en régimen: {miles(reg5(SUC['generado']))} litros generados, {miles(reg5(SUC['usado']))} en la ración de los cerdos de 25 a 60 kg, {miles(reg5(SUC['dmaiz']))} kg de maíz y {usd(reg5(SUC['dresto']))} de soya y otros insumos sustituidos por año. El ahorro bruto es de {usd(reg5(SUC['ahorro']))} y el manejo con jornales cuesta {usd(reg5(SUC['costo']) + reg5(SUC['jornales']) * SUC['param']['jornal'])}. Es transferencia interna: la quesería no lo factura.")
t.append(tabla(['Implementación', 'Suero generado, L', 'En la ración, L', 'Ahorro bruto', 'Manejo y jornales', 'Ahorro neto', 'Desde'],
               [[f"{i} · {I[i]['nombre']}", miles(reg5(I[i]['suero']['generado'])), miles(reg5(I[i]['suero']['usado'])), usd(reg5(I[i]['suero']['ahorro'])),
                 usd(reg5(I[i]['suero']['costo']) + reg5(I[i]['suero']['jornales']) * I[i]['suero']['param']['jornal']),
                 usd(reg5(I[i]['suero']['ahorro']) - reg5(I[i]['suero']['costo']) - reg5(I[i]['suero']['jornales']) * I[i]['suero']['param']['jornal']),
                 desde_(I[i]['suero']['usado'])] for i in D['orden']]))
t.append('Manejo y bioseguridad del suero:')
t.append('\n'.join('- ' + s for s in D['suero']['manejo']))

DS = D['destinos']; reg5 = lambda v: sum(v[15:20]) / 5.0
NOMP = lambda p: 'Maíz' if p == 'maiz' else D['productos'].get(p, {}).get('n', p)
t.append('## Destino de toda la producción')
t.append('Ningún producto queda sin destino. La casa consume primero, según la población de cada año, y el resto va a una planta propia, a un uso interno, a la venta o a una merma. Las escalas, las superficies, las obras y los calendarios de las cuatro implementaciones no cambian.')
t.append(tabla(['Producto', 'Implementaciones', 'Máximo sin destino en un año', 'Destino asignado'],
               [[c['n'], ', '.join(x['impl'] for x in c['por_impl']), f"{miles(max(x['maximo'] for x in c['por_impl']))} {c['u']}", c['destino']] for c in DS['incons']]))
t.append(tabla(['Implementación', 'Facturación', 'Flujo monetario', 'Aporte', 'Efectivo externo', 'Cobertura', 'Año del 100 %'],
               [[f"{i} · {I[i]['nombre']}", f"{usd(I[i]['antes_destino']['ventas'])} → {usd(R[i]['ventas'])}", f"{usd(I[i]['antes_destino']['caja'])} → {usd(R[i]['caja'])}",
                 f"{usd(I[i]['antes_destino']['aporte'])} → {usd(R[i]['aporte'])}", f"{usd(I[i]['antes_destino']['ext'])} → {usd(R[i]['ext'])}", pct(R[i]['cobertura']),
                 f"{I[i]['antes_destino']['anio100'] or 'no llega'} → {R[i]['anio100'] or 'no llega'}"] for i in D['orden']]))
_dx = [I[i]['antes_destino']['ext'] - R[i]['ext'] for i in D['orden']]
t.append(f"Las diferencias son chicas porque las cantidades sin destino eran chicas frente a la producción. El efectivo externo baja entre {usd(min(_dx))} y {usd(max(_dx))} porque el pollo y la leche que sobraban en los años de crecimiento ahora se venden o se transforman.")
t.append(tabla(['Parámetro', 'Valor', 'Clase', 'Origen'], [[x['n'], ('ver origen' if x['v'] is None else str(x['v']).replace('.', ',')) + (' ' + x['u'] if x['v'] is not None else ''), x['clase'], x['f']] for x in DS['param']]))
t.append('Ventas condicionadas a conseguir compradores, suma de 2027 a 2046: ' + '; '.join(f"{i} pollo {usd(I[i]['condicionado']['total']['pollo_mayorista'])}, legumbres {usd(I[i]['condicionado']['total']['legumbres'])}, maní en cáscara {usd(I[i]['condicionado']['total']['mani_cascara'])}" for i in D['orden']) + '.')
MXC = I['C']['matriz']; prods = sorted([p for p in MXC['fis'] if reg5(MXC['fis'][p]['produccion']) > 0.5], key=lambda p: -reg5(MXC['eco'][p]['aporte']))
t.append('Matriz de la implementación recomendada, promedio de 2042 a 2046, cada producto en su unidad:')
t.append(tabla(['Producto', 'Producción', 'Casa', 'Transformación', 'Uso interno', 'Venta', 'Merma', 'Sin destino', 'Facturación', 'Aporte'],
               [[NOMP(p)] + [miles(reg5(MXC['fis'][p][k])) for k in ('produccion', 'autoconsumo', 'transformacion', 'uso_interno', 'venta', 'merma', 'diferencia')] + [usd(reg5(MXC['eco'][p]['facturacion'])), usd(reg5(MXC['eco'][p]['aporte']))] for p in prods]))
t.append('Pendiente de validar:')
t.append('\n'.join('- ' + s for s in DS['pendientes']))

t.append('## Auditoría de cierre')
t.append('La auditoría revisó el proyecto, el modelo, los archivos, el proceso de datos, el código y la plataforma. Las cuatro implementaciones se volvieron a optimizar con los cerdos en ciclo completo y la unidad avícola de 3.240 m², y se volvieron a valuar con el calendario trimestral de 2027 y la obra avícola por secciones enteras.')
t.append(tabla(['Implementación', 'Efectivo externo antes', 'Después', 'Aporte antes', 'Después', '60 % antes', 'Después'],
               [[f"{i} · {I[i]['nombre']}", usd(I[i]['antes']['ext']), usd(I[i]['antes_demo']['ext']), usd(I[i]['antes']['aporte']), usd(I[i]['antes_demo']['aporte']), I[i]['antes']['a60'], I[i]['antes_demo']['anio60']] for i in D['orden']]))
t.append('Los valores de después son los del cierre de la auditoría, con el gasto fijo de USD 495.000. Los vigentes son los de la corrección demográfica.')
t.append(tabla(['Hallazgo', 'Gravedad', 'Problema', 'Corrección', 'Estado'], [[x['id'], x['sev'], x['prob'], x['corr'], x['estado']] for x in D['auditoria']['hallazgos']]))
t.append('## Cuánto aporta la Orden y cuándo')
t.append('Los aportes entran justo cuando la caja se quedaría sin fondos, así la caja nunca es negativa. El retiro al seminario es lo que puede salir al cierre de cada año sin que después haga falta otro aporte.')
t.append(tabla(['Año'] + [f"Aporte {i}" for i in D['orden']] + [f"Retiro {i}" for i in D['orden']],
               [[str(2027 + y)] + [usd(I[i]['fuentes']['anual']['aporte'][y]) for i in D['orden']] + [usd(I[i]['fuentes']['anual']['retiro'][y]) for i in D['orden']] for y in range(12)]))
FA = I['C']['fuentes']['anual']
t.append('Fuentes y usos de la implementación recomendada. Cada fila cumple: caja inicial + cobros + aportes − gastos − inversión fija − capital de trabajo − reposiciones − retiro = caja final.')
t.append(tabla(['Año', 'Caja inicial', 'Cobros', 'Aportes', 'Gastos', 'Inversión fija', 'Capital de trabajo', 'Reposiciones', 'Retiro', 'Caja final'],
               [[str(2027 + y)] + [usd(FA[k][y]) for k in ('caja_inicial', 'cobros', 'aporte', 'gastos', 'inv_fija', 'capital_trabajo', 'reposicion', 'retiro', 'caja_final')] for y in range(12)]))
t.append('## Diferencias entre implementaciones')
ac, ab, bc = inc[('A', 'C')], inc[('A', 'B')], inc[('B', 'C')]
t.append(f"A y C usan el mismo método de construcción. C pone {usd(ac['capital'])} más de efectivo externo, adelanta {ac['adelanto60']} años el 60 % del gasto y suma {usd(ac['van'])} de VAN. El capital adicional se recupera en {ac['recupero_txt']}.")
t.append(f"B cambia el método de construcción. Frente a A pone {usd(ab['capital'])} más y suma {usd(ab['van'])} de VAN. Frente a B, la recomendada pone {usd(bc['capital'])} más y tiene {usd(-bc['van'])} menos de VAN. Ese capital adicional {bc['recupero_txt']}.")
filas = []
for m in D['metiso']:
    p = m['pasos'] if 'pasos' in m else []
    for x in p:
        filas.append([usd(m['tope']), x['paso'], usd(x['ext']), usd(x['aporte']), usd(x['van']), x['a60']])
if filas:
    t.append('El efecto de la guadua se aisló con el mismo tope de efectivo, cambiando un componente por vez.')
    t.append(tabla(['Tope', 'Paso', 'Efectivo externo máximo', 'Aporte', 'VAN', 'Año del 60 %'], filas))
for par, sw in D['causal']['swaps'].items():
    t.append(f"Paso de {sw['base']} a {sw['destino']} por grupo de decisiones, con el resto del plan fijo. La diferencia total es {usd(sw['total'])}. La suma de los efectos individuales da {usd(sw['suma_individual'])} y el resto, {usd(sw['interaccion'])}, es la interacción entre grupos.")
    t.append(tabla(['Grupo de decisiones', 'Cambio de efectivo externo', 'Cambio de aporte', 'Cambio de VAN'],
                   [[e['nombre'], usd(e['ext']), usd(e['aporte']), usd(e['van'])] for e in sw['efectos']]))

t.append('## Unidad avícola')
items = [('Superficie de crianza (m²)', 'm2'), ('Cubierta (m²)', 'cubierta'), ('Aves simultáneas, media', 'sim_media'), ('Aves simultáneas, máximo', 'sim_max'),
         ('Pollitos ingresados por año', 'pollitos'), ('Pollos faenados por año', 'faenados'), ('Carne en canal (kg por año)', 'carne'), ('Alimento (t por año)', 'alimento'),
         ('Agua (m³ por año)', 'agua'), ('Obra de galpones (USD)', 'obra'), ('Equipo (USD)', 'equipo'), ('Capital de trabajo (USD)', 'ct'), ('Jornales de obra', 'jor_obra')]
filas = []
for n, k in items:
    filas.append([n] + [('sin dato' if comp[x].get(k) is None else miles(comp[x][k])) for x in ('conv', 'guad')])
t.append(tabla(['Concepto', '3.240 m², presupuesto de referencia', '3.240 m², guadua'], filas))
t.append('El ciclo es de 60 días: 42 de crianza, 3 de retiro y 15 de limpieza y vacío sanitario. La densidad cambia por mes según la temperatura, entre 18 y 24 pollos por m², con la guía Ross 2025 para clima cálido. El agua avícola incluye bebida, lavado, faena y personal: 0,185 m³ por lote y por mes.')
t.append('El sitio sur-sudeste ocupa 0,68 ha de bosque y unos 0,3 ha de camino. Necesita autorización de desmonte. Los galpones quedan a 583 m del seminario y a 723 m del punto de referencia de Lepanto usado para la distancia de olor.')

t.append('## Normativa de Agrocalidad')
t.append('El numeral 13.1.3 de la Resolución 0286 pide 3 km entre una granja avícola y una granja porcina comercial, con excepción para las granjas porcícolas del mismo propietario con bioseguridad y operación independiente. El numeral 6.1.3 de la Resolución 0287 exime de los 3 km a las granjas porcinas de ciclo completo con faenamiento propio y a las granjas avícolas del mismo propietario, con bioseguridad y sin contaminación cruzada. No nombra otras granjas porcinas del mismo propietario. La aplicación a este predio se consulta formalmente antes de construir. El texto de la consulta está en el anexo.')
t.append(tabla(['Numeral', 'Requisito', 'Excepción'], [[x['n'], x['t'], x['exc'] or ''] for x in D['norma']['r0286'] + D['norma']['r0287']]))

t.append('## Pruebas de estrés sobre la implementación recomendada')
t.append(tabla(['Cambio', 'Efectivo externo máximo', 'Aporte', 'Cobertura', 'Año del 60 %'],
               [[e['cambio'], usd(e['ext']), usd(e['aporte']), pct(e['aporte'] / D['meta']['gasto']), e['anio60'] or 'no llega'] for e in D['estres']]))

t.append('## Plan de ejecución 2027')
t.append(tabla(['Trimestre', 'Tarea en la recomendada', 'Diferencia en A', 'Responsable', 'Condición'], [[x['t'], x['n'], ((x['por_impl']['A'] or 'no corresponde') if x.get('por_impl') and x['por_impl']['A'] != x['n'] else ''), x['resp'], x.get('cond') or ''] for x in D['ejecucion']]))
t.append(tabla(['Implementación'] + list(next(iter(D['desembolsos27'].values())).keys()),
               [[i] + [usd(v) for v in D['desembolsos27'][i].values()] for i in D['orden']]))

t.append('## Validaciones pendientes')
t.append(tabla(['Código', 'Validación', 'Qué se mide', 'Plazo', 'Responsable', 'Condiciona', 'Si el resultado es desfavorable'],
               [[x['id'], x['n'], x['que'], x['cuando'], x['quien'], x['condiciona'], x['desfavorable']] for x in D['validaciones']]))

t.append('## Inconsistencias corregidas en la auditoría')
t.append(tabla(['Inconsistencia', 'Dónde estaba', 'Corrección', 'Estado'], [[x['n'], x['donde'], x['corr'], x['estado']] for x in D['inconsistencias']]))

t.append('## Limitaciones')
t.append(LIM.replace('## ', '### '))

t.append('## Archivos del proyecto')
t.append(tabla(['Archivo', 'Versión', 'Estado', 'Desactualizado'], [[x['arch'], x['ver'], x['estado'], x['desact']] for x in D['inventario']]))

t.append('## Anexo: consulta a Agrocalidad')
t.append(D['avicola']['consulta'])

_PUB = [('las cuatro implementaciones', 'las implementaciones'), ('Las cuatro implementaciones', 'Las implementaciones'), ('cuatro implementaciones', 'implementaciones')]
def _pub(s):
    for a_, b_ in _PUB: s = s.replace(a_, b_)
    return s
open(SAL, 'w', encoding='utf-8').write(_pub('\n\n'.join(t)) + '\n')
print('escrito', SAL)
