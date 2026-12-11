# -*- coding: utf-8 -*-
"""Tablas de texto de la versión 13, compartidas por el Excel y el documento."""

MATRIZ_COLS = ['Actividad', 'Escala original', 'Mayor escala estudiada', 'Aprobada por la Orden', 'Versión 12', 'Versión 13', 'Motivo de la reducción', 'Tipo de restricción', 'Cómo se recupera']
MATRIZ = [
 ['Pollos de engorde', '300 por año (v5.1)', '123.200 por año (v8)', '1.000 por año (v5.1)', 'Ninguno propio en el plan de referencia; 88.800 en la variante propia', '{pollos} por año', 'Mercado de 5.000 consumidores y compra a terceros', 'Hipótesis del modelo', 'Mercado regional por niveles y todo el techo del sitio sur-sudeste para pollos'],
 ['Gallinas ponedoras', '300 aves (v1)', '2.300 aves (v9)', '50 aves para la casa (v5.1)', 'Ninguna', '{gallinas} aves en el gallinero existente', 'El metro cuadrado de galpón rinde cinco veces más con pollos; ave adulta a USD 90', 'Económica', 'Escala comercial sólo con una tercera plataforma de galpones'],
 ['Cerdos', '10 por año (v5.1)', '1.580 por año (v8); 1.260 en la v11', '10 por año (v5.1)', 'Ninguno propio; tope de 200', '{cerdos} por año: {cerdos_t} en traspatio comercial y {cerdos_k} en granja comercial', 'Resolución 0287: 3 km entre granja porcina nueva de 11 madres o más y granja avícola', 'Normativa con excepción por barreras que decide Agrocalidad', 'Segundo sitio de granjas y solicitud de evaluación de barreras'],
 ['Lechería', '2 vaquillonas (v1)', '40 vacas y 75.900 litros (v7)', 'Rodeo fundador de hasta 20 vientres con retención (v8)', '20 vacas', '{vacas} vacas y {leche} litros', 'Leche de la Costa a 4,2 litros por vaca (ESPAC 2025) en lugar de 8', 'Corrección técnica', 'Retención de vientres; concentrado propio a USD 0,46 por kg'],
 ['Quesería', 'Fuera del plan (v5.1)', '18.750 libras (v7)', 'Con leche propia', '12.000 libras', '{queso} libras', 'Sigue a la leche', 'Corrección técnica', 'Crece con el rodeo'],
 ['Tilapia', 'Descartada sin agua comprobada (v1)', '2 ha y 12 t (v7)', 'Sin definición', '0,25 a 0,5 ha', '{til_ha} ha y {til_t} t', 'Reposición de 5 mm por día cargada a los pozos', 'Hipótesis del modelo', 'Estanques de 1,8 m en el bajo, cargados con lluvia y escorrentía'],
 ['Guadua', 'Sin escala', '17,5 ha y 17.000 cañas curadas (v7)', 'Con chusquines propios', '19,7 ha y 13.640 cañas', '{gua_ha} ha y {canas} cañas curadas', 'Parte del bajo pasa a estanques y pasto', 'Elección territorial', 'Sin cambio: riberas y laderas fuertes plantadas enteras'],
 ['Café', '0,5 ha (v5.1)', '10 ha (v5.1, año 2036)', '1 ha hasta 2030; hasta 10 ha con el hito H9', '1 a 2 ha', '1 ha desde 2027', 'Rinde medio de Manabí de 169 kg por ha', 'Decisión aprobada y dato técnico', 'Ampliación con dos cosechas propias y precio comprobado'],
 ['Cacao', '0,25 ha (v5.1)', '12 ha (evaluación del 60 %)', '1,75 ha con riego', '1,75 a 2,25 ha', '1,75 ha desde 2028', 'Agua de año seco', 'Hídrica', 'Reservorio y prueba de bombeo antes de ampliar'],
 ['Apicultura', '10 colmenas', '50 colmenas', '50 colmenas', '50 colmenas', '50 colmenas', 'Sin reducción', '', ''],
 ['Maní', 'Procesado de maní comprado (v6)', '10.200 libras (v12)', 'Sin definición', '10.200 libras con maní comprado', 'Opcional: 1.800 a 3.600 libras con maní propio; no entra en la implementación recomendada', 'Producción propia obligatoria; la ladera abierta rinde más con pasto de corte y frutales', 'Regla de esta versión y tierra', 'Cultivo en 0,9 a 1,8 ha de ladera si se prefiere al pasto; más superficie sólo en las 500 ha'],
 ['Cultivos y frutales', 'Maíz 3,65 ha, huerta, frutales y plátano (v5.1)', 'Los mismos', 'Canasta de la casa', 'Maíz 1,7 a 2,7 ha', 'Maíz {maiz} ha, arroz {arroz}, plátano {plat}, huerta {hue}, frutales {fru}', 'Tierra abierta de 7,3 ha', 'Territorial real', 'Maíz y forraje en las 500 ha si se confirma'],
 ['Balanceados', 'Molino chico', 'Planta de USD 18.000 (v8)', 'Sin definición', 'Fuera del plan de referencia', 'Molino desde 2027 y {maiz_t} t de maíz por año', 'Seguía a las granjas', '', ''],
 ['Faena, despiece y chacinados', 'Faena avícola básica', '16,2 t de chacinados (v8)', 'Factible en el predio', '10,2 t con cerdo comprado', '{chac} t con cerdo propio: {chp} artesanal, {chl} longaniza y {chc} cuencano', 'Precio único de USD 3,30 y carne comprada', 'Hipótesis del modelo', 'Precio y mercado por producto'],
 ['Preservado de guadua', 'Sin escala', '17.000 cañas', 'Sin definición', '13.640 cañas', '{canas} cañas desde 2031', 'Sigue a la guadua', '', ''],
 ['Comercialización propia', '2.550 consumidores (v6)', '8.000 (v8); 15.000 en sensibilidad (v6)', 'Diversas vías', '5.000 consumidores', '{cons} consumidores equivalentes', 'Tope de 5.000 tomado de la población de la parroquia', 'Hipótesis del modelo', 'Nivel A hasta 7.650 y nivel B hasta 4.850'],
]

RESTR_COLS = ['Restricción', 'Verificación', 'Solución incorporada', 'Inversión', 'Ganancia anual recuperada', 'Momento']
RESTR = [
 ['Compra y reventa de producto terminado', 'Era una posibilidad del modelo v12', 'Eliminada del conjunto de decisiones; prueba de regresión de producción propia', '0', 'El plan de referencia v12 valía {gx75} sin reventa', 'Vigente'],
 ['Mercado de 5.000 consumidores', 'Hipótesis: la Orden no fijó techo', 'Nivel A (Pedro Pablo Gómez, Paján, Jipijapa) hasta 7.650 y nivel B (Puerto López y resto de los tres cantones) hasta 4.850 con canal 30 % más caro', 'USD 4.000 por cada 1.000 consumidores', '{d_mercado}', 'Curva 2027 a 2031'],
 ['Tope de 10 madres', 'Real: Resolución 0287. La distancia interna máxima del predio es 1.916 m', 'Traspatio comercial desde 2027 y granja comercial en un segundo sitio con evaluación de barreras de Agrocalidad', 'USD 30.000 del sitio más galpones', '{d_cerdos}', '2029, condicionado'],
 ['Tilapia en 0,25 ha', 'Hipótesis: los pozos reponían 5 mm por día', 'Estanques de 1,8 m en el bajo; lluvia sobre el espejo 24.840 m³ y escorrentía 19.560 m³ por año; reposición de 250 m³ por ha y mes seco', 'USD 12.000 de obra adicional; USD 22.000 a 99.000 si la infiltración pasa de 3 mm por día', '{d_tilapia}', '2028 y 2030'],
 ['Faltante de agua de junio a noviembre', 'Real: el balance mensual de la v12 no cerraba', 'Reservorios de 6.000 m³, cosecha de techos, pozos y albarrada como inversiones que el modelo elige; cierre mensual obligatorio', '{inv_agua}', 'Sostiene cacao, huerta y estanques', '2028 a 2031'],
 ['Techo del sitio avícola', 'Real con los datos de relieve disponibles: 3.710 m²', 'Todo el techo para pollos; los cerdos comerciales van al segundo sitio', 'Incluida', 'Una plataforma más con 1.000 m² de techo sumaría {d_techo}', 'Ampliación condicionada a ubicar el sitio'],
 ['Arranque de una sola unidad por año', 'Error heredado en las actividades copiadas', 'Corregido', '0', 'Incluida en el resultado', 'Vigente'],
 ['Escala mínima porcina de 300 cerdos', 'Incompatible con el traspatio comercial', 'Mínimo de 100 cerdos por año', '0', 'Permite empezar en 2027', 'Vigente'],
 ['Pollos y gallinas con balanceado comprado sin ocupar techo', 'Omisión del modelo', 'Ocupan techo como los demás', '0', 'Evita un resultado inflado', 'Vigente'],
 ['2027 sin bloque comercial', 'Hipótesis de la v12', 'Eliminada: las pruebas se hacen con los primeros lotes propios', '0', 'Primeras ventas en el segundo semestre de 2027', 'Vigente'],
 ['Chacinados a precio único', 'Hipótesis', 'Tres productos con precio y mercado propios', '0', 'Incluida en el resultado', 'Vigente'],
 ['Jornales de la Orden como techo', 'No era techo en el modelo', 'Contratación sin tope cuando deja excedente', '0', '{puestos} puestos remunerados', 'Vigente'],
 ['Tierra abierta para granos', 'Real: 7,3 ha abiertas', 'Maíz comprado; las 500 ha quedan como proyecto complementario', '0', 'Maíz propio entre USD 278 y 366 por t frente a 409 de la banda', 'Condicionado'],
]

VALID_COLS = ['Validación', 'Acción', 'Responsable sugerido', 'Costo', 'Plazo', 'Decisión que depende']
VALID = [
 ['Categoría porcina y barreras', 'Oficio a la dirección distrital de Agrocalidad en Manabí con el plano de los dos sitios y pedido de inspección', 'Padre administrador con veterinario autorizado', 'USD 300 a 500 de honorarios (estimado)', 'Enero a junio de 2027', 'Segundo sitio y granja de {cerdos_k} cerdos por año'],
 ['Ubicación del segundo sitio', 'Recorrida con GPS del bloque sur según el protocolo', 'Encargado de campo', '4 jornales', 'Febrero de 2027', 'Dónde va la granja comercial y su camino'],
 ['Infiltración del bajo', 'Pozo de prueba de 10 por 10 m y 1,5 m de hondo; lectura diaria de nivel durante 15 días', 'Encargado de campo', 'USD 400 de máquina (estimado)', 'Junio y julio de 2027', 'Estanques sin revestir, con arcilla o con geomembrana'],
 ['Caudal de los pozos', 'Prueba de bombeo de 8 horas en el pozo actual y aforo del arroyo', 'Encargado de campo', 'USD 300 a 600 (estimado)', 'Septiembre y octubre de 2027', 'Segundo y tercer pozo y riego del cacao'],
 ['Precio y demanda reales', 'Registro semanal de pedidos, precio cobrado, recompra y costo de reparto con los primeros lotes propios', 'Responsable de ventas', 'Incluido en la operación', 'Agosto de 2027 a enero de 2028', 'Segundo y tercer bloque de galpones'],
 ['Comprador de caña curada', 'Cartas de compra por 7.000 cañas o más', 'Padre administrador', 'Sin costo', 'Antes de 2030', 'Planta de preservado'],
 ['Jornales efectivos de la Orden', 'Planilla de asistencia de ocho semanas', 'Padre administrador', 'Sin costo', 'Enero y febrero de 2027', 'Cuántos puestos contratar en 2027'],
 ['Licencia de agua', 'Certificado de disponibilidad y licencia de exploración para los pozos nuevos', 'Padre administrador', 'Trámite sin tasa; estudio a cotizar', 'Primer semestre de 2027', 'Perforación de 2028'],
]

PROTOCOLOS = [
 ['Segundo sitio de granjas', 'Recorrer el bloque sur con GPS a 700 m o más del sitio avícola y a 450 m o más del seminario y de Lepanto. Buscar 0,6 ha con pendiente de hasta 20 %. Tomar un punto cada 20 m en el perímetro y en dos diagonales, con cota. Anotar cobertura, distancia al arroyo y casas visibles. Fotografiar hacia los cuatro rumbos desde el centro.'],
 ['Infiltración del bajo', 'Excavar en junio un pozo de 10 por 10 m y 1,5 m de hondo en el centro del bajo. Llenarlo hasta 1,2 m. Clavar una regla. Leer el nivel todos los días a la misma hora durante 15 días. Poner al lado una tina de 60 cm de diámetro llena de agua y leerla igual. La infiltración es la bajada del pozo menos la bajada de la tina. Con 2,5 mm por día o menos los estanques van sin revestir.'],
 ['Prueba de bombeo', 'En septiembre u octubre medir el nivel del pozo en reposo. Bombear 8 horas seguidas llenando un tanque de volumen conocido y anotar el tiempo de cada llenado. Medir el nivel al apagar y cada 15 minutos durante 2 horas. Repetir a los 7 días.'],
 ['Aforo del arroyo', 'Una vez por mes de junio a diciembre, llenar un balde de 20 litros en un salto o caño y medir el tiempo tres veces. Si no hay salto, medir ancho, hondo y velocidad con un flotador en 5 m.'],
 ['Registro comercial', 'Planilla semanal por punto de entrega: hogares que pidieron, kg por producto, precio cobrado, cobros pendientes, hogares que repiten, km recorridos y horas de armado y reparto.'],
]

EJEC_COLS = ['Período', 'Obras', 'Cultivos y animales', 'Equipos y personal', 'Trámites, mediciones y ventas', 'Desembolso']
EJEC = [
 ['Enero a marzo de 2027', 'Replanteo del camino y del sitio sur-sudeste; reparación del gallinero y de la bodega', 'Siembra de maíz, arroz, legumbres, plátano y huerta; 0,5 ha de café; primeros frutales; 5 ha de guadua en riberas con chusquines del predio; 10 colmenas; compra de 20 vientres lecheros', 'Cotización de galpones, molino, faena, sala y planta láctea; planilla de jornales de la Orden', 'Registro avícola y porcino de traspatio en Agrocalidad; oficio por la granja comercial; RUC y facturación; certificado de disponibilidad de agua; recorrida del segundo sitio', '{d_q1}'],
 ['Abril a junio de 2027', 'Camino de 600 m y plataforma del sitio; primer galpón de pollos de 200 m²; corral porcino de traspatio; molino y bodega; pozo de prueba en el bajo', '10 madres y un padrillo; 100 gallinas; primer lote de 500 pollitos en junio', 'Molino de USD 8.729; equipo de faena avícola; congeladores y hieleras; un encargado de granja', 'Inscripción de los primeros hogares en Pedro Pablo Gómez y Paján; permiso de ARCSA de la sala', '{d_q2}'],
 ['Julio a diciembre de 2027', 'Sala de despiece y chacinados; planta láctea; ampliación a 600 m² de galpones según ventas', 'Lotes semanales de pollos hasta {pollos_2027} en el año; primeras faenas de cerdo en diciembre', 'Responsable de ventas y reparto; dos ayudantes de faena por jornal', 'Venta por pedidos desde agosto; prueba de infiltración; prueba de bombeo; registro comercial semanal', '{d_s2}'],
 ['2028', 'Primera hectárea de estanques; reservorio de 6.000 m³; albarrada; tercer pozo con licencia; galpones hasta {techo_2028} m²', 'Cacao 0,5 ha con riego; tilapia en la primera hectárea; guadua en laderas fuertes; 20 colmenas más', 'Contratación según la tabla de mano de obra', 'Entrada a Jipijapa; decisión sobre el segundo sitio con la respuesta de Agrocalidad', '{d_2028}'],
 ['2029', 'Segundo sitio de granjas y primer módulo de {cerdos_2029} cerdos por año; galpones hasta {techo_2029} m²', 'Cacao hasta 1 ha; pie de cría porcino propio', 'Encargado de la granja porcina', 'Entrada al segundo nivel de destinos si el primero está cubierto', '{d_2029}'],
 ['2030 y 2031', 'Segunda hectárea de estanques; segundo reservorio; planta de preservado; galpones hasta {techo_2031} m²', 'Cacao 1,75 ha; primeras cañas de guadua para curar', 'Equipo de preservado', 'Venta de caña curada con cartas de compra', '{d_3031}'],
 ['Régimen, desde {anio_regimen}', 'Reposiciones y mantenimiento', '{pollos} pollos, {cerdos} cerdos, {til_t} t de tilapia, {leche} litros de leche y {canas} cañas curadas por año', '{puestos} puestos remunerados y los jornales de la Orden', '{cons} consumidores equivalentes', 'Reposiciones'],
]

MERCADO_COLS = ['Destino', 'Población del censo de 2022', 'Nivel', 'Consumidores equivalentes del diseño', 'Parte de la población', 'Estado']
MERCADO = [
 ['Pedro Pablo Gómez (parroquia de Jipijapa)', '4.067', 'A', 'Incluida en Jipijapa', '', 'Demanda estimada; se valida con los primeros lotes'],
 ['Jipijapa (cantón; ciudad 44.870)', '78.117', 'A', '', '', 'Demanda estimada'],
 ['Paján (cantón; ciudad 7.686)', '41.879', 'A', '7.650 entre Jipijapa y Paján', '6,4 % de 119.996', 'Demanda estimada'],
 ['Puerto López (cantón; ciudad 12.598)', '25.630', 'B', 'Hasta 4.850 más, con mayor penetración en los tres cantones', '12.500 es el 8,6 % de 145.626', 'Mercado potencial'],
 ['Guayaquil', '2,7 millones', 'Fuera del diseño', 'Salida para excedentes y caña curada', '', 'Pollo a USD 1,40 la libra: no cubre flete y canal con trabajo pago'],
]
