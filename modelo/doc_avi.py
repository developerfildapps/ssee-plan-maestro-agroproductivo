# -*- coding: utf-8 -*-
import json
J = json.load(open('/home/claude/v13/avicola13.json')); B = J['base']; P = J['pres']; C = J['conj']; T = J['terr']; M = J['mod']
def n(x, d=0):
    s = f'{x:,.{d}f}'; return s.replace(',', 'X').replace('.', ',').replace('X', '.')
R = {k: json.load(open('/home/claude/v13/ra/G_%s.json' % k)) for k in ('A', 'B_100', 'B_150', 'B_250')}
O = {k: json.load(open('/home/claude/v13/r/%s.json' % k)) for k in ('A', 'B_100', 'B_150', 'B_250')}
NOM = dict(B_100='Tope de USD 100.000', B_150='Tope de USD 150.000', B_250='Tope de USD 250.000, recomendada', A='Sin tope')
MES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
cm = J['conf']['medio']; cc = J['conf']['calido']; rec = cm[1]
g = T['3x90']; v = T['72_99_99']; s24 = T['3x90_sep24']
L = []
A_ = L.append
A_('# Unidad avícola de la versión 13: diseño optimizado\n')
A_('Seminario de Pedro Pablo Gómez, Orden de San Elías. 11 de diciembre de 2026. Documento para revisión veterinaria y estructural. Las demás actividades de la versión 13 quedan como estaban.\n')
A_('## Resultado\n')
A_(f'El modelo de la versión 13 cuenta pollitos ingresados. Los {n(B["pollitos"])} pollitos del año dan {n(B["faenados"])} pollos faenados con 5 % de mortalidad y {n(B["kg_canal"]/1000,1)} t de carne.\n')
A_(f'Tres galpones de 12 × 90 m alcanzan para ese volumen. Suman 3.240 m² y reemplazan los 3.631 m² del diseño vigente. Cada galpón se divide en tres secciones de 12 × 30 m y entra un lote cada 6,7 días.\n')
A_(f'El galpón de caña propia cuesta USD {n(P["efectivo_m2"],1)} por m² en efectivo con su equipo y {n(P["jor_m2"],2)} jornales de la Orden por m². El diseño vigente usaba USD 100 por m². La inversión avícola baja de USD 447.800 a USD 191.827.\n')
A_(f'El consumo de agua sube de 2.179 a {n(C["agua"]["total"])} m³ por año porque el cálculo anterior no incluía la faena. El balance hídrico mensual cierra en las cuatro implementaciones.\n')
A_(f'En la implementación recomendada el efectivo externo baja de USD 287.108 a USD {n(R["B_250"]["ext"])} y el aporte en régimen sube de USD 403.631 a USD {n(R["B_250"]["aporte"])}. Las fechas y las escalas del resto del proyecto no cambian.\n')
A_('La distancia de 3 km a centros poblados de la Resolución 0286 no tiene excepción escrita para este caso. Lepanto queda a 723 m del sitio. La consulta formal a Agrocalidad de este documento va antes de cualquier obra.\n')
A_('## Qué cuenta el modelo\n')
A_('La unidad del modelo es el lote de 100 pollitos ingresados por año. La carne por lote sale de 100 × (1 − 5 %) × 1,8 kg = 171 kg.\n')
A_('| Concepto | Valor |\n|---|---|')
for a, b in (('Pollitos ingresados por año', n(B['pollitos'])), ('Pollos faenados por año', n(B['faenados'])), ('Peso vivo a faena', '2,40 kg (1,8 kg de canal con 75 % de rendimiento)'), ('Carne por año', n(B['kg_canal']/1000, 1)+' t'),
             ('Alimento por año', f'{n(C["alimento"]["t_anio"])} t, de las cuales {n(C["alimento"]["maiz_t"])} t son maíz'), ('Conversión implícita', '1,90 kg de alimento por kg vivo'), ('Engorde', '42 días')):
    A_(f'| {a} | {b} |')
A_('\nSi la meta fuera 181.550 pollos vendidos, harían falta 191.105 pollitos y 5 % más de superficie. Este documento mantiene los 181.550 pollitos ingresados del modelo.\n')
A_('## Clima y densidad por mes\n')
A_(f'No hay estación meteorológica en el sitio. La tabla usa el reanálisis ERA5 de 2021 a 2025 para la celda del seminario, corregido {n(B["ajuste_altura"],1)} °C por la diferencia de altura entre la celda (604 m) y el sitio (380 m). Es una estimación de clase E.\n')
A_('| Mes | Máxima media °C | Máxima del 10 % de días más cálidos °C | Mínima media °C | Humedad % | Densidad kg/m² | Densidad en año cálido kg/m² |\n|---|---|---|---|---|---|---|')
for c in J['clima']: A_(f'| {MES[c["mes"]-1].capitalize()} | {n(c["tmax"],1)} | {n(c["tmax_p90"],1)} | {n(c["tmin"],1)} | {c["hr"]} | {n(c["d_medio"])} | {n(c["d_calido"])} |')
A_('\nEl manual Ross 2025 fija para galpones abiertos de clima cálido un máximo de 20 a 25 kg/m² a la faena y de 16 a 18 kg/m² en las épocas más calurosas. Los datos no muestran una estación de calor extremo. Muestran calor moderado y húmedo todo el año, con noches más cálidas de febrero a abril y tardes más cálidas de septiembre a diciembre.\n')
A_('La regla usada asigna 24 kg/m² a los meses con mínima menor de 19,5 °C y máxima menor de 27 °C, 20 kg/m² a los meses con mínima de 20,5 °C o más, y 22 kg/m² al resto. Con esa regla hay tres meses de densidad reducida, cinco intermedios y cuatro frescos. El año cálido suma 1,5 °C a todos los meses y deja ocho meses en 20 kg/m² y tres en 18 kg/m². La regla es un supuesto de clase G que el veterinario tiene que confirmar.\n')
A_('Dos registradores de temperatura y humedad en el sitio durante los primeros lotes reemplazan esta estimación por datos medidos. Cuestan menos de USD 100.\n')
A_('## Superficie necesaria\n')
mn = J['minimo']
A_('| Caso | Densidad media kg/m² | Superficie con lotes ajustados por mes m² | Superficie con lotes iguales todo el año m² |\n|---|---|---|---|')
for e, nm in (('medio', 'Clima medio'), ('calido', 'Año cálido')):
    for c_ in ('60', '63'): A_(f'| {nm}, ciclo de {c_} días | {n(mn[e][c_]["d_media"],1)} | {n(mn[e][c_]["m2_estacional"])} | {n(mn[e][c_]["m2_pareja"])} |')
A_(f'\nCon lotes ajustados por mes y ciclo de 60 días hacen falta {n(mn["medio"]["60"]["m2_estacional"])} m². Los 3.240 m² dejan 5,6 % de margen. En un año cálido faltan {n(mn["calido"]["60"]["m2_estacional"]-3240)} m² y la producción cae a 93 % de la meta si no se agrega una décima sección.\n')
A_('## Configuraciones comparadas\n')
A_('Todas alojan los mismos 172.473 pollos faenados con clima medio.\n')
A_('| Configuración | Edificios | Lotes por año | Aves simultáneas, máximo | Días de faena por año | Aves por día de faena, máximo | Carne por semana, mínimo y máximo kg | Semanas sin faena | Capacidad en año cálido |\n|---|---|---|---|---|---|---|---|---|')
for a, b in zip(cm, cc): A_(f'| {a["nombre"]} | {a["galpones"]} | {a["lotes"]} | {n(a["aves_sim_max"])} | {a["dias_faena"]} | {n(a["aves_dia_max"])} | {n(a["kg_sem_min"])} a {n(a["kg_sem_max"])} | {a["sem_sin_faena"]} | {n(100/b["uso"])} % |')
A_(f'\nUn lote por galpón deja 15 semanas del año sin faena y obliga a congelar la mayor parte de la carne. Nueve galpones separados dan la misma rotación que nueve secciones y cuestan USD {n(J["extra_edificio"]*6)} más en culatas y puertas. Tampoco entran en el sitio con 20 m entre edificios.\n')
A_('El diseño elegido es el de tres galpones de 12 × 90 m con tres secciones cada uno. Las tres secciones de un galpón reciben lotes consecutivos con 6,7 días de diferencia. El galpón entero queda vacío 4,7 días en cada ciclo y cada sección cumple sus 15 días de vacío.\n')
A_('El ciclo de 63 días permite ingresar un lote el mismo día de cada semana. Con 3.240 m² usa 99,8 % de la capacidad en clima medio. Conviene adoptarlo cuando exista la décima sección.\n')
A_('## Diseño del galpón\n')
for t in ('Ancho de 12 m y largo de 90 m en tres secciones de 30 m. El ancho está dentro del rango de 9 a 12 m del manual Ross para ventilación natural.',
          'Eje largo de norte a sur con 5° de giro, siguiendo la curva de nivel. El manual Ross recomienda el eje de este a oeste. En esta ladera el eje de este a oeste baja 15,5 m en 90 m y pide 6.287 m³ de corte.',
          'El viento viene del sudoeste y del oeste-sudoeste el 70 % de las horas. Con el eje de norte a sur cruza el galpón por el lado largo.',
          'Aleros de 1,2 m y cortina de sombra del lado oeste para compensar el sol de la tarde sobre el lateral.',
          'Altura de alero de 2,6 m, cubierta a dos aguas con 27 % de pendiente y cumbrera ventilada. Cubierta de galvalume natural, que refleja la radiación.',
          'Estructura de caña guadua preservada: 31 pórticos cada 3 m con tres columnas. Las columnas apoyan sobre dados de hormigón y no tocan el suelo.',
          'Piso de hormigón de 6 cm con pendiente hacia las cunetas. Murete de bloque de 40 cm, malla hasta el alero y cortinas de lona con malacate manual que abren de arriba hacia abajo.',
          'Tres ventiladores de circulación de 36 pulgadas por sección, colgados cerca de los laterales. Funcionan en las tardes de las últimas tres semanas de cada lote.',
          'Bebederos de campana y comederos de tolva de carga manual. No hay líneas automáticas de alimento.',
          'Cada sección tiene su puerta, su pediluvio y su juego de herramientas. Las divisiones entre secciones son cerradas hasta el techo.',
          'Canaletas en los dos aleros hacia la cisterna de cosecha de lluvia que ya figura en el plan. Los tres techos suman 4.349 m² de captación.'):
    A_('- ' + t)
A_('\nEl cálculo estructural de pórticos, uniones y anclajes queda para el profesional que firme la obra. La norma ecuatoriana de estructuras de guadua (NEC-SE-GUADÚA) es la referencia.\n')
A_('## Rotación y manejo sanitario\n')
A_('| Parámetro | Valor |\n|---|---|')
for a, b in (('Ciclo por sección', '60 días: 42 de engorde, 3 de limpieza y desinfección, 15 de vacío'), ('Ingreso de lotes', 'uno cada 6,7 días, 55 por año'), ('Tamaño del lote', f'{n(rec["lote_min"])} a {n(rec["lote_max"])} pollos faenados según el mes'),
             ('Aves simultáneas', f'{n(rec["aves_sim_media"])} en promedio y {n(rec["aves_sim_max"])} como máximo'), ('Recepción', 'un tercio de la sección con criadoras a gas hasta los 10 a 12 días'),
             ('Faena', 'tres días por lote alrededor del día 42'), ('Categoría de Agrocalidad', 'granja comercial grande, de 22.501 a 150.000 aves')):
    A_(f'| {a} | {b} |')
A_('\nEl instructivo de la Resolución 0286 considera óptimo un vacío de 14 a 30 días entre lotes. El recorrido diario del personal va de la sección más joven a la más vieja. La cama usada sale por el extremo sur hacia la compostera.\n')
A_('Convivir con varias edades en un mismo sitio es el punto débil del diseño. Lo compensan las divisiones cerradas, los 20 m entre galpones y el vacío por sección. El veterinario tiene que validar el plan de vacunación para ese esquema.\n')
A_('## Presupuesto de un galpón de 12 × 90 m\n')
A_('Solo el precio del cemento (USD 8,95 el saco) viene de una lista publicada. Los demás precios unitarios son supuestos a cotizar en Jipijapa.\n')
A_('| Rubro | Cantidad | Unidad | Precio unitario USD | Total USD |\n|---|---|---|---|---|')
for m in P['materiales']: A_(f'| {m["rubro"]} | {n(m["cant"])} | {m["u"]} | {n(m["pu"],2)} | {n(m["total"])} |')
A_(f'| Imprevistos de 15 % | | | | {n(P["obra"]-sum(m["total"] for m in P["materiales"]))} |\n| Obra en efectivo | | | | {n(P["obra"])} |')
A_('\n| Equipo | Cantidad | Unidad | Precio unitario USD | Total USD |\n|---|---|---|---|---|')
for m in P['equipo']: A_(f'| {m["rubro"]} | {n(m["cant"])} | {m["u"]} | {n(m["pu"],2)} | {n(m["total"])} |')
A_(f'| Equipo con imprevistos de 15 % | | | | {n(P["equipo_total"])} |')
A_('\n| Tarea de la Orden | Jornales |\n|---|---|')
for j in P['jornales']: A_(f'| {j["tarea"]} | {n(j["jor"])} |')
A_(f'| Total con 10 % de dirección de obra | {n(P["jornales_total"])} |')
A_('\n| Costo por m² | USD |\n|---|---|')
for a, b in (('Obra en efectivo', P['obra_m2']), ('Equipo en efectivo', P['equipo_m2']), ('Obra y equipo en efectivo', P['efectivo_m2']), (f'Jornales de la Orden a USD 25 ({n(P["jor_m2"],2)} por m²)', P['jor_m2']*25),
             ('Obra sola con la mano de obra valuada', P['solo_obra_economico_m2']), ('Obra y equipo con la mano de obra valuada', P['economico_m2']), ('Obra y equipo en efectivo si los materiales suben 25 %', P['sens_mas25_m2'])):
    A_(f'| {a} | {n(b,2)} |')
A_(f'\nLos USD 45 por m² no se verifican como cifra de efectivo. El efectivo es USD {n(P["efectivo_m2"],1)}. Con los jornales de la Orden valuados la obra sola da USD {n(P["solo_obra_economico_m2"],1)} y la obra equipada da USD {n(P["economico_m2"],1)}.\n')
A_('La plataforma se presupuesta aparte a USD 5,10 por m², igual que en la versión 13. Son USD 16.524 para los tres galpones. El corte estimado es de 1.699 m³ y se hace con máquina contratada por única vez.\n')
A_('## Caña guadua: cantidad y disponibilidad\n')
A_(f'Cada galpón lleva {n(P["canas"])} cañas de 6 m. Los tres suman {n(P["canas"]*3)}.\n')
A_('| Año | Secciones nuevas | Secciones acumuladas | Cañas | Origen |\n|---|---|---|---|---|')
for a, b, c_, d, e in ((2027, 1, 1, 170, 'guadual existente o compra'), (2028, 1, 2, 170, 'guadual existente o compra'), (2029, 1, 3, 170, 'guadual existente o compra'), (2030, 2, 5, 340, 'guadual existente o compra'),
                       (2031, 2, 7, 340, 'primera cosecha de la plantación propia'), (2033, 2, 9, 340, 'plantación propia')): A_(f'| {a} | {b} | {c_} | {d} | {e} |')
A_('\nLa plantación del plan da su primera cosecha en 2031, con 1.275 cañas. Las cinco secciones anteriores necesitan 850 cañas que salen del guadual existente cerca de Lepanto o de la compra. El guadual existente no está inventariado. Contar sus cañas maduras es una tarea de un día.\n')
A_('Si hubiera que comprar las 850 cañas a USD 3,50, el costo adicional sería de USD 3.420 con imprevistos. Esa cifra no está cargada en el modelo.\n')
A_('La planta de preservado del plan arranca en 2031. Hasta entonces el preservado se hace por inmersión en bórax y ácido bórico en una pileta forrada, que está en el presupuesto.\n')
A_('## Alimento, agua, energía, faena, frío y distribución\n')
A_('| Servicio | Dimensión | Estado en el modelo |\n|---|---|---|')
f_ = C['faena']; fr = C['frio']; al = C['alimento']; ag = C['agua']; en = C['energia']
for a, b, c_ in (
    ('Planta de alimento', f'{n(al["t_anio"])} t por año, {n(al["t_semana"],1)} t por semana y {n(al["t_dia_pico"],1)} t en el día de mayor consumo. La planta de 1 a 2 t por hora trabaja {n(al["horas_molino_semana"],1)} horas por semana para los pollos', 'cubierta por la planta de USD 8.729'),
    ('Bodega y silos', f'{al["bodega_t"]} t de reserva para dos semanas: bodega de 80 m² y dos silos de 10 t', 'sube de USD 1.800 a USD 6.200'),
    ('Agua', f'{n(ag["total"])} m³ por año: {n(ag["bebida"])} de bebida, {n(ag["faena"])} de faena, {n(ag["lavado"])} de lavado y {n(ag["personal_pediluvios"])} de personal. Son {n(C["agua_m3_dia"],1)} m³ por día y {n(C["agua_dia_pico"],1)} m³ en el día pico', f'sube de 0,10 a {n(C["agua_lote_mes"],3)} m³ por lote y mes'),
    ('Energía', f'{n(en["total"])} kWh por año: frío {n(en["frio"])}, ventiladores {n(en["ventiladores"])}, molino {n(en["molino"])}, faena {n(en["faena"])}, bombeo {n(en["bombeo"])} y luces {n(en["luces"])}. Potencia simultánea de 28 kW', f'USD {n(C["energia_usd"])} por año dentro de los USD 20 de gastos varios por lote'),
    ('Sitio', 'acometida eléctrica de 600 m, conducción de agua con dos tanques, cerco de 420 m, filtro sanitario con vestuario y arco de desinfección', 'sube de USD 8.000 a USD 12.000'),
    ('Faena', f'{n(f_["aves_dia_media"])} aves por día en promedio y {n(f_["aves_dia_max"])} como máximo, {f_["dias_anio"]} días por año. Línea de {f_["aves_hora"]} aves por hora con {f_["puestos"]} puestos', 'cubierta por la faena básica y la sala con permisos (USD 29.000)'),
    ('Efluentes y subproductos', f'{n(f_["agua_dia_m3"],1)} m³ de efluente por día de faena y {n(f_["subproductos_t"])} t de vísceras, plumas y sangre por año', 'trampa de sólidos, biodigestor y compostera a detallar'),
    ('Frío', f'enfriado de {n(fr["enfriado_kg_dia"])} kg por día de faena, cámara de fresco para {n(fr["camara_fresco_kg"])} kg y de congelado para {n(fr["congelado_kg"])} kg. Volumen útil de {fr["camara_m3"]} m³', 'a cotizar contra los USD 28.000 de camioneta y cámara'),
    ('Distribución', f'{n(C["distribucion"]["kg_semana"])} kg por semana en {C["distribucion"]["viajes_semana"]} viajes de 1.500 kg, para {n(C["distribucion"]["consumidores"])} consumidores equivalentes a 30 kg por año', 'coincide con los 10.400 consumidores del plan'),
    ('Cama y gallinaza', f'{n(C["cama"]["m3_anio"])} m³ de cama por año y {n(C["cama"]["gallinaza_t"])} t de gallinaza compostada', 'abono para los cultivos del plan')):
    A_(f'| {a} | {b} | {c_} |')
A_(f'\nLa producción semanal varía entre {n(rec["kg_sem_min"])} y {n(rec["kg_sem_max"])} kg por el ajuste de lotes al clima. Vender lo mismo todas las semanas exigiría guardar {n(rec["stock_venta_pareja_kg"]/1000,1)} t congeladas. La alternativa es acompañar la producción con el calendario de ventas.\n')
mo = J['mo']
A_(f'El modelo conserva 3 jornales por cada 100 pollitos entre granja y faena, que son {n(mo["jornales_modelo"])} jornales por año. La suma por tareas da {n(mo["suma_tareas"])}: crianza {n(mo["crianza"])}, faena {n(mo["faena"])}, alimento {n(mo["alimento"])}, limpieza {n(mo["limpieza"])} y compost y mantenimiento {n(mo["compost_mantenimiento"])}. No se reduce ningún puesto.\n')
A_('## Encaje en el sitio sur-sudeste\n')
A_('El relieve del bloque sur es una grilla de 5 m estimada a partir de la lectura de colores de FinnApp. Alcanza para un anteproyecto. El replanteo definitivo necesita un levantamiento con nivel de manguera y GPS.\n')
A_('| Disposición | Giro del eje | Plataforma con pendiente hasta 25 % | Corte m³ | Desnivel máximo a lo largo m |\n|---|---|---|---|---|')
for nm, t in (('Tres galpones de 90 m con 20 m de separación', g), ('Galpones de 72, 99 y 99 m con 20 m de separación', v), ('Tres galpones de 90 m con 24 m de separación', s24)):
    A_(f'| {nm} | {t["az"]}° | {n(t["f25_min"]*100,1)} % en el peor galpón | {n(t["corte_m3"])} | {n(max(x["desnivel"] for x in t["galpones"]),1)} |')
A_(f'| Tres galpones de 90 m con el eje de este a oeste | 90° | {n(g["este_oeste"]["f25_min"]*100,1)} % | {n(g["este_oeste"]["corte_m3"])} | {n(g["este_oeste"]["desnivel"],1)} |')
A_('\n| Galpón | Centro UTM 17S (E, N) | Cota de plataforma m | Plataforma con pendiente hasta 20 % |\n|---|---|---|---|')
for i, x in enumerate(g['galpones']): A_(f'| {i+1} | {n(x["cx"])} E, {n(x["cy"])} N | {n(x["cota"],1)} | {n(x["f20"]*100)} % |')
d = T['distancias']
A_(f'\nLos tres galpones de 90 m entran en el polígono de 1,16 ha con 20 m entre ellos. Quedan a {d["seminario"]} m del seminario, a {d["lepanto"]} m de Lepanto y a {d["estanques"]} m de los estanques del bajo. La variante de 72, 99 y 99 m queda entera sobre pendiente de hasta 25 % y pide 19 % menos de corte.\n')
A_('El artículo 14.3 d del instructivo pide que un galpón nuevo en una granja ya registrada quede a dos veces su ancho de los demás. Con 24 m de separación el galpón del oeste tiene 6,5 % de su plataforma sobre pendiente mayor de 25 %.\n')
A_('### Ampliaciones\n')
A_('| Prolongación de 12 × 30 m | Resultado |\n|---|---|')
for a in T['ampliaciones']: A_(f'| Galpón {a["galpon"]}, extremo {a["lado"]} | {"entra" if a["cabe"] else a["motivo"]} |')
A_('\nNinguna prolongación de 12 × 30 m entra completa en el polígono con el relieve disponible. Las dos mejores son el extremo norte del galpón 1 y el extremo sur del galpón 2, con 28 a 29 % de la plataforma sobre pendiente mayor de 25 %. Una décima sección ahí es posible con más corte y un muro de pie. Más allá de esa sección el sitio no tiene lugar.\n')
A_('La bodega, la planta de alimento y la compostera van en la franja sur del polígono, de unos 35 × 40 m. El filtro sanitario y la faena van en el vértice norte, por donde llega el camino. Estas ubicaciones no están replanteadas.\n')
A_('La superficie del sitio en la clasificación de uso es bosque en 95 %. Los galpones, las separaciones y los servicios ocupan cerca de 0,9 ha.\n')
A_('## Resoluciones 0286 y 0287 de Agrocalidad\n')
A_('### Lo que dicen\n')
for t in ('La Resolución 0286 (instructivo del 12 de noviembre de 2024) pide para los predios avícolas comerciales nuevos 3 km en línea recta a centros poblados (13.1.1), 3 km a otros predios avícolas del mismo o de distinto propietario (13.1.2), 3 km a centros de faenamiento, de derivados avícolas y a granjas porcinas comerciales e industriales (13.1.3) y 3 km a humedales y lagunas con aves silvestres (13.1.4).',
          'El numeral 13.1.3 exime de esa distancia a las plantas de incubación, los centros de derivados avícolas y las granjas porcícolas de la misma empresa o propietario. Les exige cumplir la bioseguridad y funcionar de manera independiente.',
          'El mismo instructivo pide 20 m entre galpones (13.2.3 j) y permite llevar los casos especiales a una comisión técnica y jurídica (13.2.3 k).',
          'La Resolución 0287 pide para las granjas porcinas nuevas de tipo comercial pequeño, comercial e industrial 3 km a otras granjas porcinas, granjas avícolas, centros poblados urbanos, plantas de alimento y de faenamiento cuando no hay barreras (6.1.1). Con menos de 3 km manda analizar barreras naturales y bioseguridad (6.1.2).',
          'El numeral 6.1.3 exime de los distanciamientos a las granjas de ciclo completo con faenamiento propio o con procesamiento de derivados y a las granjas avícolas comerciales o industriales de la misma empresa o propietario. Les exige evitar la contaminación cruzada.'):
    A_('- ' + t)
A_('\n### Aplicación al proyecto\n')
A_('| Relación | Distancia en el proyecto | Lectura | Estado |\n|---|---|---|---|')
for r in (('Galpones de pollos y granja porcina comercial propia', '700 m o más dentro del predio', 'exenta por 13.1.3 de la 0286 y por 6.1.3 de la 0287', 'a confirmar por escrito'),
          ('Galpones de pollos y sala propia de chacinados', 'mismo predio', 'exenta por 13.1.3 como centro de derivados del mismo propietario', 'a confirmar por escrito'),
          ('Galpones de pollos y faena avícola propia', 'mismo sitio', 'el 13.1.3 nombra el faenamiento en la regla y no en la lista de exentos', 'consulta'),
          ('Galpones de pollos y centros poblados', '723 m a Lepanto', 'sin excepción escrita. Depende de si Lepanto y San Plácido son centro poblado', 'consulta. Es el punto que decide'),
          ('Galpones de pollos y gallinero de 300 ponedoras del seminario', 'unos 580 m', 'el 13.1.2 no exime a predios avícolas del mismo propietario', 'consulta'),
          ('Galpones de pollos y estanques de tilapia', '793 m', 'el 13.1.4 habla de humedales y lagunas con aves silvestres', 'consulta'),
          ('Galpones de pollos y granjas avícolas de terceros', 'no relevado', '3 km sin excepción', 'relevar con Agrocalidad'),
          ('Granja porcina comercial y cerdos de traspatio propios', 'sitios distintos del predio', 'el 6.1.3 no nombra otras granjas porcinas del mismo propietario', 'consulta'),
          ('Granja porcina y planta de alimento propia', 'mismo predio', 'el 6.1.1 incluye las plantas de alimento y la exención solo figura para compartimentos', 'consulta')):
    A_('| ' + ' | '.join(r) + ' |')
A_('\nLas dos exenciones resuelven la convivencia de pollos, cerdos y procesamiento del mismo propietario. No resuelven la distancia a centros poblados ni a granjas de terceros. Ninguna autorización se da por supuesta.\n')
A_('El trámite de instalación nueva del numeral 13.2 pide un oficio, la escritura y un croquis con los galpones y el número de aves. La inspección de factibilidad se hace en 10 días laborables, el informe en 5 y la respuesta en 5. Con respuesta favorable hay 12 meses para instalar y una prórroga de hasta 6. El registro no tiene costo.\n')
A_('## Consulta formal a Agrocalidad\n')
A_('Texto para firmar. Los datos entre corchetes los completa la Orden.\n')
carta = '''> [Lugar y fecha]
>
> Señores
> Agencia de Regulación y Control Fito y Zoosanitario (Agrocalidad)
> Dirección Distrital de Manabí
> Con copia a la Coordinación General de Sanidad Animal
>
> Asunto: consulta previa de factibilidad para un predio avícola de engorde con granja porcina, faenamiento y procesamiento del mismo propietario.
>
> [Nombre del representante], en representación de [razón social de la Orden de San Elías, RUC], propietaria del predio de 107 ha ubicado en el sitio San Plácido, parroquia Pedro Pablo Gómez, cantón Jipijapa, solicita un pronunciamiento escrito antes de iniciar cualquier obra.
>
> Proyecto. Tres galpones abiertos de 12 × 90 m para pollos de engorde, con centro en las coordenadas UTM 17S 550.751 E y 9.816.714 N. Capacidad máxima simultánea de 25.000 aves y 181.550 pollitos ingresados por año, en nueve secciones con vacío sanitario de 15 días. Faenamiento avícola y sala de procesamiento dentro del mismo predio. Granja porcina comercial del mismo propietario en otro sitio del predio, a 700 m o más de los galpones. Toda la producción es propia.
>
> Consultas.
>
> 1. Si los caseríos de Lepanto y San Plácido, a unos 720 m de los galpones, y el seminario de la propia Orden, a unos 580 m, se consideran centros poblados para el numeral 13.1.1 del instructivo de la Resolución 0286.
> 2. Si la respuesta anterior es afirmativa, si el caso puede tratarse en la comisión técnica y jurídica del numeral 13.2.3 literal k, y qué barreras o medidas de bioseguridad se evaluarían.
> 3. Si la exención del numeral 13.1.3 de la Resolución 0286 alcanza a la granja porcina comercial y a la sala de derivados del mismo propietario ubicadas dentro del mismo predio.
> 4. Si esa exención alcanza también al faenamiento avícola propio ubicado junto a los galpones, y qué separación física y operativa se entiende por funcionar de manera independiente.
> 5. Si el gallinero de 300 ponedoras para consumo del seminario, a unos 580 m, se registra dentro del mismo predio avícola o como otro predio sujeto al numeral 13.1.2.
> 6. Si los estanques de tilapia y las albarradas del mismo predio, a unos 790 m, se consideran humedales o lagunas con aves silvestres para el numeral 13.1.4.
> 7. Si existen predios avícolas o porcinos registrados de terceros a menos de 3 km de las coordenadas indicadas.
> 8. Si la exención del numeral 6.1.3 de la Resolución 0287 alcanza a la granja porcina comercial respecto de los galpones avícolas, del faenamiento, de la sala de derivados y de la planta de alimento del mismo propietario, y respecto de los cerdos de traspatio comercial del mismo predio.
> 9. Si una ampliación posterior con un galpón o una sección adicional se rige por la separación de 20 m del numeral 13.2.3 literal j o por la del doble del ancho del numeral 14.3 literal d.
> 10. Qué categoría corresponde al predio según la capacidad máxima simultánea y si cambia algún requisito entre granja mediana y granja grande.
>
> Se adjuntan la escritura del predio, el croquis con la ubicación de los galpones y de las demás instalaciones, el plano de curvas de nivel y la descripción del programa de bioseguridad.
>
> [Firma, cargo, teléfono y correo]'''
A_(carta + '\n')
A_('## Diseño vigente y diseño optimizado\n')
fo = json.load(open('/home/claude/v13/fichas_R.json')); fn = json.load(open('/home/claude/v13/fichas_R_avi.json'))
def poc(f): return [x for x in f['fichas'] if x['a'] == 'POC'][0] if isinstance(f['fichas'], list) else f['fichas']['POC']
po, pn = poc(fo), poc(fn)
A_('| Concepto | Versión 13 vigente | Optimizado |\n|---|---|---|')
for r in (('Superficie de galpones', '3.631 m²', '3.240 m²'), ('Capacidad simultánea', 'sin definir, 20.890 aves en promedio', f'{n(rec["aves_sim_media"])} en promedio y {n(rec["aves_sim_max"])} como máximo'),
          ('Producción anual', '181.550 pollitos, 310,5 t de carne', 'igual'), ('Inversión en galpones, equipo, plataforma y capital de trabajo', f'USD {n(po["inversion"])}', f'USD {n(pn["inversion"])}'),
          ('Sitio y bodega', 'USD 9.800', 'USD 18.200'), ('Jornales de obra de la Orden', n(1815.5*3), n(1815.5*M['jor_m2']*M['m2_lote'])), ('Capital de trabajo', f'USD {n(po["capital_trabajo"])}', 'igual'),
          ('Alimento', '788 t por año', 'igual'), ('Agua', '2.179 m³ por año', f'{n(C["agua"]["total"])} m³ por año'), ('Energía', 'sin estimar', f'{n(en["total"])} kWh por año'),
          ('Mano de obra permanente', '5.446 jornales por año', 'igual'), ('Capacidad de faena', 'sin dimensionar', f'{n(f_["aves_dia_max"])} aves por día, {f_["dias_anio"]} días por año'),
          ('Ganancia operativa de la unidad', f'USD {n(po["ganancia"])} por año', 'igual'), ('Reposición anual de instalaciones', f'USD {n((po["inversion"]-po["capital_trabajo"])*0.6/12)}', f'USD {n((pn["inversion"]-pn["capital_trabajo"])*0.6/12)}'),
          ('Efectivo externo del proyecto recomendado', 'USD 287.108, pico en el mes 39', f'USD {n(R["B_250"]["ext"])}, pico en el mes {R["B_250"]["mes_ext"]}'),
          ('Plazos', 'primer lote en 2027, escala completa en 2035', 'iguales. Cada galpón lleva 625 jornales, unos cuatro meses con ocho personas y un maestro')):
    A_('| ' + ' | '.join(r) + ' |')
A_('\n## Las cuatro implementaciones recalculadas\n')
A_('Los planes son los mismos de la versión 13, con las mismas actividades, escalas y fechas. Solo cambian los parámetros de la unidad avícola. En la implementación de USD 100.000 el segundo reservorio entra en 2028 para cerrar el balance de agua.\n')
A_('| Implementación | Aporte en régimen USD | Cobertura | Caja en régimen USD | Efectivo externo máximo USD | Valor actual neto USD | Tasa interna | Año del 60 % | Inversión a 10 años USD |\n|---|---|---|---|---|---|---|---|---|')
for k in ('B_100', 'B_150', 'B_250', 'A'):
    o, r = O[k], R[k]
    A_(f'| {NOM[k]}, versión 13 | {n(o["aporte"])} | {n(o["aporte"]/4950,1)} % | {n(o["caja"])} | {n(o["ext"])} | {n(o["van"])} | {n(o["tir"]*100,1)} % | {o["anio60"]} | {n(o["inv10"])} |')
    A_(f'| {NOM[k]}, con el diseño optimizado | {n(r["aporte"])} | {n(r["aporte"]/4950,1)} % | {n(r["caja"])} | {n(r["ext"])} | {n(r["van"])} | {n(r["tir"]*100,1)} % | {r["anio60"]} | {n(r["inv10"])} |')
A_('\nEl efectivo externo medido queda ahora cerca de cada tope: USD 113.287 contra 100.000, USD 160.965 contra 150.000 y USD 217.420 contra 250.000. Las diez pruebas de regresión de la versión 13 siguen dando bien, incluida la de producción propia.\n')
A_('Los precios, la demanda y los costos de operación no cambiaron. El estrés de la versión 13 sigue vigente: cada 1 % del precio de la carne mueve unos USD 18.000 por año.\n')
A_('## Cronograma de obra\n')
A_('| Período | Tarea |\n|---|---|')
for a, b in (('Enero y febrero de 2027', 'Consulta a Agrocalidad, levantamiento con nivel y GPS, inventario del guadual existente, registradores de temperatura en el sitio'),
             ('Marzo a mayo de 2027', 'Camino, terraza del galpón 1, acometidas de agua y luz, cerco y filtro sanitario, corte y preservado de 170 cañas'),
             ('Junio a agosto de 2027', 'Sección 1 del galpón 1, bodega y planta de alimento, faena básica'), ('Septiembre de 2027', 'Primer lote. El plan prevé 10.000 pollitos en 2027'),
             ('2028', 'Sección 2. 33.500 pollitos'), ('2029', 'Sección 3 y cierre del galpón 1. 54.300 pollitos'), ('2030', 'Terraza del galpón 2 y secciones 4 y 5. 89.400 pollitos'),
             ('2031', 'Secciones 6 y 7 con caña de la plantación propia. Terraza del galpón 3. 121.300 pollitos'), ('2033', 'Secciones 8 y 9. 163.600 pollitos'), ('2035', 'Escala completa de 181.550 pollitos')):
    A_(f'| {a} | {b} |')
A_('\nSi Agrocalidad responde que el sitio no cumple, ninguna obra avícola empieza y el diseño se traslada a otro sitio con los mismos módulos.\n')
A_('## Puntos para la revisión\n')
A_('### Veterinaria\n')
for t in ('Regla de densidad por mes y peso de faena de 2,4 kg a los 42 días.', 'Esquema de tres edades por galpón y nueve en el sitio, con el plan de vacunación.', 'Relación de agua y alimento de 2,2 litros por kg usada para la bebida.',
          'Raleo a los 35 días en los meses de 20 kg/m² como alternativa a ingresar menos pollitos.', 'Convivencia con las 300 ponedoras y con los estanques de tilapia.', 'Manejo de la mortalidad, de la cama y de los efluentes de faena.'): A_('- ' + t)
A_('\n### Estructural\n')
for t in ('Pórticos de caña de 12 m con columna central, uniones y arriostramiento frente a viento y sismo.', 'Dados, anclajes y drenaje de coronación de las terrazas.', 'Estabilidad de los taludes de corte y de relleno en pendientes de 15 a 25 %.',
          'Décima sección sobre pendiente mayor de 25 %.'): A_('- ' + t)
A_('\n### Mediciones pendientes\n')
for t in ('Levantamiento del sitio con nivel y GPS.', 'Temperatura y humedad en el sitio.', 'Inventario de cañas maduras del guadual existente.', 'Cotización de cubierta, malla, cortinas, equipo, cámara de frío y línea de faena.', 'Distancia a la cabecera parroquial y a granjas registradas de terceros.'): A_('- ' + t)
A_('\n## Fuentes\n')
for t in ('Aviagen, Ross Broiler Management Handbook 2025, páginas 65, 70, 99 y 121.', 'Agrocalidad, Resolución 0286, instructivo para el registro y certificación zoosanitaria de predios avícolas, 12 de noviembre de 2024.',
          'Agrocalidad, Resolución 0287, instructivo para granjas porcinas, noviembre de 2024.', 'Open-Meteo, reanálisis ERA5, datos diarios de 2021 a 2025 para la celda −1,652 y −80,579.', 'OneEstimate, lista de precios de materiales de construcción en Ecuador, agosto de 2026, para el cemento.',
          'Modelo financiero de la versión 13 y relieve del mapa interactivo del proyecto.'): A_('- ' + t)
open('/home/claude/v13/avi/doc_avi.md', 'w').write('\n'.join(L) + '\n'); print(len('\n'.join(L)))
