"""Genera el documento del Plan Maestro (Markdown) a partir de public/data/proyecto.json.
Uso: python3 scripts/documento.py <salida.md>. Luego pandoc lo convierte a Word con la plantilla."""
import json, sys, os
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(RAIZ, 'public', 'data', 'proyecto.json')))
P = D['props']; BA = D['comparacion']['BA']; CA = D['comparacion']['CA']; R = D['escenarios']['resumen']; RO = P['C']['rodeo']
def f(v, d=0):
    s = f'{abs(v):,.{d}f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return ('−' if round(v, d) < 0 else '') + s
def usd(v): return ('−USD ' if round(v) < 0 else 'USD ') + f(abs(v))
def pct(v, d=1): return f(v * 100, d) + ' %'
def reg(a): return sum(a[15:25]) / 10
def tabla(cab, filas, der=()):
    al = ['---:' if i in der else ':---' for i in range(len(cab))]
    return '\n'.join(['| ' + ' | '.join(cab) + ' |', '| ' + ' | '.join(al) + ' |'] + ['| ' + ' | '.join(str(c) for c in fi) + ' |' for fi in filas]) + '\n'
I = {p: P[p]['ind'] for p in 'ABC'}
L = []; w = L.append
w('---\ntitle: "Plan Maestro Agroproductivo"\nsubtitle: "Seminario de Pedro Pablo Gómez · Orden de San Elías · Jipijapa, Manabí, Ecuador"\ndate: "Diciembre de 2026"\nlang: es\n---\n')
w('# Resumen\n')
w(f'La comunidad del Seminario de Pedro Pablo Gómez gasta hoy {usd(D["meta"]["gasto_actual"])} por año. Con el ingreso previsto de ocho seminaristas por año, el gasto crece hasta un promedio de {usd(D["meta"]["gasto_regimen"])} entre 2042 y 2051. Este plan ordena una explotación agropecuaria propia en el predio de {f(D["territorio"]["total_ha"], 2)} ha para cubrir una parte creciente de ese gasto con transferencias de dinero y con alimentos producidos en la finca.\n')
w('El plan presenta tres estrategias según el capital que autorice la Orden. Las tres usan la misma tierra y el mismo método.\n')
w(tabla(['Indicador'] + [f'{p} · {P[p]["nombre"]}' for p in 'ABC'], [
    ['Presupuesto autorizado'] + [usd(P[p]['tope']) for p in 'ABC'], ['Efectivo externo necesario'] + [usd(I[p]['ext']) for p in 'ABC'],
    ['Capital sin comprometer'] + [usd(I[p]['sin_comprometer']) for p in 'ABC'], ['Transferencia anual en régimen'] + [usd(I[p]['treg']) for p in 'ABC'],
    ['Autoconsumo anual en régimen'] + [usd(I[p]['evit']) for p in 'ABC'], ['Cobertura del gasto en régimen'] + [pct(I[p]['cobT']) for p in 'ABC'],
    ['Cobertura acumulada 2027-2041'] + [pct(I[p]['cob41']) for p in 'ABC'], ['Primera transferencia'] + [str(int(I[p]['prim'])) for p in 'ABC'],
    ['VAN económico'] + [usd(I[p]['e20']) for p in 'ABC'], ['Empleo contratado (puestos)'] + [f(I[p]['emp'], 1) for p in 'ABC']], der=(1, 2, 3)))
w(f'A pide el menor aporte, transfiere desde {int(I["A"]["prim"])} y tiene el mayor beneficio institucional descontado. B pide {usd(BA["capital"])} más de aporte y a cambio transfiere {usd(BA["transferencia"])} más por año en régimen y emplea {f(BA["empleo"], 1)} personas más. Ese capital adicional rinde ' + (f'{pct(BA["tir_mon"])} por año, en dinero y con autoconsumo.' if pct(BA["tir_mon"]) == pct(BA["tir_inst"]) else f'entre {pct(BA["tir_mon"])} y {pct(BA["tir_inst"])} por año.') + '\n')
w(f'C empieza en 2028 con una granja porcina de reproducción propia y cría ganado vacuno para la casa en un lote anexado de 11 ha. Transfiere desde {int(I["C"]["prim"])} y produce {pct(RO["auto_37_51"])} de la carne vacuna de la casa entre 2037 y 2051. Pide {usd(CA["capital"])} más de aporte que A y en régimen transfiere {usd(-CA["transferencia"])} menos por año. Tiene el menor VAN económico de las tres.\n')
w(f'Las cifras de cobertura de {pct(I["A"]["cobT"])}, {pct(I["B"]["cobT"])} y {pct(I["C"]["cobT"])} describen el régimen de A, B y C, de 2042 a 2051. Hasta 2041 la cobertura acumulada es de {pct(I["A"]["cob41"])} en A, {pct(I["B"]["cob41"])} en B y {pct(I["C"]["cob41"])} en C. En todo el horizonte 2027-2051 es de {pct(I["A"]["cob51"])}, {pct(I["B"]["cob51"])} y {pct(I["C"]["cob51"])}.\n')
w('Las cifras son proyecciones del modelo del proyecto, no resultados obtenidos. Dependen de validaciones pendientes: el régimen tributario, la unidad comercial, el rendimiento y el comprador de la guadua, el sitio de granjas y los permisos sanitarios. C depende además del rodeo inicial, del relevamiento del lote anexado, de la genética porcina y de los compradores de cerdo en pie.\n')

w('# 1. La institución y su necesidad\n')
dm = D['demografia']['param']
w(f'La Orden de San Elías forma sacerdotes en el Seminario de Pedro Pablo Gómez, en el sitio San Plácido, parroquia Pedro Pablo Gómez, cantón Jipijapa, provincia de Manabí. Hoy viven en el seminario {dm["seminaristas0"]} seminaristas y {dm["padres"]} padres. La Orden prevé el ingreso de {dm["ingreso"]} seminaristas por año y una formación de {dm["duracion"]} años.\n')
w(f'El gasto se estima en {usd(dm["gasto_mes"])} por persona y por mes durante {dm["meses"]} meses. La comunidad crece hasta 76 personas y el gasto se estabiliza en {usd(D["meta"]["gasto_regimen"])} por año.\n')
w('Supuestos demográficos:\n')
for s in D['demografia']['supuestos']: w(f'- {s}')
w('')
w('# 2. Los recursos\n')
w('## Tierra\n')
w(f'El predio mide {f(D["territorio"]["total_ha"], 2)} ha según el levantamiento topográfico de 2025. El bloque norte reúne el seminario, la obra de Lepanto, el núcleo con la bomba y los tanques, la tierra abierta y un bajo que se anega con lluvias fuertes. El bloque sur tiene 48,83 ha de bosque. El bosque se conserva.\n')
cls = [(v['n'], v['disponible'], v['usada']['A'], v['usada']['B'], v['usada']['C']) for v in D['territorio']['clases'].values() if v['disponible'] > 0 and not v.get('anexo')]
w(tabla(['Clase de tierra', 'Disponible (ha)', 'Usada por A', 'Usada por B', 'Usada por C'], [[n, f(a, 2), f(b, 2), f(c, 2), f(d, 2)] for n, a, b, c, d in cls] +
        [['Total', f(sum(x[1] for x in cls), 2), f(sum(x[2] for x in cls), 2), f(sum(x[3] for x in cls), 2), f(sum(x[4] for x in cls), 2)]], der=(1, 2, 3, 4)))
AX = D['territorio']['anexo']
w(f'La Orden suma un lote anexado de {f(AX["ha"])} ha. {AX["nota"]} {AX.get("alambrado", "")} Solo C lo usa, entero, para la cría bovina. El modelo supone {pct(AX["aprovechable_central"], 0)} aprovechable, {f(AX["ha"] * AX["aprovechable_central"], 1)} ha. El lote no se suma a la tabla anterior.\n')
SC = D['territorio']['sitios_cerdos_C']
w(tabla(['Sitio de cerdos de C', 'Desde', 'Madres', 'Corrales (m²)', 'Construida (m²)', 'Estado'],
        [[SC['sitio1']['n'], str(SC['sitio1']['desde']), SC['sitio1']['madres'], f(SC['sitio1']['corrales_m2']), f(SC['sitio1']['construida_m2']), 'Pendiente de decisión de la Orden'],
         [SC['sitio2']['n'], str(SC['sitio2']['desde']), SC['sitio2']['madres'], f(SC['sitio2']['corrales_m2']), f(SC['sitio2']['construida_m2']), SC['sitio2']['estado']]], der=(1, 3, 4)))
w(SC['nota'] + '\n')
w('## Agua\n')
w('La bomba existente de 2 HP llena en unas 3 horas dos tanques que suman 10.000 litros. El predio admite nuevas perforaciones y lo cruza un arroyo casi permanente. El agua está comprobada. Lo pendiente es la ubicación física de los reservorios y la albarrada previstos.\n')
w(f'En la estación seca la demanda mensual supera el agua que entra ese mes. La diferencia se cubre con agua almacenada: {f(P["A"]["agua"]["capacidad"])} m³ de capacidad en A, {f(P["B"]["agua"]["capacidad"])} m³ en B y {f(P["C"]["agua"]["capacidad"])} m³ en C. El modelo no registra faltantes.\n')
w('## Trabajo\n')
w(f'Siete personas de la Orden trabajan en la explotación: {f(D["meta"]["jornales_orden"])} jornales por año, valorados a USD 20 por jornal en el VAN económico. La transformación y la venta usan personal contratado.\n')
w('## Límites fijados por la Orden\n')
for s in ['El bosque del bloque sur se conserva. El sitio de granjas propuesto tiene bosque y requiere una decisión de la Orden.', 'Todo lo que se vende es producción propia o su transformación. No hay compra y reventa.',
          'La caña usada en obras propias no se cuenta además como caña vendida.', 'La mano de obra de la Orden tiene costo y tope. Los ahorros de alimentos no se cuentan como ingresos de dinero.', 'La tecnificación no tiene como fin reemplazar trabajadores.']:
    w(f'- {s}')
w('')

w('# 3. El sistema productivo\n')
w('La guadua y los cultivos empiezan en los primeros años. El molino de balanceado usa maíz propio y comprado para alimentar las aves y los cerdos. En A y B, las granjas de pollos y cerdos, la faena y los chacinados empiezan en 2037 solo si la regla de crecimiento lo permite en 2036. En C la granja porcina empieza en 2028 y los pollos parrilleros, la faena avícola y el chorizo en 2036, si la regla de decisión de fines de 2027 lo permite. C suma un núcleo de aves de doble propósito y la cría bovina para la casa.\n')
grupos = {}
for a in D['actividades_def'].values(): grupos.setdefault(a['grupo'], []).append(a)
filas = []
for g in ['Guadua', 'Cultivos', 'Café y cacao', 'Apicultura', 'Acuicultura', 'Avicultura', 'Porcicultura', 'Ganadería bovina', 'Agroindustria']:
    for a in grupos.get(g, []):
        cond = a['a'] in ('POC', 'CEC', 'CEK', 'CER', 'CHP', 'POL', 'CRP')
        esc = lambda x: f'{f(x["nivel_reg"], 2)} desde {x["inicio"]}' if x and x['nivel_reg'] > 1e-6 else 'no'
        filas.append([a['n'], g, a['u']] + [esc(P[p]['actividades'].get(a['a'])) for p in 'ABC'] + ['Condicionada' if cond else 'Incluida'])
w(tabla(['Actividad', 'Grupo', 'Unidad', 'Escala en A', 'Escala en B', 'Escala en C', 'Condición'], filas))
w('Las tres estrategias usan 6,0 ha de vegetación secundaria del bloque norte con menos de 15° en rotación anual: maní y descanso con abono verde en A y B, maní y maíz para las granjas en C. En A y C el maní de la ladera abierta alterna con ese bloque. Las tres siembran arroz de invierno en toda la hectárea del borde del bajo. A suma 2 ha de café con manejo técnico bajo sombra desde 2033 y B 1 ha desde 2032, después de una parcela de prueba plantada en 2030.\n')
U = D['territorio']['uso']; CN = D['territorio']['categorias']
w(tabla(['Hectáreas en uso en régimen', 'A', 'B', 'C'], [[CN[c]] + [f(U[p]['categorias'][c], 2) for p in 'ABC'] for c in CN] + [['En uso dentro del lindero'] + [f(U[p]['usada'], 2) for p in 'ABC'], ['Parte del predio'] + [pct(U[p]['pct_predio']) for p in 'ABC'], ['Libre en las clases productivas'] + [f(U[p]['libre_total'], 2) for p in 'ABC']], der=(1, 2, 3)))
w('Cada hectárea se cuenta una vez. El descanso de la rotación está dentro de la superficie agrícola. El lote anexado de C queda fuera del lindero.\n')
w('## Cría bovina y animales propios de C\n')
w(f'C empieza en 2027 con dos vacas Cebú y sus dos crías en el lote anexado. El rodeo crece con sus propias crías: retiene hembras como vientres y faena los machos para la casa. Vende solo los animales que el lote no sostiene. No hay lechería ni quesería. Entre 2037 y 2051 el rodeo da {pct(RO["auto_37_51"])} de la carne vacuna de la casa y pide unos {f(RO["jornales"][24])} jornales por año en régimen.\n')
CG = P['C']['granjas']; TR = RO['tabla']
w(f'La granja porcina cría con madres propias desde 2028. Vende cerdos en pie hasta {CG["cerdos"]["venta_en_pie_hasta"]} y desde 2035 faena en camal para el chorizo, el comedor y la venta. El núcleo de unas 20 gallinas de doble propósito da huevos y pollo de campo para la casa.\n')
w(tabla(['Año', 'Bovinos al cierre', 'Vacas', 'Carne vacuna propia (kg)', 'Consumo de la casa (kg)', 'Parte propia', 'Madres porcinas', 'Cerdos terminados', 'Cerdo en pie vendido (kg)', 'Gallinas'],
        [[str(a), f(TR[a - 2027]['stock_final'], 1), f(TR[a - 2027]['vacas'], 1), f(RO['carne_kg'][a - 2027]), f(RO['demanda_kg'][a - 2027]), pct(RO['carne_kg'][a - 2027] / RO['demanda_kg'][a - 2027], 0), f(CG['cerdos']['madres'][a - 2027], 1), f(CG['cerdos']['faenados'][a - 2027]), f(CG['cerdos']['kg_pie'][a - 2027]), f(CG['aves']['gallinas'][a - 2027])]
         for a in (2027, 2029, 2031, 2034, 2036, 2038, 2041, 2045, 2051)], der=tuple(range(10))))
w('Las cabezas son promedios del modelo al cierre de cada año.\n')
w('## Guadua\n')
G = D['guadua']; m = G['modelo']
w(f'Las tres estrategias plantan 17,5 ha de guadua en 2028 y 2029: en riberas y fondos de valle, en laderas fuertes y en el bajo. La cosecha empieza en el quinto año y llega a pleno en el sexto. La planta de preservado empieza a operar en 2032.\n')
w(f'El modelo supone {f(m["culmos_ha"])} culmos maduros por ha y año, una pieza comercial por culmo, {pct(m["comercializable"], 0)} comercializable y {f(m["unidades_ha"])} unidades por ha en riberas y bajo. El largo de la pieza no está acordado. El precio central es {usd(m["precio"])} por caña preservada y el conservador {usd(m["precio_conservador"])}. Ni el precio ni el rendimiento están probados en el predio. El comprador es potencial: {G["precio"]["comprador"].lower()}.\n')
w(tabla(['Lectura', 'Culmos por ha', 'Piezas por culmo', 'Largo', 'Unidades por ha', 'Rendimiento frente al modelo'], [[l['lectura'], f(l['culmos']), f(l['piezas']), l['largo'], f(l['unidades']), pct(l['fy'], 0)] for l in G['lecturas']], der=(1, 2, 4, 5)))
w('Validaciones antes de ampliar la plantación (2028):\n')
for s in G['validacion']['antes_plantacion']['items']: w(f'- {s}')
w('\nValidaciones antes de construir la planta de preservado (2032):\n')
for s in G['validacion']['antes_planta']['items']: w(f'- {s}')
w('')
PC = D['guadua']['precios']; NV = dict(A='A', B='B', C='C', A200='A con USD 200.000')
w('## Precio de la caña\n')
w('Cada caso cambia solo el precio de la caña preservada; los dos últimos combinan USD 5 con la maduración prudente o con 80 % del rendimiento. Resultados con la regla de crecimiento.\n')
filas = []
for v in ('A', 'B', 'C', 'A200'):
    for e in PC['escenarios']:
        x = next(r for r in PC['filas'] if r['variante'] == v and r['escenario'] == e['k']); a = x['adaptativa']
        filas.append([NV[v], e['nombre'], x['decision'], usd(a['ext']), 'sí' if x['criterios']['presupuesto'] else 'no', usd(a['e20']), usd(a['treg']), pct(a['cobT']), str(int(a['madur'])) if a['madur'] else 'sin maduración'])
w(tabla(['Estrategia', 'Caso', 'Granjas', 'Efectivo externo', 'En presupuesto', 'VAN económico', 'Transferencia de régimen', 'Cobertura de régimen', 'Maduración'], filas, der=(3, 5, 6, 7)))
w('Un precio menor y un rendimiento menor no son lo mismo. Con un precio menor se cosecha y se preserva la misma cantidad de caña: los costos y el trabajo siguen iguales y baja solo el ingreso. Con un rendimiento menor hay menos cañas: baja el ingreso, la planta de preservado se arma con menos módulos y cuesta menos, y el trabajo de mantenimiento por hectárea sigue igual. ' + f'En A, la caña a USD 5 deja un VAN económico de {usd(next(r for r in D["guadua"]["precios"]["filas"] if r["variante"] == "A" and r["escenario"] == "precio_cana_5")["adaptativa"]["e20"])} con la regla de crecimiento. Con la caña a USD 7 y 80 % del rendimiento queda en {usd(D["escenarios"]["resultados"]["A"]["rend_0,8"]["adaptativa"]["e20"])}.\n')
w('## Regla de crecimiento condicionado\n')
w(f'En A y B, en {D["regla"]["anio_decision"]}, antes de julio y de los primeros pagos de sus obras, la Orden decide si ejecuta la etapa pecuaria. La etapa se ejecuta solo si se cumplen las cuatro condiciones:\n')
for i, s in enumerate(D['regla']['condiciones'], 1): w(f'{i}. {s}')
RC = D['regla']['C']
w(f'\nEn C la regla decide a fines de {RC["anio_decision"]}. {RC["momento"]}. {RC["que"]} Condiciones:\n')
for i, s in enumerate(RC['condiciones'], 1): w(f'{i}. {s}')
w('\nA fines de 2027 C conoce: ' + '; '.join(x[0].lower() + x[1:] for x in RC['observables']) + '. Todavía no conoce: ' + '; '.join(x[0].lower() + x[1:] for x in RC['no_observables']) + '.\n')
w(f'{RC["resultado"]} {RC["rodeo"]}\n')
w('\nEn A y B, si alguna condición falla, la etapa se posterga o no se ejecuta. Postergarla corre también sus obras, rutas de reparto y personal. No ejecutarla elimina las obras y costos futuros que solo servían a la etapa; lo ya pagado se conserva. Las rutas de reparto previstas se mantienen solo si las actividades que siguen las aprovechan. La guadua, los cultivos y la tilapia siguen igual.\n')

w('# 4. Las estrategias\n')
for p, txt in [('A', 'Pide el menor aporte y es la más eficiente: tiene el mayor VAN económico y el mayor beneficio institucional descontado, y transfiere desde 2032. Conviene si la Orden quiere arriesgar poco capital y recibir dinero pronto.'),
               ('B', 'Granjas de pollos y cerdos más grandes y un segundo local de venta. Cubre más gasto en régimen y emplea más personas. Conviene si la Orden prioriza la cobertura del gasto en régimen y el empleo.'),
               ('C', f'Granja porcina con reproducción propia desde 2028, núcleo de aves de doble propósito y cría bovina en el lote anexado de 11 ha. Transfiere desde {int(I["C"]["prim"])} y desde 2038 produce la mitad de la carne vacuna de la casa. Vende solo el ganado que sobra y no produce leche ni queso para la venta. Tiene el menor VAN económico de las tres. Conviene si la Orden prioriza criar sus propios animales y abastecer de carne a la casa, y acepta resignar valor económico frente a A.')]:
    w(f'## {p} · {P[p]["nombre"]}\n\n{txt}\n')
filas = [['Presupuesto autorizado', 'tope', 'usd'], ['Efectivo externo necesario', 'ext', 'usd'], ['Capital sin comprometer', 'sin_comprometer', 'usd'], ['VAN monetario de la explotación', 'vancj', 'usd'],
         ['VAN económico', 'e20', 'usd'], ['Beneficio institucional neto descontado', 'bind', 'usd'], ['Transferencia anual en régimen', 'treg', 'usd'], ['Autoconsumo anual en régimen', 'evit', 'usd'],
         ['Cobertura del gasto en régimen', 'cobT', 'pct'], ['Cobertura acumulada 2027-2041', 'cob41', 'pct'], ['Cobertura acumulada 2027-2051', 'cob51', 'pct'], ['Transferencias acumuladas 2027-2041', 'T41', 'usd'],
         ['Transferencias acumuladas 2027-2051', 'T51', 'usd'], ['Autoconsumo acumulado 2027-2051', 'ev51', 'usd'], ['Primera transferencia', 'prim', 'anio'], ['Transferencias sostenidas desde', 'prims', 'anio'],
         ['Maduración', 'madur', 'anio'], ['TIR monetaria institucional', 'tir_mon', 'pct'], ['TIR institucional con autoconsumo', 'tir_inst', 'pct'], ['TIR de la explotación', 'tir_explotacion', 'pct'], ['Empleo contratado (puestos)', 'emp', 'emp']]
fmtv = lambda v, t: usd(v) if t == 'usd' else pct(v) if t == 'pct' else str(int(v)) if t == 'anio' else f(v, 1)
w('## Indicadores de las tres estrategias\n')
w(tabla(['Indicador', 'A', 'B', 'C'], [[n] + [fmtv(P[p]['tope'] if k == 'tope' else I[p][k], t) for p in 'ABC'] for n, k, t in filas], der=(1, 2, 3)))
w('Régimen es el promedio de 2042 a 2051. Tasa de descuento de 10 % anual, en dólares constantes.\n')
w('## Qué obtiene la Orden con más capital\n')
U = D['territorio']['uso']; sg = lambda v: ('+' if v > 0 else '') + f(v * 100, 1) + ' puntos'; sgu = lambda v: ('+' if round(v) > 0 else '') + usd(v)
tir = lambda v: 'no se puede calcular' if v is None else pct(v)
def difs(q, X):
    return [['Efectivo externo', sgu(X['capital'])], ['Transferencia anual en régimen', sgu(X['transferencia'])], ['Cobertura de régimen', sg(X['cobertura'])], ['Cobertura acumulada 2027-2041', sg(X['cob41'])],
            ['Primera transferencia', f'de {int(I["A"]["prim"])} a {int(I[q]["prim"])}'], ['VAN monetario', sgu(X['vancj'])], ['VAN económico', sgu(X['e20'])], ['Beneficio institucional neto descontado', sgu(X['bind'])],
            ['Rentabilidad incremental, en dinero', tir(X['tir_mon'])], ['Rentabilidad incremental, con autoconsumo', tir(X['tir_inst'])], ['Empleo contratado', ('+' if X['empleo'] > 0 else '') + f(X['empleo'], 1) + ' puestos'],
            ['Hectáreas en uso dentro del lindero', ('+' if U[q]['usada'] >= U['A']['usada'] else '') + f(U[q]['usada'] - U['A']['usada'], 2) + ' ha'], ['Escenarios adversos superados', f'{R["A"]["cumplen_todos"]} → {R[q]["cumplen_todos"]} de 23']]
w(tabla(['De A a B', 'Diferencia'], difs('B', BA), der=(1,)))
w(f'El capital adicional de B rinde menos que la tasa de descuento de 10 %. B se justifica si la Orden prioriza la cobertura del gasto en régimen y el empleo por encima del rendimiento del capital.\n')
w(tabla(['De A a C', 'Diferencia'], difs('C', CA) + [['Carne vacuna propia, 2037 a 2051', pct(RO['auto_37_51'])]], der=(1,)))
w('El capital adicional de C no se recupera en valor. Sumado todo el horizonte, el ingreso adicional de la Orden no devuelve su aporte adicional. Su rentabilidad incremental no se puede calcular. C se justifica si la Orden prioriza producir sus propios animales y la carne de la casa.\n')

w('# 5. Economía\n')
for p in 'ABC':
    a = P[p]['anual']
    w(f'## De la facturación a la transferencia, {p}\n')
    w(tabla(['Concepto, promedio 2042-2051', 'USD por año'], [['Facturación', usd(reg(a['ventas']))], ['Costos directos', usd(-reg(a['costos']))], ['Mano de obra contratada', usd(-reg(a['mano_obra']))],
        ['Estructura y coordinación', usd(-reg(a['estructura']))], ['Faena porcina contratada', usd(-reg(a['camal']))], ['Excedente operativo', usd(reg(a['excedente']))], ['Reposición de equipos', usd(-reg(a['reposicion']))],
        ['Inversión y capital de trabajo', usd(-(reg(a['inversion']) + reg(a['capital_trabajo'])))], ['Flujo monetario de la explotación', usd(reg(a['flujo']))], ['Transferencia al seminario', usd(reg(a['transferencia']))]], der=(1,)))
w('## Flujo anual\n')
for p in 'ABC':
    a = P[p]['anual']
    w(f'### Estrategia {p}\n')
    w('Por año calendario. La inversión cuenta en el año en que se paga.\n')
    w(tabla(['Año', 'Facturación', 'Excedente', 'Inversión pagada y reposición', 'Flujo', 'Aporte de la Orden', 'Transferencia', 'Autoconsumo', 'Cobertura'],
        [[str(2027 + k), f(a['ventas'][k]), f(a['excedente'][k]), f(a['inversion'][k] + a['reposicion'][k] + a['capital_trabajo'][k]), f(a['flujo'][k]), f(a['aporte_externo'][k]), f(a['transferencia'][k]), f(a['autoconsumo'][k]), pct(a['cobertura'][k])] for k in range(25)], der=tuple(range(1, 9))))
w('## Cómo se financian las inversiones\n')
w(f'Las inversiones se pagan con el excedente de la explotación. Los aportes de la Orden cubren los años en que el excedente no alcanza. A aporta {usd(I["A"]["ext"])} hasta {I["A"]["ultimo_aporte"]}, B {usd(I["B"]["ext"])} hasta {I["B"]["ultimo_aporte"]} y C {usd(I["C"]["ext"])} hasta {I["C"]["ultimo_aporte"]}. Capital autorizado no es capital aportado: la Orden aporta solo lo que la explotación necesita, hasta el techo que autoriza.\n')
w('## Empleo\n')
w(f'A crea {f(I["A"]["emp"], 1)} puestos contratados equivalentes de tiempo completo en régimen, B {f(I["B"]["emp"], 1)} y C {f(I["C"]["emp"], 1)}. Cada puesto equivale a 250 jornales por año. Las siete personas de la Orden trabajan además.\n')

w('# 6. Riesgos\n')
w('Cada estrategia se calculó de nuevo con 23 escenarios adversos. Cada escenario cambia un solo supuesto. Los escenarios no son probabilidades. Que una estrategia sea factible en el modelo no prueba que lo sea en el terreno ni ante Agrocalidad. Los precios de la caña forman un conjunto aparte.\n')
V = [('A', 'A'), ('B', 'B'), ('C', 'C'), ('A200', 'A con USD 200.000')]
w(tabla(['Criterio'] + [n for _, n in V], [[c['n']] + [f'{R[k]["cumplen"][c["k"]]} ({R[k]["plan_fijo"][c["k"]]})' for k, _ in V] for c in D['escenarios']['criterios']] +
        [['Todos los criterios a la vez'] + [f'{R[k]["cumplen_todos"]} ({R[k]["plan_fijo_todos"]})' for k, _ in V]], der=(1, 2, 3, 4)))
w('Escenarios que cumplen cada criterio, de 23. Plan adaptativo y, entre paréntesis, plan fijo.\n')
filas = []
for e in D['escenarios']['lista']:
    filas.append([e['nombre'], e['grupo_n']] + [f'{usd(D["escenarios"]["resultados"][k][e["k"]]["adaptativa"]["ext"])} / {usd(D["escenarios"]["resultados"][k][e["k"]]["adaptativa"]["e20"])}' for k in ('A', 'B', 'C', 'A200')])
w('## Efectivo externo y VAN económico por escenario\n')
w(tabla(['Escenario', 'Grupo', 'A', 'B', 'C', 'A con USD 200.000'], filas, der=(2, 3, 4, 5)))
w('En C la regla decide a fines de 2027 con la información de ese momento. Su resultado es el mismo en los 23 escenarios y su plan adaptativo coincide con su plan fijo.\n')
w('## Riesgos principales\n')
for t, q in [('Guadua', 'Rendimiento, unidad comercial, precio y comprador sin probar. Con caña a USD 5, el VAN económico de A con la regla de crecimiento es de ' + usd(next(r for r in PC['filas'] if r['variante'] == 'A' and r['escenario'] == 'precio_cana_5')['adaptativa']['e20']) + '.'), ('Mercado de carnes', 'Participación en el mercado, precio del pollo y compradores de chorizo no se pueden observar antes de 2036. C decide en 2027, antes de observar el mercado.'),
             ('Venta de cerdo en pie', 'C vende cerdos en pie de 2029 a 2034. No hay compradores confirmados ni precios cotizados para esa venta.'),
             ('Cría bovina en el lote anexado', f'El lote no tiene relevamiento de superficie aprovechable, agua, pastoreo ni capacidad de carga: está programado para el primer semestre de 2027. El rodeo pide unos {f(RO["jornales"][24])} jornales por año en régimen. La mejora de pasturas tiene su propia decisión a fines de 2031.'),
             ('Bloque norte, maní y café técnico', 'El estado del bloque norte, el comprador del maní adicional y el rendimiento del café con manejo técnico no están validados. Con maní a USD 0,50 por libra el beneficio institucional baja ' + ', '.join(f"{usd(D['sensibilidades']['valores'][p]['central']['bind'] - D['sensibilidades']['valores'][p]['mani_0,50']['bind'])} en {p}" for p in 'ABC') + '. El tendal, la bodega y el pilado del grano no están presupuestados.'),
             ('Régimen tributario', 'El caso central no incluye impuesto a la renta. Con una renta de 25 %, el VAN económico de las tres estrategias es negativo.'), ('Faena porcina', 'La tarifa de USD 8 por cerdo es un supuesto del modelo y no una cotización. Las tarifas públicas de camales de la región van de USD 3 a USD 13,35 por cerdo.'),
             ('Sitio de granjas y bosque', 'El sitio sur-sudeste tiene bosque. No hay autorización de la Orden ni permiso ambiental. Con C la decisión se toma a fines de 2027.'), ('Permisos sanitarios', 'Las exenciones de distancia de Agrocalidad para granjas del mismo propietario deben confirmarse por escrito.')]:
    w(f'- {t}. {q}')
w('')

w('# 7. Implementación\n')
w('## Validaciones antes de invertir\n')
w('El agua no figura entre las validaciones: está comprobada.\n')
for v in D['validaciones']:
    w(f'### {v["n"]}. {v["tema"]}\n')
    w(tabla(['Aspecto', 'Detalle'], [['Alcance', 'General' if v['alcance'] == 'general' else 'Solo C' if v['alcance'] == 'C' else 'A y B' if v['alcance'] == 'AB' else 'De etapa'], ['Etapa', v['etapa']], ['Qué', v['que']], ['Por qué', v['porque']], ['Cómo', v['como']], ['Quién', v['quien']], ['Cuándo', v['cuando']], ['Inversión condicionada', v['inversion']], ['Si el resultado es desfavorable', v['desfavorable']]]))
for p in 'ABC':
    w(f'## Obras e instalaciones, estrategia {p}\n')
    w(tabla(['Puesta en marcha', 'Obra', 'Pago', 'Costo', 'Condición'], [[str(o['anio']), o['n'], o.get('pago') or 'sin dato', usd(o['costo']) if o['costo'] else 'en costos comerciales', o['condicion'] or 'sin condición'] for o in sorted(P[p]['obras'], key=lambda o: o['anio'])], der=(0, 3)))
w('## Permisos y autorizaciones pendientes\n')
for s in ['Agrocalidad: registro y certificación de las granjas, con confirmación escrita de las exenciones de distancia.', 'Autoridad ambiental: permiso para el sitio de granjas y para el camino. Los dos atraviesan bosque.',
          'Orden de San Elías: autorización institucional para intervenir el bosque en el sitio de granjas.', 'Servicio de Rentas Internas: inscripción de la actividad con el régimen tributario confirmado.', 'Camal: acuerdo de faena porcina con tarifa cotizada.', 'Camal, solo con C: tasa de faena bovina para los animales del rodeo.']:
    w(f'- {s}')
w('\nNinguno de estos permisos está otorgado.\n')
w('## Lo que todavía no tiene ubicación o autorización\n')
for x in D['territorio']['incompatibilidades']: w(f'- {x["n"]}. {x["detalle"]} Estado: {x["estado"].lower()}.')
w('')

w('# 8. Método y limitaciones\n')
for s in ['El modelo simula la explotación mes a mes entre 2027 y 2051. Régimen es el promedio de 2042 a 2051.', 'Cierra balances físicos de cada producto, de tierra por clase, de agua mensual con almacenamiento y de jornales.',
          'La caja mensual mantiene una reserva de un mes de egresos y un fondo de reposición. La Orden aporta cuando la caja no alcanza y la explotación transfiere en diciembre lo que sobra.',
          'En A y B, desde 2028, las obras se pagan en la estación seca anterior a su puesta en marcha; las de 2027 se pagan durante 2027. En C el sitio de granjas se paga de enero a marzo del año en que se pone en marcha y las obras del lote anexado, la incubadora, el freezer y la cerda en los meses de su ejecución. El flujo anual es la suma de los doce meses de cada año calendario; VAN monetario y TIR de la explotación usan ese flujo. La inversión por año de puesta en marcha se informa como presupuesto.',
          'En A y B la regla de crecimiento decide en 2036, antes de julio y de los primeros pagos de la etapa. Si no la ejecuta, se eliminan las obras, rutas de reparto y costos futuros que solo servían a la etapa; lo ya pagado se conserva. En C la regla decide a fines de 2027.',
          'Los valores se descuentan al 10 % anual en dólares constantes. El VAN económico suma el autoconsumo y resta el trabajo de la Orden a USD 20 por jornal.', D['meta']['metodo']]:
    w(f'- {s}')
w('\nLimitaciones conocidas:\n')
for s in ['El caso central no incluye impuesto a la renta.', 'La tarifa de faena porcina de USD 8 es un supuesto.', 'La unidad comercial de la guadua, su rendimiento y el precio de USD 7 no están probados.',
          'Si la etapa pecuaria no se ejecuta, la cisterna de techos de galpones ya está pagada y queda sin galpones que la alimenten. Sin la etapa, el balance de agua no la necesita.',
          'El relieve del bloque sur es estimado. La ubicación de reservorios y albarrada no está definida.', 'El lote anexado de 11 ha no tiene relevamiento ni geometría. El modelo supone 80 % aprovechable.',
          'C no tiene una decisión posterior a fines de 2027. Con la caña a USD 5 y maduración prudente o 80 % del rendimiento necesita más que su presupuesto de USD 200.000.',
          'Los meses de pago de las obras del lote anexado reparten cada monto en partes iguales. No hay cotizaciones que fijen otro reparto.', 'La antigüedad de los seminaristas actuales y el mes de ingreso y egreso son supuestos provisionales.']:
    w(f'- {s}')
w('')
w('## Sensibilidades del maní, el café, el cacao y el jornal\n')
SVs = D['sensibilidades']
w(tabla(['Caso, beneficio institucional, plan fijo', 'A', 'B', 'C'], [['Caso central'] + [usd(SVs['valores'][p]['central']['bind']) for p in 'ABC']] + [[x['n']] + [usd(SVs['valores'][p][x['k']]['bind']) if p in x['aplica'] else 'no aplica' for p in 'ABC'] for x in SVs['lista']], der=(1, 2, 3)))
w('## Supuestos principales\n')
w(tabla(['Supuesto', 'Valor', 'Certidumbre', 'Fuente'], [[x['n'], x['v'], D['certidumbre'].get(x['cert'], x['cert']), x['fuente']] for x in D['parametros']]))
w('## Supuestos del bloque norte, el café con manejo técnico y el grano\n')
w(tabla(['Supuesto', 'Valor', 'Estado', 'Respaldo'], [[x['n'], x['v'], 'Confirmado' if x['estado'] == 'confirmado' else 'Pendiente de validación', x['fuente']] for x in D['supuestos']]))
w('## Diccionario de indicadores\n')
w(tabla(['Indicador', 'Definición', 'Cálculo', 'Unidad'], [[g['n'], g['d'], g['f'], g['u']] for g in D['glosario']]))
w('## Fuentes\n')
for x in D['fuentes']: w(f'- {x["t"]}. {x["tipo"].capitalize()}{", " + x["fecha"] if x.get("fecha") else ""}.')
w('\nPlataforma: https://developerfildapps.github.io/ssee-plan-maestro-agroproductivo/\n')
open(sys.argv[1], 'w', encoding='utf-8').write('\n'.join(L))
print('escrito', sys.argv[1], sum(len(x.split()) for x in L), 'palabras')
