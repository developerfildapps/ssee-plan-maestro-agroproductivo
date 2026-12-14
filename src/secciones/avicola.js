import { h, fmt, usd, usdS, pct, state, seccion, nota, tabla, pestañas, MESES, esc, sum } from '../util.js';
import { grafico, ejeUSD, IMPLCOL } from '../charts.js';

export function render(main, { D }) {
  const A = D.avicola, P = A.pres, CJ = A.conj, B = A.base, rec = A.conf.medio[1], cmp = A.comparacion, im = D.impl[state.impl];
  main.append(h('div', { class: 'eyebrow' }, 'La producción'), h('h1', {}, 'Unidad avícola'));
  main.append(h('p', { class: 'lede' }, 'Pollos parrilleros en galpones abiertos del sitio sur-sudeste, construidos por secciones de 12 × 30 m. Cada propuesta tiene su escala: A, B y C empiezan con la misma primera sección en 2037 y se diferencian en cuántas secciones suman. La faena, el frío y la venta son propios; los pollitos BB y el núcleo del alimento se compran.'));
  main.append(nota('Condiciones: respuesta de Agrocalidad sobre la distancia a centros poblados, autorización del desmonte, verificación térmica y levantamiento del sitio. El galpón es de caña guadua condicionado al cálculo estructural, a la cotización y a la prueba de preservado; si falta una condición, la sección se hace convencional.', 'cond'));
  // la unidad de cada propuesta
  const POC = D.actividades.find(a => a.a === 'POC'), ult = x => D.impl[x].fisico[D.impl[x].fisico.length - 1], rg = x => POC.por_impl[x].reg;
  const pol = x => rg(x).fisico, fae = x => pol(x) * (1 - B.mort), carne = x => (POC.por_impl[x].produccion_reg || {}).pollo || 0;
  const alim = x => CJ.alimento.t_anio / B.pollitos * pol(x), aguaA = x => pol(x) / 100 * CJ.agua_lote_mes * 12;
  const secs = x => D.impl[x].fisico.map((f, k) => [2027 + k, f.secciones]).filter(([, s_], k, arr) => s_ > (k ? arr[k - 1][1] : 0));
  const anios = x => { const f = D.impl[x].fisico, out = []; f.forEach((z, k) => { if (z.secciones > (k ? f[k - 1].secciones : 0)) out.push(`${z.secciones - (k ? f[k - 1].secciones : 0)} en ${2027 + k}`); }); return out.join(', '); };
  const filasU = [['Secciones de 12 × 30 m en régimen', x => fmt(ult(x).secciones)], ['Superficie de galpón instalada', x => fmt(ult(x).galpon_construido_m2) + ' m²'], ['Secciones nuevas por año de entrada en servicio', anios],
    ['Construcción y pago de la primera sección', () => 'septiembre a noviembre de 2036'], ['Pollitos ingresados por año', x => fmt(pol(x))], ['Lotes de 100 pollitos por año', x => fmt(pol(x) / 100)],
    ['Pollos faenados por año, con 5 % de mortalidad', x => fmt(fae(x))], ['Pollo en canal producido', x => fmt(carne(x)) + ' kg'], ['Peso vivo a faena', () => fmt(B.vivo, 2) + ' kg a los 42 días'], ['Peso en canal por pollo', () => fmt(B.kg_canal / B.faenados, 2) + ' kg'],
    ['Conversión alimenticia sobre peso vivo', () => fmt(A.fcr.fcr_vivo, 2) + ' kg por kg'], ['Alimento por año', x => fmt(alim(x)) + ' t'], ['Maíz comprado para el alimento', x => fmt(rg(x).maiz_kg / 1000) + ' t'],
    ['Agua por año: bebida, faena, lavado y personal', x => fmt(aguaA(x)) + ' m³'], ['Agua en el mes seco', x => fmt(rg(x).agua_mes_seco) + ' m³'], ['Faena por semana', x => fmt(fae(x) / 52) + ' pollos'],
    ['Jornales por año', x => fmt(rg(x).jornales)], ['Personal equivalente', x => fmt(rg(x).jornales / 250, 1) + ' puestos'], ['Caña guadua para la obra', x => fmt(ult(x).secciones * P.canas / 3) + ' cañas'],
    ['Inversión de la unidad, 2027 a 2051', x => usd(POC.por_impl[x].inversion)], ['Facturación de pollo en régimen', x => usd(rg(x).facturacion)], ['Margen directo en régimen', x => usd(rg(x).margen)]];
  main.append(seccion('La unidad avícola de cada propuesta', 'Valores de régimen, promedio de 2042 a 2051. La columna de la propuesta elegida arriba lleva la marca «elegida».',
    tabla(['Concepto', ...D.orden.map(x => x === state.impl ? `${x} · ${D.impl[x].corto} (elegida)` : `${x} · ${D.impl[x].corto}`)], filasU.map(([n, f]) => [n, ...D.orden.map(x => f(x))]), { num: [1, 2, 3] }),
    nota('La cadena de frío va de la cámara de la finca al comercio o al local con flete refrigerado contratado. La faena se dimensiona con el día de mayor carga de lotes, no con el promedio. Cada sección se construye en la estación seca anterior al año en que entra en servicio.')));
  const eg = h('div', { class: 'chart', style: 'height:260px' });
  main.append(seccion('Pollitos ingresados por año', 'Las tres propuestas, de 2027 a 2051.', eg));
  grafico(eg, { aria: 'Pollitos ingresados por año en las tres propuestas', legend: {}, xAxis: { type: 'category', data: D.meta.anios.map(String) }, yAxis: { type: 'value', name: 'pollitos', axisLabel: { formatter: v => fmt(v) } },
    series: D.orden.map(i => ({ name: `${i} · ${D.impl[i].corto}`, type: 'line', step: 'end', symbol: 'none', data: (D.impl[i].Ly.POC || []).map(x => Math.round(x * 100)), lineStyle: { width: i === state.impl ? 3 : 1.5 }, color: IMPLCOL[i] })) });
  main.append(seccion('Diseño de referencia: capacidad máxima del sitio', null, nota(`Lo que sigue es la capacidad técnica máxima del sitio sur-sudeste, no el tamaño de las propuestas: tres galpones de 12 × 90 m en nueve secciones de 360 m², ${fmt(3240)} m² y ${fmt(B.pollitos)} pollitos ingresados por año. Sirve de referencia constructiva y sanitaria para ampliar por secciones. A usa ${fmt(ult('A').secciones)} secciones, B ${fmt(ult('B').secciones)} y C ${fmt(ult('C').secciones)}.`, 'alerta')));
  // qué cuenta el modelo
  main.append(seccion('Qué cuenta el modelo en el diseño de referencia', 'El modelo expresa pollitos ingresados. Los 181.550 del diseño de referencia son pollitos que entran a los galpones con las nueve secciones.', tabla(['Concepto', 'Por año'], [
    ['Pollitos ingresados', fmt(B.pollitos)], ['Pollos faenados (5 % de mortalidad)', fmt(B.faenados)], ['Pollos vendidos fuera del predio en la propuesta ' + state.impl + ', régimen', fmt((im.flujos.pollo.v1.slice(15, 25).reduce((s, x) => s + x, 0) + im.flujos.pollo.v2.slice(15, 25).reduce((s, x) => s + x, 0)) / 10 / (B.kg_canal / B.faenados))], ['Carne en canal', fmt(B.kg_canal) + ' kg'],
    ['Peso vivo a faena', fmt(B.vivo, 2) + ' kg a los 42 días'], ['Alimento', `${fmt(CJ.alimento.t_anio)} t (434 kg por cada 100 pollitos ingresados)`]], { num: [1] }),
    nota(`Conversión implícita: ${fmt(A.fcr.fcr_vivo, 2)} kg de alimento por kg de peso vivo, contando el alimento de las aves que mueren. El objetivo de Ross 308 en buenas condiciones es de ${fmt(A.fcr.ross_42d.peso / 1000, 2)} kg a los 42 días con conversión ${fmt(A.fcr.ross_42d.fcr, 2)}. El modelo usa valores más prudentes para un galpón abierto en clima cálido.`)));
  // clima y densidad
  const el = h('div', { class: 'chart' });
  main.append(seccion('Clima del sitio y densidad de cada mes', `ERA5 de 2021 a 2025 para la celda del predio, corregido ${fmt(B.ajuste_altura, 1)} °C por altura. El manual Ross 2025 admite 20 a 25 kg/m² a la faena en galpones abiertos de clima cálido y 16 a 18 kg/m² en las épocas más calurosas. El clima no muestra una estación de calor extremo: es cálido y húmedo todo el año.`, el,
    tabla(['Mes', 'Máxima media °C', 'Máxima del 10 % más cálido °C', 'Mínima media °C', 'Humedad %', 'Densidad kg/m²', 'Pollitos por m²', 'Año cálido kg/m²'], A.clima.map(c => [MESES[c.mes - 1], fmt(c.tmax, 1), fmt(c.tmax_p90, 1), fmt(c.tmin, 1), c.hr, c.d_medio, fmt(c.d_medio / B.vivo / 0.95, 1), c.d_calido]), { num: [1, 2, 3, 4, 5, 6, 7] }),
    nota('Regla usada, a validar por el veterinario: 24 kg/m² con mínima menor de 19,5 °C y máxima menor de 27 °C; 20 kg/m² con mínima de 20,5 °C o más; 22 kg/m² el resto. Dos registradores de temperatura y humedad en el sitio la reemplazan por datos medidos.', 'cond')));
  grafico(el, { aria: 'Temperaturas y densidad por mes', xAxis: { type: 'category', data: MESES.map(m => m.slice(0, 3)) }, yAxis: [{ type: 'value', name: '°C', min: 14 }, { type: 'value', name: 'kg/m²', min: 0, max: 30 }],
    series: [{ name: 'Máxima media', type: 'line', data: A.clima.map(c => c.tmax), color: '#9b3b2f' }, { name: 'Mínima media', type: 'line', data: A.clima.map(c => c.tmin), color: '#2f6f9f' },
      { name: 'Densidad (clima medio)', type: 'bar', yAxisIndex: 1, data: A.clima.map(c => c.d_medio), color: '#6b7a3a' }, { name: 'Densidad (año cálido)', type: 'bar', yAxisIndex: 1, data: A.clima.map(c => c.d_calido), color: '#b8913a' }] });
  const u = A.objetivo_usuario;
  main.append(h('p', {}, `Referencia propuesta por la Orden: 7,5 pollitos por m² en calor extremo y 10,4 en el resto. Con 2,4 kg y 5 % de mortalidad equivalen a ${fmt(7.5 * 0.95 * 2.4, 1)} y ${fmt(10.4 * 0.95 * 2.4, 1)} kg/m², dentro de las bandas de Ross. Con dos ciclos de calor y cuatro normales dan ${fmt(u.total)} pollitos en 3.240 m². La regla por mes de esta plataforma da una cifra parecida sin suponer cuántos ciclos son calurosos.`));
  // superficie necesaria
  const mn = A.minimo;
  main.append(seccion('Superficie necesaria', null, tabla(['Caso', 'Densidad media kg/m²', 'Con lotes ajustados por mes', 'Con lotes iguales todo el año'], [['Clima medio, ciclo de 60 días', fmt(mn.medio['60'].d_media, 2), fmt(mn.medio['60'].m2_estacional) + ' m²', fmt(mn.medio['60'].m2_pareja) + ' m²'],
    ['Clima medio, ciclo de 63 días', fmt(mn.medio['63'].d_media, 2), fmt(mn.medio['63'].m2_estacional) + ' m²', fmt(mn.medio['63'].m2_pareja) + ' m²'], ['Año cálido, ciclo de 60 días', fmt(mn.calido['60'].d_media, 2), fmt(mn.calido['60'].m2_estacional) + ' m²', fmt(mn.calido['60'].m2_pareja) + ' m²'],
    ['Año cálido, ciclo de 63 días', fmt(mn.calido['63'].d_media, 2), fmt(mn.calido['63'].m2_estacional) + ' m²', fmt(mn.calido['63'].m2_pareja) + ' m²']], { num: [1, 2, 3] }),
    nota(`Los 3.240 m² dejan ${pct(3240 / mn.medio['60'].m2_estacional - 1)} de margen en clima medio. En un año 1,5 °C más cálido producen el ${pct(1 / A.conf.calido[1].uso, 0)} de la meta y hace falta una décima sección. Los 3.710 m² del sitio son capacidad territorial, no necesidad.`)));
  // configuraciones
  main.append(seccion('Configuraciones comparadas', 'Simulación diaria de un año para 172.473 pollos faenados con clima medio. La capacidad en año cálido es la fracción de la meta que se alcanza.',
    tabla(['Configuración', 'Edificios', 'm²', 'Lotes', 'Aves simultáneas máx.', 'Días de faena', 'Aves por día máx.', 'Carne por semana kg', 'Semanas sin faena', 'Año cálido'],
      A.conf.medio.map((c, k) => { const f = [c.nombre, c.galpones, fmt(c.m2), c.lotes, fmt(c.aves_sim_max), c.dias_faena, fmt(c.aves_dia_max), `${fmt(c.kg_sem_min)} a ${fmt(c.kg_sem_max)}`, c.sem_sin_faena, pct(1 / A.conf.calido[k].uso, 0)]; if (k === 1) f._cls = 'hl'; return f; }), { num: [1, 2, 3, 4, 5, 6, 8, 9] }),
    nota(`Un lote por galpón deja 15 semanas sin faena. Nueve galpones separados dan la misma rotación que nueve secciones, cuestan unos ${usd(A.extra_edificio * 6)} más en culatas y puertas y no entran en el sitio con 20 m entre edificios. Cuatro o seis galpones tampoco entran en el polígono de 1,16 ha.`)));
  // plano
  main.append(seccion('Esquema dimensionado', 'Diseño preliminar. El plano ejecutivo y el cálculo estructural quedan para el profesional que firme la obra.', h('div', { class: 'plano', html: planta(A) + corte(P) }),
    h('dl', { class: 'kv' }, ...[['Orientación', `Eje de norte a sur con ${A.terr.az}° de giro, siguiendo la curva de nivel. De este a oeste el corte pasa de ${fmt(A.terr.corte)} a ${fmt(A.terr.este_oeste.corte_m3)} m³.`],
      ['Viento', 'Del sudoeste y del oeste-sudoeste el 70 % de las horas: cruza el galpón por el lado largo.'], ['Sol de la tarde', 'Aleros de 1,2 m y cortina de sombra del lado oeste.'],
      ['Estructura', '31 pórticos cada 3 m con tres columnas de caña sobre dados de hormigón, condicionados al cálculo estructural. Si falta una condición, estructura convencional contratada, sin cotización.'],
      ['Cubierta', 'Galvalume natural reflectante a dos aguas con 27 % de pendiente y cumbrera ventilada.'], ['Laterales', 'Murete de 40 cm, malla hasta el alero y cortina de lona con malacate que abre de arriba hacia abajo.'],
      ['Ventilación asistida', 'Tres ventiladores de circulación de 36 pulgadas por sección, en las tardes de las últimas tres semanas. Sin automatización que reemplace trabajo.'],
      ['Piso y drenaje', 'Hormigón de 6 cm con pendiente a cunetas revestidas y drenaje de coronación.'], ['Bioseguridad', 'Divisiones cerradas entre secciones, puerta y pediluvio por sección, 20 m entre galpones, cerco y filtro sanitario.'],
      ['Respaldo eléctrico', 'El generador de 8.000 W existente cubre bombeo y ventiladores de una sección por vez; el frío necesita su propio respaldo, a cotizar.']].flatMap(([k, v]) => [h('dt', {}, k), h('dd', {}, v)]))));
  // presupuesto
  const t1 = tabla(['Rubro', 'Cantidad', 'Unidad', 'Precio unitario', 'Total'], [...P.materiales.map(m => [m.rubro, fmt(m.cant), m.u, usd(m.pu, 2), usd(m.total)]), { length: 5, 0: 'Obra en efectivo con 15 % de imprevistos', 4: usd(P.obra), _cls: 'hl' }].map(f => Array.isArray(f) ? f : Array.from({ length: 5 }, (_, k) => f[k] ?? '')), { num: [1, 3, 4], caption: 'Obra de un galpón de caña guadua de 12 × 90 m' });
  const t2 = tabla(['Equipo', 'Cantidad', 'Unidad', 'Precio unitario', 'Total'], [...P.equipo.map(m => [m.rubro, fmt(m.cant), m.u, usd(m.pu, 2), usd(m.total)]), { length: 5, 0: 'Equipo con imprevistos', 4: usd(P.equipo_total), _cls: 'hl' }].map(f => Array.isArray(f) ? f : Array.from({ length: 5 }, (_, k) => f[k] ?? '')), { num: [1, 3, 4] });
  const t3 = tabla(['Tarea de la Orden', 'Jornales'], [...P.jornales.map(j => [j.tarea, fmt(j.jor)]), { length: 2, 0: 'Total con dirección de obra', 1: fmt(P.jornales_total), _cls: 'hl' }].map(f => Array.isArray(f) ? f : [f[0], f[1]]), { num: [1] });
  const t4 = tabla(['Por m² de galpón', 'Convencional', 'Caña guadua (condicionado)'], [['Obra', usd(70, 2), usd(P.obra_m2, 2)], ['Equipo', usd(30, 2), usd(P.equipo_m2, 2)], ['Plataforma', usd(5.1, 2), usd(5.1, 2)],
    ['Efectivo total', usd(105.1, 2), usd(P.efectivo_m2 + 5.1, 2)], ['Jornales de la Orden', fmt(1.5, 2), fmt(P.jor_m2, 2)], ['Con los jornales valuados a USD 20', usd(105.1 + 1.5 * 20, 2), usd(P.efectivo_m2 + 5.1 + P.jor_m2 * 20, 2)], ['Con materiales 25 % más caros', 'no calculado', usd(P.sens_mas25_m2, 2)]], { num: [1, 2] });
  main.append(seccion('Presupuesto desagregado', `Solo el precio del cemento tiene fuente publicada (USD 8,95 el saco). Los demás son supuestos a cotizar. Superficie útil de un galpón: 1.080 m². Superficie de cubierta con aleros: ${fmt(P.techo_m2)} m². El galpón de caña da USD ${fmt(P.efectivo_m2, 1)} por m² en efectivo y USD ${fmt(P.efectivo_m2 + P.jor_m2 * 20, 1)} con los jornales valuados a USD 20.`, t4, h('details', { class: 'mas' }, h('summary', {}, 'Ver el detalle de obra, equipo y jornales'), t1, t2, t3),
    nota('Mantenimiento previsto: reposición del 60 % del galpón a los 12 años según el modelo, revisión anual de uniones y protección de la caña, recambio de cortinas cada 4 a 5 años (estimado). La caña tratada con bórax no debe quedar en contacto con el suelo ni expuesta a la lluvia.')));
  // guadua: secciones, cañas de obra y venta de caña de la propuesta elegida
  const iB = D.impl[state.impl], cB = iB.canas || {}, kc = cB.canas_lote || 0, LB = iB.Ly.POC || [];
  const filasCana = [];
  for (let y = 0; y < iB.fisico.length; y++) {
    const nuevos = (LB[y] || 0) - (y ? (LB[y - 1] || 0) : 0), obra = (cB.obra || [])[y] || 0;
    const ext = y + 2027 < (cB.desde || 2031) ? nuevos * kc : 0;
    if (nuevos < 0.5 && obra < 0.5) continue;
    filasCana.push([y + 2027, fmt(iB.fisico[y].secciones), fmt(ext + obra), y + 2027 < (cB.desde || 2031) ? 'guadual existente o compra' : (nuevos >= 0.5 ? 'plantación propia, descontada de la venta' : 'reposición del 60 %, plantación propia, descontada de la venta')]);
  }
  const antes = (LB[(cB.desde || 2031) - 2028] || 0) * kc, obraPropia = sum((cB.obra || []).slice((cB.desde || 2031) - 2027));
  main.append(seccion('Caña guadua: cantidad y disponibilidad', `Cada galpón lleva ${fmt(P.canas)} cañas de 6 m. Una sección lleva ${fmt(P.canas / 3)}. La tabla sigue el ritmo de obra de la propuesta ${state.impl}.`,
    tabla(['Año', 'Secciones en servicio', 'Cañas de obra', 'Origen'], filasCana, { num: [1, 2] }),
    tabla(['Caña de la plantación propia', ...[2031, 2033, 2035, 2040].map(String)], [
      ['Cosechada', ...[4, 6, 8, 13].map(y => fmt((cB.cosecha || [])[y]))],
      ['Usada en la obra de galpones', ...[4, 6, 8, 13].map(y => fmt((cB.obra || [])[y]))],
      ['Vendida rolliza o preservada', ...[4, 6, 8, 13].map(y => fmt(((cB.vendidas_rollizas || [])[y] || 0) + ((cB.vendidas_preservadas || [])[y] || 0)))]], { num: [1, 2, 3, 4] }),
    nota(`La plantación propia da caña desde 2031. Desde ese año la caña de cada sección nueva y de cada reposición sale de la plantación y el modelo la descuenta de la venta: ${fmt(obraPropia)} cañas de 2031 a 2051 en la propuesta ${state.impl}. Primero se descuenta la caña rolliza y, si no alcanza, la preservada. Las ${fmt(antes)} cañas de 2027 a 2030 salen del guadual existente cerca de Lepanto, que no está inventariado, o de la compra. Comprarlas costaría unos ${usd(antes * 3.5 * 1.15)} y el modelo no carga esa compra.`, 'cond')));
  // servicios
  const al = CJ.alimento, ag = CJ.agua, en = CJ.energia, fa = CJ.faena, fr = CJ.frio, uC = D.actividades.find(a => a.a === 'POC').unidad;
  const alimentoLote = uC.cost - 102.5 + uC.maiz * D.sens[state.impl].p_maiz, costoAl = alimentoLote * B.lotes;
  main.append(seccion('Alimento, agua, energía, faena, frío y distribución', null, tabla(['Servicio', 'Dimensión'], [
    ['Alimento', `${fmt(al.t_anio)} t por año, ${fmt(al.t_semana, 1)} t por semana y ${fmt(al.t_dia_pico, 1)} t el día de mayor consumo`],
    ['Planta de alimento', `La planta de 1 a 2 t por hora trabaja ${fmt(al.horas_molino_semana, 1)} horas por semana para los pollos. Los cerdos y las ponedoras suman maíz: la planta alcanza con un turno`],
    ['Bodega y silos', `${al.bodega_t} t de reserva: bodega de 80 m² y dos silos de 10 t para maíz`],
    ['Agua', `${fmt(ag.total)} m³ por año: bebida ${fmt(ag.bebida)}, faena ${fmt(ag.faena)}, lavado ${fmt(ag.lavado)}, personal ${fmt(ag.personal_pediluvios)}. ${fmt(CJ.agua_m3_dia, 1)} m³ por día y ${fmt(CJ.agua_dia_pico, 1)} m³ el día pico`],
    ['Energía', `${fmt(en.total)} kWh por año: frío ${fmt(en.frio)}, ventiladores ${fmt(en.ventiladores)}, molino ${fmt(en.molino)}, faena ${fmt(en.faena)}, bombeo ${fmt(en.bombeo)} y luces ${fmt(en.luces)}. Unos ${CJ.kw_pico} kW simultáneos`],
    ['Faena', `${fmt(fa.aves_dia_media)} aves por día en promedio y ${fmt(fa.aves_dia_max)} como máximo, ${fa.dias_anio} días por año. Línea de ${fa.aves_hora} aves por hora con ${fa.puestos} puestos. Dimensionada con el pico de lote, no con el promedio`],
    ['Efluentes', `${fmt(fa.agua_dia_m3, 1)} m³ por día de faena a trampa de sólidos, biodigestor y humedal. ${fmt(fa.subproductos_t)} t de subproductos por año a compost`],
    ['Frío', `Enfriado de ${fmt(fr.enfriado_kg_dia)} kg por día de faena, cámara de fresco para ${fmt(fr.camara_fresco_kg)} kg y de congelado para ${fmt(fr.congelado_kg)} kg. Unos ${fr.camara_m3} m³ útiles`],
    ['Distribución', `${fmt(CJ.distribucion.kg_semana)} kg por semana a locales propios, comercios, instituciones y mayoristas con flete refrigerado contratado; dos entregas por semana a cada localidad`],
    ['Continuidad comercial', `La carne semanal varía entre ${fmt(rec.kg_sem_min)} y ${fmt(rec.kg_sem_max)} kg por el ajuste de lotes al clima. Vender lo mismo todas las semanas exigiría ${fmt(rec.stock_venta_pareja_kg / 1000, 1)} t congeladas: las entregas siguen el calendario de lotes y los mayoristas toman lo que la red no coloca`],
    ['Cama y gallinaza', `${fmt(CJ.cama.m3_anio)} m³ de cama por año y ${fmt(CJ.cama.gallinaza_t)} t de gallinaza a compost`]]),
    nota(`El alimento avícola cuesta unos ${usd(costoAl)} por año en el modelo. Cada 1 % menos de costo de alimento con el mismo desempeño suma unos ${usd(costoAl / 100)} por año. Las dietas del modelo cumplen los requerimientos: no se propone bajarlas para ganar margen. Comprar maíz en cosecha exige más silos y capital de trabajo; no hay precios estacionales relevados para cuantificarlo.`)));
  // comparación
  const fila = (n, k, f = v => fmt(v)) => [n, typeof cmp.conv[k] === 'string' ? cmp.conv[k] : f(cmp.conv[k]), typeof cmp.guad[k] === 'string' ? cmp.guad[k] : f(cmp.guad[k]),
    typeof cmp.conv[k] === 'number' && typeof cmp.guad[k] === 'number' ? (cmp.guad[k] - cmp.conv[k] >= 0 ? '+' : '−') + f(Math.abs(cmp.guad[k] - cmp.conv[k])) : 'no comparable'];
  main.append(seccion('Construcción convencional y caña guadua', 'Las tres propuestas construyen el galpón desde 2028 con estructura de caña guadua, condicionada al cálculo estructural, la cotización de la caña y la prueba de preservado. Si falta una condición, cada sección se hace convencional.', tabla(['Indicador', 'Convencional', 'Caña guadua', 'Diferencia de la guadua'], [
    fila('Galpones', 'galpones', v => v), fila('Superficie útil (m²)', 'm2'), fila('Superficie de cubierta con aleros (m²)', 'cubierta'), fila('Superficie de plataformas (m²)', 'plataforma'), fila('Aves simultáneas, promedio', 'sim_media'), fila('Aves simultáneas, máximo', 'sim_max'),
    fila('Ciclos por sección y año', 'ciclos', v => fmt(v, 2)), fila('Pollitos ingresados', 'pollitos'), fila('Pollos faenados', 'faenados'), fila('Carne (kg)', 'carne'), fila('Obra de galpones', 'obra', usd), fila('Plataformas', 'plataforma_usd', usd), fila('Equipamiento', 'equipo', usd),
    fila('Capital de trabajo', 'ct', usd), fila('Inversión avícola total', 'inv_total', usd), fila('Sitio', 'sitio', usd), fila('Bodega y silos', 'bodega', usd), fila('Alimento (t por año)', 'alimento'), fila('Agua (m³ por año)', 'agua'), fila('Energía (kWh por año)', 'energia'),
    fila('Jornales de obra de la Orden', 'jor_obra'), fila('Jornales de operación por año', 'jor_oper'), fila('Costo operativo de la unidad', 'costo_oper', usd), fila('Ganancia operativa de la unidad', 'ganancia', usd),
    [`Efectivo externo de la propuesta ${state.impl} con todo el galpón de cada método`, usd((D.variantes.find(v => v.id === 'convencional_' + state.impl) || {}).ext), usd((D.variantes.find(v => v.id === 'guad_' + state.impl) || {}).ext), usdS(((D.variantes.find(v => v.id === 'guad_' + state.impl) || {}).ext ?? NaN) - ((D.variantes.find(v => v.id === 'convencional_' + state.impl) || {}).ext ?? NaN))]], { num: [1, 2, 3] }),
    nota('El diseño está dimensionado desde la biología y el clima, entra en el sitio y considera el agua de la faena. El ahorro de la caña guadua no se da por confirmado: queda como variante condicionada de cada propuesta.')));
  // normativa
  const N = D.norma;
  main.append(seccion('Agrocalidad: distancias y exenciones', 'Resoluciones 0286 (predios avícolas) y 0287 (granjas porcinas) de noviembre de 2024. No se presupone ninguna autorización.',
    tabla(['Numeral 0286', 'Qué pide', 'Excepción'], N.r0286.map(r => [r.n, r.t, r.exc || 'sin excepción'])), tabla(['Numeral 0287', 'Qué pide', 'Excepción'], N.r0287.map(r => [r.n, r.t, r.exc || 'sin excepción'])),
    tabla(['Relación', 'Distancia en el proyecto', 'Lectura', 'Estado'], N.aplicacion), nota(N.efecto_territorial, 'alerta'),
    h('details', { class: 'mas' }, h('summary', {}, 'Categorías de predios'), tabla(['Predio avícola', 'Aves'], N.categorias_aves), tabla(['Granja porcina', 'Escala'], N.categorias_cerdos))));
  const carta = A.consulta.split('\n').filter(l => l.startsWith('>')).map(l => l.replace(/^>\s?/, '')).join('\n');
  main.append(seccion('Consulta formal a Agrocalidad', 'Texto para firmar. Los corchetes los completa la Orden.', h('pre', { style: 'white-space:pre-wrap;font:15px/1.55 var(--sans);background:#fff;border:1px solid var(--linea);border-radius:10px;padding:18px' }, carta),
    h('button', { class: 'btn sec no-print', onclick: async e => { try { await navigator.clipboard.writeText(carta); e.target.textContent = 'Texto copiado'; } catch (x) { } } }, 'Copiar el texto')));
  simulador(main, D);
}

function planta(A) {
  const s = 3.2, ox = 40, oy = 30, L = 90 * s, W = 12 * s, gap = 20 * s;
  let g = `<svg viewBox="0 0 ${ox * 2 + 3 * W + 2 * gap + 260} ${oy * 2 + L + 40}" role="img" aria-label="Planta esquemática de los tres galpones"><style>text{font:12px Public Sans,sans-serif;fill:#2b2b2b}.c{font-size:11px;fill:#5f5c54}</style>`;
  for (let k = 0; k < 3; k++) {
    const x = ox + k * (W + gap);
    g += `<rect x="${x - 1.2 * s}" y="${oy}" width="${W + 2.4 * s}" height="${L}" fill="#fff7ed" stroke="#fdba74" stroke-dasharray="3 3"/>`;
    for (let j = 0; j < 3; j++) g += `<rect x="${x}" y="${oy + j * 30 * s}" width="${W}" height="${30 * s}" fill="#fed7aa" stroke="#7c2d12"/><text x="${x + W / 2}" y="${oy + j * 30 * s + 15 * s}" text-anchor="middle" class="c">S${k * 3 + j + 1}</text>`;
    g += `<text x="${x + W / 2}" y="${oy + L + 18}" text-anchor="middle">Galpón ${k + 1}</text>`;
    if (k < 2) g += `<line x1="${x + W}" y1="${oy + L / 2}" x2="${x + W + gap}" y2="${oy + L / 2}" stroke="#2b2b2b" marker-end="url(#a)" marker-start="url(#a)"/><text x="${x + W + gap / 2}" y="${oy + L / 2 - 6}" text-anchor="middle" class="c">20 m</text>`;
  }
  const rx = ox + 3 * W + 2 * gap + 30;
  g += `<defs><marker id="a" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8z" fill="#2b2b2b"/></marker></defs>`;
  g += `<line x1="${ox - 20}" y1="${oy}" x2="${ox - 20}" y2="${oy + L}" stroke="#2b2b2b" marker-end="url(#a)" marker-start="url(#a)"/><text x="${ox - 24}" y="${oy + L / 2}" transform="rotate(-90 ${ox - 24} ${oy + L / 2})" text-anchor="middle" class="c">90 m en 3 secciones de 30 m</text>`;
  g += `<text x="${ox}" y="${oy - 10}" class="c">12 m de ancho útil · aleros de 1,2 m (punteado)</text>`;
  g += `<g transform="translate(${rx + 40},${oy + 30})"><line x1="0" y1="40" x2="0" y2="0" stroke="#2b2b2b" stroke-width="2" marker-end="url(#a)"/><text x="0" y="-6" text-anchor="middle">N</text><text x="0" y="58" text-anchor="middle" class="c">eje con ${A.terr.az}° de giro</text></g>`;
  g += `<g transform="translate(${rx + 40},${oy + 140})"><line x1="-40" y1="40" x2="0" y2="0" stroke="#2f6f9f" stroke-width="3" marker-end="url(#a)"/><text x="10" y="30" class="c">viento del sudoeste</text><text x="10" y="44" class="c">70 % de las horas</text></g>`;
  g += `<text x="${rx}" y="${oy + 230}" class="c">Superficie útil: 3 × 1.080 = 3.240 m²</text><text x="${rx}" y="${oy + 248}" class="c">Separación: 20 m (Res. 0286, 13.2.3 j)</text><text x="${rx}" y="${oy + 266}" class="c">Esquema preliminar, no apto para obra</text></svg>`;
  return g;
}
function corte(P) {
  return `<svg viewBox="0 0 640 230" role="img" aria-label="Corte transversal esquemático del galpón" style="margin-top:10px"><style>text{font:12px Public Sans,sans-serif;fill:#2b2b2b}.c{font-size:11px;fill:#5f5c54}</style>
  <line x1="40" y1="190" x2="600" y2="190" stroke="#8b5e3c" stroke-width="3"/>
  <polyline points="70,120 320,52 570,120" fill="none" stroke="#5c6f82" stroke-width="4"/>
  <line x1="110" y1="190" x2="110" y2="110" stroke="#8b5e3c" stroke-width="5"/><line x1="530" y1="190" x2="530" y2="110" stroke="#8b5e3c" stroke-width="5"/><line x1="320" y1="190" x2="320" y2="52" stroke="#8b5e3c" stroke-width="4"/>
  <rect x="104" y="178" width="12" height="12" fill="#b9b2a2"/><rect x="524" y="178" width="12" height="12" fill="#b9b2a2"/>
  <rect x="110" y="178" width="8" height="12" fill="#a8a29e"/><rect x="522" y="178" width="8" height="12" fill="#a8a29e"/>
  <line x1="114" y1="178" x2="114" y2="118" stroke="#2f6f9f" stroke-dasharray="3 3"/><line x1="526" y1="178" x2="526" y2="118" stroke="#2f6f9f" stroke-dasharray="3 3"/>
  <text x="320" y="44" text-anchor="middle" class="c">cumbrera ventilada · cubierta reflectante · 27 %</text>
  <text x="60" y="110" class="c">alero 1,2 m</text><text x="130" y="150" class="c">malla y cortina</text><text x="130" y="203" class="c">murete 40 cm · piso de hormigón 6 cm</text>
  <text x="560" y="150" class="c" text-anchor="end">2,6 m al alero</text><text x="320" y="222" text-anchor="middle">Corte esquemático: 12 m de ancho útil, ${fmt(P.techo_m2)} m² de cubierta por galpón</text></svg>`;
}

function simulador(main, D) {
  const A = D.avicola, P = A.pres;
  const def = { n: 3, ancho: 12, largo: 90, modo: 'medio', dens: 22, peso: 2.4, eng: 42, limp: 3, vac: 15, mort: 5, obra: 70, equipo: 30, conv: 434, costoAl: 520 };
  const v = { ...def };
  const campos = [['n', 'Galpones', 1, 6, 1], ['ancho', 'Ancho (m)', 8, 16, 1], ['largo', 'Largo (m)', 30, 120, 10], ['dens', 'Densidad fija (kg/m²)', 12, 32, .5], ['peso', 'Peso vivo (kg)', 1.8, 3.2, .1], ['eng', 'Días de engorde', 35, 50, 1],
    ['limp', 'Días de limpieza y desinfección', 1, 7, 1], ['vac', 'Días de vacío sanitario', 5, 30, 1], ['mort', 'Mortalidad (%)', 2, 12, .5], ['obra', 'Obra por m² (USD)', 20, 130, 1], ['equipo', 'Equipo por m² (USD)', 5, 40, 1],
    ['conv', 'Alimento por 100 pollitos (kg)', 330, 520, 2], ['costoAl', 'Costo del alimento (USD por t)', 350, 750, 5]];
  const ctrls = h('div', { class: 'grid g4' }), out = h('div');
  const modo = h('select', { 'aria-label': 'Densidad' }, h('option', { value: 'medio' }, 'Densidad por mes, clima medio'), h('option', { value: 'calido' }, 'Densidad por mes, año cálido'), h('option', { value: 'fija' }, 'Densidad fija'));
  modo.addEventListener('change', () => { v.modo = modo.value; calc(); });
  ctrls.append(h('label', { class: 'ctrl' }, 'Densidad', modo));
  const inputs = {};
  campos.forEach(([k, t, mi, ma, st]) => { const o = h('output', {}, fmt(v[k], st < 1 ? 1 : 0)), r = h('input', { type: 'range', min: mi, max: ma, step: st, value: v[k], 'aria-label': t }); inputs[k] = [r, o];
    r.addEventListener('input', () => { v[k] = +r.value; o.textContent = fmt(v[k], st < 1 ? 1 : 0); calc(); }); ctrls.append(h('label', { class: 'ctrl' }, h('span', {}, t, ' ', o), r)); });
  const reset = h('button', { class: 'btn sec', onclick: () => { Object.assign(v, def); modo.value = def.modo; campos.forEach(([k, , , , st]) => { inputs[k][0].value = v[k]; inputs[k][1].textContent = fmt(v[k], st < 1 ? 1 : 0); }); calc(); } }, 'Restaurar los valores del diseño');
  const calc = () => {
    const m2 = v.n * v.ancho * v.largo, ciclo = v.eng + v.limp + v.vac, ciclos = 365 / ciclo;
    const dm = v.modo === 'fija' ? v.dens : A.minimo[v.modo]['60'].d_media;
    const faen = m2 * ciclos * dm / v.peso, ing = faen / (1 - v.mort / 100), carne = faen * v.peso * 0.75;
    const sim = ing * v.eng / 365, inv = m2 * (v.obra + v.equipo + 5.1), alim = ing / 100 * v.conv / 1000, cAl = alim * v.costoAl;
    const cumple = ing >= 181550;
    const av = [];
    const dmax = v.modo === 'fija' ? v.dens : Math.max(...Object.values(A.dens[v.modo]));
    if (dmax > 25) av.push(['mal', 'Densidad por encima del máximo del manual Ross para galpones abiertos de clima cálido (20 a 25 kg/m²).']);
    if (v.modo === 'fija' && v.dens > 18) av.push(['med', 'Una densidad fija mayor de 18 kg/m² supera la banda de Ross para las épocas más calurosas si se mantiene todo el año.']);
    if (v.ancho > 12) av.push(['mal', 'Ross recomienda de 9 a 12 m de ancho para ventilación natural.']);
    if (v.vac < 14) av.push(['med', 'Agrocalidad considera óptimo un vacío sanitario de 14 a 30 días entre lotes.']);
    if (v.peso > 3) av.push(['mal', 'Ross no recomienda pasar de 3 kg de peso vivo en galpones abiertos sin control ambiental.']);
    if (v.peso / v.eng > 2.968 / 42 * 1.001) av.push(['med', 'El peso supera el objetivo de Ross 308 en buenas condiciones para esos días de engorde.']);
    if (v.mort < 4) av.push(['med', 'Mortalidad por debajo de la referencia del modelo para galpón abierto.']);
    if (v.largo > 99) av.push(['mal', 'Ninguna plataforma de más de 99 m de largo entra en el sitio sur-sudeste relevado.']);
    if (m2 > 3600 || (v.n > 3 && v.largo >= 60) || v.n > 4) av.push(['mal', 'El sitio relevado admite tres galpones de 12 × 90 m con 20 m de separación y como máximo una sección más con corte adicional.']);
    if (!av.length) av.push(['ok', 'La combinación está dentro de los límites incorporados. Igual necesita verificación veterinaria, térmica y estructural.']);
    out.innerHTML = '';
    out.append(h('div', { class: 'kpis' }, ...[[fmt(m2) + ' m²', 'Superficie útil'], [fmt(ciclos, 2), 'Ciclos por sección y año'], [fmt(sim), 'Aves simultáneas, promedio'], [fmt(ing), 'Pollitos ingresados por año'], [fmt(faen), 'Pollos faenados'],
      [fmt(carne / 1000, 1) + ' t', 'Carne en canal'], [usd(inv), 'Galpones, equipo y plataforma'], [fmt(alim) + ' t', 'Alimento por año'], [usd(cAl), 'Costo del alimento por año'], [pct(ing / 181550, 0), 'De la meta de 181.550 pollitos']].map(([a, b]) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, a), h('div', { class: 'kpi-l' }, b)))));
    av.forEach(([c, t]) => out.append(h('div', { class: 'aviso ' + c }, t)));
    out.append(h('p', { class: 'nota' }, cumple ? 'Alcanza la meta productiva.' : 'No alcanza la meta productiva.', ' Cálculo aritmético con la densidad media del período: no es un diseño viable por sí mismo.'));
  };
  main.append(seccion('Simulador avícola', 'Cambiá los parámetros técnicamente admisibles y mirá la superficie, la producción, la inversión y el alimento. Las advertencias usan el manual Ross, la Resolución 0286 y el encaje en el sitio.', ctrls, h('div', { class: 'fila' }, reset), out));
  calc();
}
