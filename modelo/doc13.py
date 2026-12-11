# -*- coding: utf-8 -*-
import json
import contenido13 as C
D = json.load(open('/home/claude/v13/datos13.json')); R = D['R']; RES = D['res']; FM = D['fmt']; REC = D['rec']
f0 = lambda v: '' if v is None else f"{v:,.0f}".replace(',', '.'); f1 = lambda v: f"{v:,.1f}".replace(',', 'X').replace('.', ',').replace('X', '.'); pc = lambda v: f1(v/4950.0) + ' %'
tx = lambda s: s.format(**FM) if isinstance(s, str) else s
def tabla(cols, filas): return '| ' + ' | '.join(cols) + ' |\n|' + '---|'*len(cols) + '\n' + '\n'.join('| ' + ' | '.join(str(tx(c)) for c in f) + ' |' for f in filas) + '\n'
r = RES[REC]; a = RES['A']; b1 = RES['B_100']; an = R['anual']; g = lambda n, k: RES[n][k] if n in RES else None
fila = lambda n, t: [t, f0(g(n, 'ventas')), f0(g(n, 'caja')), f0(g(n, 'evitado')), f0(g(n, 'aporte')), pc(g(n, 'caja')), pc(g(n, 'aporte')), f0(g(n, 'ext')), str(g(n, 'anio60') or 'No llega'), f0(g(n, 'van')), f1(g(n, 'emp'))]
op = [an['ventas'][y]-an['costos'][y]-an['mo_contratada'][y]-an['estructura'][y]-an['coord'][y] for y in range(10)]; fl = [op[y]-an['inversion'][y]-an['reposicion'][y] for y in range(10)]; ac = [sum(fl[:y+1]) for y in range(10)]
fi = sorted(R['fichas'], key=lambda f: -f['facturacion'])
act_rows = [[f['n'], f"{f1(f['escala'])} ({f['u']})", f1(f['superficie']) if f['superficie'] else '', f0(f['facturacion']), f0(f['costo']), f0(f['facturacion']-f['costo']), f0(f['jornales']), f0(f['inversion']), str(f['inicio']), str(f['pleno'])] for f in fi if f['facturacion'] > 3000 or f['a'] in ('PD', 'PD2', 'CAF', 'HUE', 'GUR', 'GUL', 'MZP')]
inv5 = [sum(v['v'][y] for v in R['inv'].values()) for y in range(5)]
S = []
S.append(f"""# Plan maestro agroproductivo · versión 13, de cierre

Seminario de Pedro Pablo Gómez, Orden de San Elías. 11 de diciembre de 2026. Esta versión cierra el plan: un solo proyecto de producción propia, su implementación por etapas y su comportamiento bajo estrés. Las versiones anteriores quedan como respaldo. Cifras en USD.

## Decisión

El proyecto recomendado es una explotación propia que en régimen factura {f0(r['ventas'])} por año y deja un flujo monetario de {f0(r['caja'])}, el {pc(r['caja'])} del gasto de USD 495.000. Con la comida propia el aporte llega a {f0(r['aporte'])} ({pc(r['aporte'])}). Paga {f1(r['emp'])} puestos de trabajo además de los jornales de la Orden. Pasa el 60 % en {r['anio60']}.

Necesita USD {f0(r['ext'])} de efectivo externo con la implementación recomendada. El mismo proyecto se puede hacer con USD {f0(b1['ext'])}: llega a la misma escala tres años más tarde. Sin tope de efectivo pide USD {f0(a['ext'])} y no llega antes.

Todo lo que se vende sale de la finca. La compra de pollo, cerdo, leche, guadua o maní para revender o procesar no existe en el modelo. Una prueba de regresión lo controla en cada corrida.

El resultado depende de cuatro condiciones que el plan valida en 2027 sin frenar la obra: el precio local del pollo de USD 1,70 la libra, la venta a {FM['cons']} consumidores equivalentes en Jipijapa, Paján y Puerto López, la aprobación de Agrocalidad para la granja porcina comercial y la infiltración del bajo. Con las carnes 15 % más baratas el mismo proyecto da {pc(g('C_precio', 'aporte'))} si no se ajusta y {pc(g('S_precio', 'aporte'))} rediseñado.

## Proyecto maestro

""" + tabla(['Actividad', 'Escala en régimen', 'Superficie (ha)', 'Facturación', 'Costos en dinero', 'Ganancia monetaria', 'Jornales', 'Inversión', 'Inicio', 'Plena producción'], act_rows) + f"""
La hoja Actividades del Excel trae la ficha de las {len(R['fichas'])} actividades con ubicación, producción, autoconsumo, agua y capital de trabajo. La hoja Productos trae el destino de cada producto. Los canales de venta figuran con su costo. La estructura y la administración se descuentan en el flujo.

Ubicación: pollos, molino y faena avícola en el sitio sur-sudeste (UTM 550745 E, 9816715 N). Cerdos de traspatio en el mismo sitio, separados de los galpones. Granja porcina comercial en un segundo sitio del bloque sur. Estanques y reservorios en el bajo junto a Lepanto. Guadua en riberas, fondos de valle y laderas fuertes. Café, cacao y silvopastura en la vegetación secundaria. Sala de chacinados, planta láctea, tostadora y preservado en el núcleo. El bosque no se toca fuera de las dos plataformas y sus caminos.

## Resultados consolidados

""" + tabla(['Plan', 'Facturación', 'Flujo monetario', 'Ahorro alimentario', 'Aporte total', 'Cobertura monetaria', 'Cobertura total', 'Efectivo externo', 'Año del 60 %', 'Valor actual del aporte', 'Puestos remunerados'],
            [fila(REC, 'Implementación recomendada'), fila('B_100', 'Mínimo efectivo'), fila('A', 'Sin tope de efectivo')] + ([fila('B_own_150', 'Con galpones de construcción propia')] if 'B_own_150' in RES else [])) + f"""
Implementación recomendada: inversión de {f0(r['inv10'])} en diez años, tasa interna de retorno de {f1((r['tir'] or 0)*100)} %, primer excedente transferible en {r['transferible']}, {f0(r['jor'])} jornales por año de los que {f0(r['jorc'])} son remunerados. Con todo el trabajo de la Orden valuado a USD 25 el aporte es de {f0(r['econ'])}. Superficie productiva: {f1(sum(v['usada'] for k, v in R['tierra'].items() if k not in ('GRJ', 'GR2')))} ha de las 39,2 ha que no son bosque, protección ni edificios.

""" + tabla(['Año'] + [str(2027+y) for y in range(10)], [['Facturación'] + [f0(an['ventas'][y]) for y in range(10)], ['Efectivo generado por la operación'] + [f0(op[y]) for y in range(10)], ['Reinvertido'] + [f0(min(an['inversion'][y], max(op[y], 0))) for y in range(10)],
        ['Reservado para reposiciones'] + [f0(an['reposicion'][y]) for y in range(10)], ['Flujo monetario'] + [f0(fl[y]) for y in range(10)], ['Flujo acumulado'] + [f0(ac[y]) for y in range(10)], ['Transferible al seminario'] + [f0(max(0, min(fl[y], ac[y]))) for y in range(10)],
        ['Ahorro alimentario'] + [f0(an['evitado'][y]) for y in range(10)], ['Puestos remunerados'] + [f1(an['jor_contratados'][y]/250.0) for y in range(10)]]) + f"""
El flujo acumulado es anual. La caja mes a mes, con capital de trabajo, toca su mínimo de USD {f0(r['ext'])} en el mes {r['mes_ext']}. Está en la hoja Flujo mensual.

## Implementación financiera del mismo proyecto

""" + tabla(['Tope pedido', 'Efectivo externo medido', 'Aporte en régimen', 'Año del 60 %', 'Maduración', 'Valor actual del aporte', 'Aporte acumulado a 5 años'],
            [[('Sin tope' if n == 'A' else f0(RES[n]['spec'].get('K'))), f0(g(n, 'ext')), f0(g(n, 'aporte')), str(g(n, 'anio60')), str(g(n, 'madura')), f0(g(n, 'van')), f0(g(n, 'ac5'))] for n in ('B_100', 'B_150', 'B_200', 'B_250', 'A') if n in RES]) + f"""
Todas las filas llegan a la misma escala final, con al menos 97 % del nivel de cada actividad principal. Pasar de USD {f0(b1['ext'])} a {f0(r['ext'])} suma {f0(r['van']-b1['van'])} de valor actual y adelanta el 60 % de {b1['anio60']} a {r['anio60']}. Pasar de {f0(r['ext'])} a {f0(a['ext'])} suma {f0(a['van']-r['van'])}. La recomendación es el tope de USD 250.000. Los topes de 75.000 y 50.000 dieron planes peores en la medición mensual ({f0(g('B_75', 'ext'))} y {f0(g('B_50', 'ext'))} de efectivo externo): por debajo de unos USD 130.000 no se encontró cómo hacer el proyecto entero.

Formas de bajar el efectivo sin achicar el proyecto, ya dentro del plan: galpones por bloques de 200 a 600 m², pie de cría porcino propio desde 2029, vientres por retención, guadua con chusquines del predio y reinversión de los excedentes hasta {r['transferible']}. Una más queda por presupuestar: galpones con estructura de guadua propia y mano de obra de la cuadrilla de construcción de la Orden. A USD 45 por m² en lugar de 70 el efectivo externo baja a {f0(g('B_own_150', 'ext'))} con tope de 150.000.

Inversión por año de la implementación recomendada: {f0(inv5[0])} en 2027, {f0(inv5[1])} en 2028, {f0(inv5[2])} en 2029, {f0(inv5[3])} en 2030 y {f0(inv5[4])} en 2031. La hoja Inversiones la abre por rubro.

## Restricciones resueltas

""" + tabla(C.RESTR_COLS, C.RESTR) + f"""
Restricciones que limitan hoy el resultado, por orden: el techo del sitio avícola, el mercado del nivel A, el mercado de cerdo y de chacinados, las 2 ha de tilapia, la tierra abierta y la tierra de riberas y laderas. El modelo usa {f1(sum(v['usada'] for k, v in R['tierra'].items() if k not in ('GRJ', 'GR2')))} ha de las 39,2 ha parametrizadas. Las 67,8 ha restantes son bosque del bloque sur (48,8), protección de laderas muy fuertes (9,4), núcleo y edificios (3,3), y la mitad de riberas y valles que queda sin plantar (5,0).

## Matriz de actividades

""" + tabla(C.MATRIZ_COLS, C.MATRIZ) + f"""
Ninguna actividad queda excluida. Las ponedoras comerciales y la ampliación del café esperan una condición económica; las demás están en el plan.

## Agua y tilapia

Las 2 ha de espejo vuelven al plan con otro diseño. La versión 11 cargaba a los pozos 5 mm por día, 100 m³ diarios. Los estanques van en el bajo, que tiene 3,96 ha con pendiente de hasta 5 % entre las cotas 375 y 386. Con 1,8 m de hondo guardan 36.000 m³. Reciben 24.840 m³ de lluvia por año sobre el espejo y unos 19.560 m³ de escorrentía de las 6,3 ha de cuenca medidas. Pierden 25.420 m³ por evaporación y 14.600 m³ por infiltración a 2 mm por día. El nivel baja hasta {f1(R['agua']['estanque_min'])} m al final de la seca sin bombear. El plan repone 250 m³ por hectárea y mes seco como margen.

| Infiltración (mm por día) | Nivel mínimo sin reponer (m) | Reposición de seca para sostener 1,0 m (m³ por mes) |
|---|---|---|
| 1 | 1,20 | 0 |
| 2 | 0,98 | 100 |
| 3 | 0,54 | 800 |
| 4 | Se seca | 1.700 |
| 5 | Se seca | 2.700 |

Con más de 3 mm por día hay que impermeabilizar. La arcilla compactada cuesta unos USD 22.000 y la geomembrana unos USD 99.000 para 22.000 m² (hipótesis de USD 1 y 4,5 por m²). Recuperar las 2 ha vale {FM['d_tilapia']} por año frente a 0,25 ha, unos USD 180.000 de valor actual a 15 años: paga cualquiera de las dos obras. La escala entera queda condicionada a la prueba de infiltración de junio de 2027. La primera hectárea se hace en 2028 y la segunda en 2030.

El resto del agua se resuelve con obras que el modelo elige y paga: {', '.join((R['nombres_wat'].get(k, k).split(',')[0].lower() + ' en ' + str(y)) for k, y in R['wat'].items() if y)}. El balance mensual con almacenamiento cierra: capacidad de {f0(R['agua']['capacidad'])} m³ y faltante anual de {f0(R['agua']['faltante_anual'])} m³. El caudal de los pozos sigue siendo una hipótesis hasta la prueba de bombeo. Con pozos al 60 % y 4 mm de infiltración faltan {f0(g('C_agua', 'agua_falta'))} m³ por año: en ese caso entra el segundo reservorio antes y la segunda hectárea de estanques se reviste.

## Granjas y normativa

La Resolución 0287 de Agrocalidad pide 3 km en línea recta entre una granja porcina nueva de 11 madres o más y una granja avícola, un centro poblado, una planta de alimentos o una de faena. El texto unificado del MAG pedía 3 km a centros poblados y 5 km a otra granja porcina. El predio mide 865 m por 1.875 m y su distancia interna máxima es de 1.916 m. La distancia no se cumple dentro del predio en ningún caso. La resolución exceptúa los casos con barreras naturales o físicas, y esa excepción la decide Agrocalidad en la inspección: hace falta aprobación expresa.

El plan separa dos etapas. Desde 2027 funciona una granja de traspatio comercial de hasta 10 madres, que no tiene exigencia de distancia. Desde 2029 entra la granja comercial de {FM['cerdos_k']} cerdos por año en un segundo sitio del bloque sur, a 700 m o más de los galpones de pollos, con el bosque y el relieve en el medio y con acceso propio. Esa etapa vale {FM['d_cerdos']} por año y queda condicionada a la respuesta de Agrocalidad. Sin ella el proyecto da {f0(g('A_sincek', 'aporte'))} ({pc(g('A_sincek', 'aporte'))}).

El segundo sitio no está ubicado. El relieve de 1 m cubre sólo el bloque norte y ahí no hay ningún lugar que quede a 450 m del seminario y de Lepanto, a 600 m del sitio avícola y lejos de las casas del extremo norte. Hay que buscarlo en el bloque sur con GPS; el protocolo está más abajo.

El sitio avícola tiene 1,16 ha y admite 3.710 m² de techo con 20 m entre galpones. Ese techo queda entero para pollos: {FM['pollos']} por año. Una plataforma más con 1.000 m² de techo llevaría el aporte a {f0(g('A_t10', 'aporte'))} ({pc(g('A_t10', 'aporte'))}) con 12.500 consumidores. No está en el proyecto porque falta ubicarla.

## Mercado

""" + tabla(C.MERCADO_COLS, C.MERCADO) + f"""
El tope de 5.000 consumidores de la versión 12 no era una decisión de la Orden. El diseño toma el nivel A hasta 7.650 consumidores equivalentes y el nivel B hasta 4.850 más, con un canal 30 % más caro. La curva de crecimiento es una hipótesis: 1.500 consumidores a fin de 2027, 3.500 en 2028, 5.500 en 2029 y 7.650 en 2030. Cada producto llena su propio mercado. En régimen el pollo, el cerdo, el chorizo artesanal y la longaniza llegan a su tope; el queso, la tilapia y la miel quedan por debajo. Con 7.650 consumidores el proyecto da {f0(g('A_m765', 'aporte'))} ({pc(g('A_m765', 'aporte'))}) y con 5.000 da {f0(g('A_m50', 'aporte'))} ({pc(g('A_m50', 'aporte'))}).

Ninguna venta está validada. La capacidad se construye por bloques detrás de las ventas reales.

## Comparación con las versiones anteriores

""" + tabla(['Plan', 'Aporte informado', 'Aporte con la base de la versión 13', 'Qué explica la diferencia'],
            [[n, f0(inf), f0(g(k, 'aporte')), ex] for n, inf, k, ex in (('Versión 11, sin tope', 343079, 'H_v11_INF', 'Dietas factibles, chacinados a 3,30 en lugar de 5,00, administración proporcional'), ('Versión 12, pedidos con producción propia', 276773, 'H_v12_P_inf', 'Chacinados por producto'),
              ('Versión 12, pedidos con producto comprado', 325444, 'H_v12_X_inf', 'Sin la compra a terceros; no pasa la prueba de producción propia'), ('Versión 12, plan de referencia', 302518, 'H_v12_GX75', 'Sin la compra queda el plan base')) if k in RES]) + f"""
De la versión 11 a la 12 el plan de local propio perdió USD 118.303 por año. Las correcciones técnicas explican 5.746. El resto salió de tres cambios de proyecto: chacinados a un precio único de 3,30 (38.437), tope porcino (39.641), mercado de 5.000 (2.123) y 38.102 de efecto conjunto. La versión 12 compensó con la reventa, que sumaba 48.671.

La versión 13 recupera ese potencial con producción propia. Con el mismo mercado de 5.000 da {f0(g('A_m50', 'aporte'))}: la diferencia con los 276.773 de la versión 12 sale de las 2 ha de tilapia, de los chacinados por producto y de tres errores del optimizador que frenaban el arranque. El mercado regional suma {FM['d_mercado']} más. La granja porcina comercial explica {FM['d_cerdos']} dentro de ese total.

## Estrés del mismo proyecto

""" + tabla(['Caso', 'Aporte con el plan fijo', 'Cobertura', 'Aporte con el plan rediseñado', 'Cobertura'],
            [[t, f0(g(c, 'aporte')), pc(g(c, 'aporte')) if c in RES else '', f0(g(s, 'aporte')) if s in RES else '', pc(g(s, 'aporte')) if s in RES else ''] for t, c, s in (('Precios de carnes, queso y tilapia 10 % más bajos', 'C_p90', 'S_precio90'), ('Precios 15 % más bajos', 'C_precio', 'S_precio'),
              ('Costos de granja y maíz 10 % más altos', 'C_costo', 'S_costo'), ('Compra por consumidor 25 % menor', 'C_dem', 'S_dem'), ('Canal por pedidos al doble', 'C_canal2', ''), ('Sin comprador de caña curada', 'C_cana', ''), ('Todo el trabajo pagado', 'C_pago', ''),
              ('Precios de referencia de ciudad', 'C_ref', 'S_ref'), ('Columna técnica conservadora', 'C_con', 'S_con'), ('Todos los factores juntos', 'C_fijo', 'C_reopt')) if c in RES]) + f"""
El proyecto tiene mucho apalancamiento operativo: factura {f0(a['ventas'])} y deja {f0(a['aporte'])}. Cada punto de precio de las carnes mueve unos USD 18.000 de aporte. El 60 % se sostiene hasta una baja de 6 % en los precios, con el pollo cerca de USD 1,60 la libra. El aporte se anula cerca de 22 % de baja, con el pollo en USD 1,33. La columna de plan fijo supone que se sigue produciendo lo mismo aunque no se venda; la de plan rediseñado muestra lo que conviene producir en ese caso.

Mecanismos de protección incluidos en la implementación:

- Los galpones se construyen por bloques. Cada bloque se decide con las ventas del anterior.
- Los lotes se programan contra los pedidos de las seis semanas siguientes. El 85 % del costo del pollo es alimento y pollito.
- Por debajo de USD 1,60 la libra de pollo se frena la ampliación. Por debajo de USD 1,35 se reducen los lotes al trabajo de la Orden.
- Caña curada, tilapia, queso, miel y cacao no dependen del precio de las carnes.
- La granja porcina comercial y el nivel B entran con su condición cumplida.
- Antes de transferir excedentes se guarda una reserva de seis semanas de alimento.

## Cronograma y plan de ejecución

""" + tabla(C.EJEC_COLS, C.EJEC) + f"""
Hitos: primeras ventas de pollo en agosto de 2027. Primer flujo anual positivo en {r['primer_flujo']}. Primer excedente transferible en {r['transferible']}. 60 % del gasto en {r['anio60']}. Plena producción en {r['madura']}. Al quinto año, 2031, el aporte es de {f0(D['R']['ap'][4])} y al décimo de {f0(D['R']['ap'][9])}.

Personal: un encargado de granja desde abril de 2027, un responsable de ventas desde julio, {f1(an['jor_contratados'][1]/250.0)} puestos en 2028, {f1(an['jor_contratados'][3]/250.0)} en 2030 y {f1(r['emp'])} en régimen. Los jornales de la Orden cubren cultivos, guadua, lechería y parte de las granjas.

## Validaciones que condicionan inversiones

""" + tabla(C.VALID_COLS, C.VALID) + """
Protocolos de campo:

""" + '\n'.join(f'- {n}. {t}' for n, t in C.PROTOCOLOS) + f"""

Decisiones que se pueden tomar ya: plan de 2027 entero, sitio sur-sudeste, molino, faena, sala, planta láctea, vientres, siembras, guadua, café, registro de traspatio y venta por pedidos con producción propia. Decisiones que esperan una validación: segundo sitio y granja porcina comercial, revestimiento de estanques, pozos nuevos, segundo y tercer bloque de galpones, planta de preservado.

## Auditoría del optimizador

- Compra de producto terminado: quitada del conjunto de decisiones. El maní se cultiva.
- Arranque de una unidad por año en cinco actividades copiadas (engorde de cerdos, pollos y gallinas con balanceado comprado, lechones): corregido.
- Escala mínima porcina de 300 cerdos, incompatible con el traspatio comercial: bajada a 100.
- Pollos y gallinas con balanceado comprado no ocupaban techo: corregido.
- Año 2027 sin bloque comercial: quitado.
- Mercado único de 5.000: reemplazado por niveles y curva.
- Chacinados a precio único: reemplazados por tres productos.
- Agua: el balance mensual con almacenamiento es obligatorio; reservorios y techos son inversiones elegibles.
- Capital de trabajo, inversiones acumuladas entre corridas, ventas anteriores al producto y caja mensual: se mantienen las pruebas de la versión 12, todas aprobadas junto con la nueva de producción propia.

Las corridas principales cerraron con brecha de 0,2 % o menos en el problema lineal entero, en menos de 300 segundos. El plan se redondea y se mide después mes a mes. La restricción de caja del optimizador mira el cierre de trimestre: el efectivo externo medido supera el tope pedido entre 15 % y 35 %. El máximo absoluto no está demostrado. La dieta de tilapia propia cuesta USD 0,60 a 0,66 por kg y el concentrado de vaca 0,46; la tilapia arranca con balanceado extruido comprado.

## Las 500 ha

Siguen como proyecto complementario condicionado. El proyecto compra {FM['maiz_t']} t de maíz por año. Producirlo en tierra propia costaría entre USD 278 y 366 por tonelada con el jornal valuado, frente a 409 de la banda oficial, y pediría de 130 a 175 ha aptas. También es el lugar natural para más maní y forraje. No se usa ningún dato de esa tierra en el resultado.

## Archivos

- SSEE modelo financiero v13.xlsx, con fórmulas en los flujos.
- SSEE modelo v13 codigo.zip: modelo, corridas, pruebas y datos.
- Planilla en línea de inversión, mapa interactivo y presentación, actualizados al mismo proyecto.

## Fuentes

- Mensaje de la Orden del 11 de diciembre de 2026 con las instrucciones de la versión 13.
- Censo de 2022: población de Jipijapa, Paján y Puerto López.
- Agrocalidad, Resolución 0287 de 2024; texto unificado de legislación secundaria del MAG, libro II.
- Términos de referencia de albarradas con geomembrana en Santa Elena (Ayuda en Acción, 2026) y precio de geomembrana de SINAPI.
- Fuentes de precios, clima y nutrición de las versiones 8 a 12.
""")
open('/home/claude/v13/doc13.md', 'w').write(''.join(S)); print('doc', len(''.join(S)))
