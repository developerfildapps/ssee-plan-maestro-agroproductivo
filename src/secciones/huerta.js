import { h, fmt, usd, usdS, pct, state, seccion, nota, tabla, kpi, sum, cert, MES3 } from '../util.js';
import { grafico, ejeUSD, COL, SERIE } from '../charts.js';
import { IMPLS } from './comun.js';

// Huerta y frutales por especie (11/12/2026): diseño, calendario, producción, precios, destinos y comparación con la versión anterior
const TAREAS = [['preparacion', 'Preparación del suelo'], ['plantacion', 'Plantación de reposición'], ['siembra', 'Siembra'], ['trasplante', 'Trasplante'], ['fertilizacion', 'Fertilización'], ['riego', 'Riego'],
  ['fitosanitario', 'Monitoreo y control sanitario'], ['poda', 'Poda'], ['cosecha', 'Cosecha'], ['incorporacion', 'Incorporación del abono verde'], ['rotacion', 'Rotación al ciclo siguiente'], ['comercializacion', 'Venta a verdulerías, tiendas, restaurantes y locales propios']];
let espSel = 'tomate';
// precio de venta al comercio: hipótesis pura (clase G) o hipótesis apoyada en un precio publicado
const claseCert = c => c === 'G' ? cert('hipotesis') : h('span', { class: 'cert cert-referencia', title: 'Precio al comercio estimado a partir de un precio publicado' }, 'Con fuente');
const PAL = { tomate: '#b3362b', pimiento: '#d0801e', pepino: '#2f7d4a', cebolla: '#7b3f8c', zapallo: '#c9a227', camote: '#8b5e3c', berenjena: '#4b3a73', acelga: '#5d8f2e', lechuga: '#9cc15a',
  cilantro: '#1d7a78', aromaticas: '#5c6f82', caupi: '#cfc7ae', naranja: '#e07b1a', mandarina: '#f0a33a', limon: '#a3bf3c', aguacate: '#3d5a2a', guanabana: '#6c8f6a', papaya: '#d9573a', maracuya: '#7a4a8c' };
const CLARO = new Set(['lechuga', 'caupi', 'mandarina', 'limon', 'zapallo']);
const colEsp = (E, e) => PAL[e] || SERIE[Object.keys(E).indexOf(e) % SERIE.length];
const mon = v => v < 0 ? `−USD ${fmt(-v)}` : usd(v);

function calendario(filas) {
  const t = h('table', { class: 'tabla cal' });
  t.append(h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, 'Tarea'), ...MES3.map(m => h('th', { scope: 'col', class: 'm' }, m)))));
  const tb = h('tbody');
  filas.forEach(([n, meses, nota_]) => tb.append(h('tr', {}, h('th', { scope: 'row' }, n, nota_ ? h('span', { class: 'cal-n' }, ' ' + nota_) : null),
    ...MES3.map((m, j) => h('td', { class: meses.includes(j + 1) ? 'on' : '', 'aria-label': meses.includes(j + 1) ? `${n}: ${m}` : null }, meses.includes(j + 1) ? '●' : '')))));
  t.append(tb);
  return h('div', { class: 'tabla-wrap', tabindex: '0', role: 'region', 'aria-label': 'Calendario mensual' }, t);
}

export function render(main, { D }) {
  const i = state.impl, y = state.anio, k = y - 2027, im = D.impl[i], M = im.matriz, AG = D.agro, E = AG.especies, H = AG.huerta, F = AG.frutales, ag = im.agro;
  const huertaE = Object.keys(E).filter(e => E[e].g === 'huerta'), frutaE = Object.keys(E).filter(e => E[e].g === 'fruta');
  const R = 15, reg = e => ag.especies[e] || {}, fruHa = ag.fru_ha[R], hueHa = Math.max(...ag.hue_ha);
  if (!E[espSel]) espSel = 'tomate';
  const tot = (lst, key) => sum(lst.map(e => reg(e)[key] || 0));

  main.append(h('div', { class: 'eyebrow' }, 'La producción'), h('h1', {}, 'Huerta y frutales'));
  main.append(h('p', { class: 'lede' }, `La huerta de ${fmt(H.m2)} m² rota once especies en sectores con siembras escalonadas. El área de frutales lleva siete especies con su marco, su curva de producción y sus meses de cosecha. Cada especie tiene precio, merma, acondicionamiento y consumo de la casa mes a mes. La casa come primero; lo que no consume en el mes se vende por la red comercial y lo que la red no coloca va a la compostera.`));
  main.append(nota(`Implementación ${i} · ${im.nombre}. Régimen: promedio de 2042 a 2046. Las superficies, las escalas y las obras son las aprobadas; cambian la composición por especie y sus parámetros. ${cert('proyectado').outerHTML} cifra calculada por el modelo · ${claseCert('E').outerHTML} precio estimado con un precio publicado · ${cert('hipotesis').outerHTML} supuesto a validar.`));

  const kp = [[`${fmt(H.m2)} m²`, 'Superficie física de la huerta'], [`${fmt(H.sembrada_m2)} m²`, 'Superficie sembrada acumulada en el año, con el abono verde'], [`${fmt(fruHa, 2)} ha`, 'Frutales en régimen'],
    [`${fmt(tot(huertaE, 'prod') / 1000, 1)} t`, 'Hortalizas por año en régimen'], [`${fmt(tot(frutaE, 'prod') / 1000, 1)} t`, 'Fruta por año en régimen'],
    [usd(tot([...huertaE, ...frutaE], 'fact')), 'Facturación agrícola por año'], [usd(tot([...huertaE, ...frutaE], 'ahorro')), 'Consumo de la casa valuado por año'], [usd(tot([...huertaE, ...frutaE], 'margen')), 'Margen monetario agrícola por año']];
  main.append(h('div', { class: 'kpis' }, ...kp.map(([a, b]) => kpi(a, b))));

  // ---- matriz por especie
  const filasH = huertaE.map(e => {
    const cic = E[e].ciclos, m2 = sum(cic.map(c => c.m2)), x = reg(e), dens = cic[0] ? cic[0].dens : null;
    return [`${E[e].n}`, `${fmt(m2)} m²`, dens ? `${fmt(dens * m2)} plantas` : 'a chorrillo', fmt(cic.length), `${fmt(E[e].kg_diseno / Math.max(m2, 1), 2)} kg/m²`, fmt(x.prod), fmt(x.casa), fmt(x.venta), fmt(x.merma),
      `${usd(E[e].pv, 2)} ${claseCert(E[e].clase).outerHTML}`, usd(x.costos), mon(x.margen)];
  });
  const filasF = F.especies.map(f => {
    const x = reg(f.e), arb = f.plantas_ha * fruHa;
    return [f.n, `${fmt(f.share * fruHa, 2)} ha`, `${fmt(arb)} plantas`, f.vida <= 3 ? 'continua' : '1', f.kg_arbol ? `${fmt(f.kg_arbol)} kg/planta` : `${fmt(f.pico, 0)} t/ha pico`, fmt(x.prod), fmt(x.casa), fmt(x.venta), fmt(x.merma),
      `${usd(E[f.e].pv, 2)} ${claseCert(E[f.e].clase).outerHTML}`, usd(x.costos), mon(x.margen)];
  });
  const totF = [...huertaE, ...frutaE];
  main.append(seccion('Matriz de cultivos', `Implementación ${i}, régimen. Producción, consumo de la casa, venta y merma en kg por año. Precio de venta directa por kg. Costos: insumos, imprevistos y acondicionamiento de la especie; la mano de obra y los canales se cuentan aparte. Margen: facturación menos esos costos.`,
    tabla(['Cultivo', 'Superficie', 'Plantas o densidad', 'Ciclos anuales', 'Rendimiento', 'Producción anual', 'Autoconsumo', 'Venta', 'Merma', 'Precio', 'Costos', 'Margen'],
      [Object.assign(['<b>Huerta</b>', `<b>${fmt(H.m2)} m² físicos</b>`, '', '', '', '', '', '', '', '', '', ''], { _cls: 'mute' }), ...filasH,
        Object.assign(['<b>Frutales</b>', `<b>${fmt(fruHa, 2)} ha</b>`, '', '', '', '', '', '', '', '', '', ''], { _cls: 'mute' }), ...filasF,
        Object.assign(['<b>Total</b>', '', '', '', '', `<b>${fmt(tot(totF, 'prod'))}</b>`, `<b>${fmt(tot(totF, 'casa'))}</b>`, `<b>${fmt(tot(totF, 'venta'))}</b>`, `<b>${fmt(tot(totF, 'merma'))}</b>`, '', `<b>${usd(tot(totF, 'costos'))}</b>`, `<b>${usd(tot(totF, 'margen'))}</b>`], { _cls: 'total' })],
      { num: [3, 5, 6, 7, 8, 10, 11], cls: 'matriz' }),
    nota(`Huerta: superficie sembrada en el año y plantas según el marco de cada especie, que figura en su ficha. Frutales: superficie y plantas en régimen; papaya y maracuyá cosechan todo el año y se renuevan por tercios. La huerta ocupa ${fmt(H.m2)} m² físicos (${fmt(hueHa, 2)} ha aprobadas). La superficie sembrada acumulada, ${fmt(H.sembrada_m2)} m², cuenta cada ciclo por separado e incluye el caupí de abono verde. El sector de semillero y compost, de 180 m², no se siembra. Yuca, plátano y fréjol tienen superficie propia y no figuran acá. Marcos de plantación, rendimientos y coeficientes de trabajo: hipótesis de referencia para ladera con riego.`)));

  // ---- mapa de sectores de la huerta
  const cel = (s, m) => { const c = s.ciclos.find(c => c.campo.includes(m)); if (!c) return h('td', { class: 'vacio' }, '');
    const col = colEsp(E, c.e), cos = c.cosecha.includes(m);
    return h('td', { class: 'sec' + (cos ? ' cos' : ''), style: `background:${col};color:${CLARO.has(c.e) ? '#1c1c1c' : '#fff'}`, title: `${c.n}${cos ? ' · cosecha' : ''}`, 'aria-label': `${MES3[m - 1]}: ${c.n}${cos ? ', cosecha' : ''}` }, c.e === 'caupi' ? 'av' : E[c.e].n.slice(0, 3).toLowerCase()); };
  const tm = h('table', { class: 'tabla mapa-sec' });
  tm.append(h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, 'Sector'), h('th', { scope: 'col', class: 'n' }, 'm²'), ...MES3.map(m => h('th', { scope: 'col', class: 'm' }, m)))));
  const tbm = h('tbody'); H.sectores.forEach(s => tbm.append(h('tr', {}, h('th', { scope: 'row' }, `${s.id} · ${s.n}`), h('td', { class: 'n' }, fmt(s.m2)), ...(s.ciclos.length ? MES3.map((_, j) => cel(s, j + 1)) : [h('td', { class: 'vacio', colspan: '12' }, 'semillero, compost, lavado y acopio todo el año')]))));
  tm.append(tbm);
  main.append(seccion('Mapa de sectores de la huerta', 'Cada fila es un sector dentro de las 0,23 ha. Cada celda muestra el cultivo que ocupa el sector ese mes; el borde marca los meses de cosecha. «av» es caupí de abono verde. El croquis es funcional: la ubicación de cada sector dentro de la huerta se replantea en el terreno.',
    h('div', { class: 'tabla-wrap', tabindex: '0', role: 'region', 'aria-label': 'Mapa de sectores' }, tm)));

  // ---- ficha de una especie
  const sel = h('select', { 'aria-label': 'Especie' }, h('optgroup', { label: 'Huerta' }, ...huertaE.map(e => h('option', { value: e, selected: e === espSel ? true : null }, E[e].n))),
    h('optgroup', { label: 'Frutales' }, ...frutaE.map(e => h('option', { value: e, selected: e === espSel ? true : null }, E[e].n))));
  sel.addEventListener('change', () => { espSel = sel.value; main.innerHTML = ''; render(main, { D }); });
  const e = espSel, es = E[e], x = reg(e), fr = F.especies.find(f => f.e === e), fis = M.fis[e], eco = M.eco[e];
  const ficha = [];
  if (es.g === 'huerta') {
    const m2 = sum(es.ciclos.map(c => c.m2));
    ficha.push(kpi(`${fmt(m2)} m²`, `Sembrados por año en ${es.ciclos.length} ${es.ciclos.length === 1 ? 'ciclo' : 'ciclos'}`), kpi(`${fmt(es.kg_diseno)} kg`, 'Producción por año con la huerta completa'));
  } else {
    ficha.push(kpi(`${fmt(fr.share * fruHa, 2)} ha`, `${fmt(fr.plantas_ha * fruHa)} plantas en marco de ${fr.marco}`), kpi(fr.kg_arbol ? `${fmt(fr.kg_arbol)} kg` : `${fmt(fr.pico, 0)} t/ha`, fr.kg_arbol ? 'Por planta adulta' : 'En el año de mayor producción'));
  }
  ficha.push(kpi(fmt(fis.produccion[k]), `Producción de ${y}, kg`), kpi(fmt(fis.autoconsumo[k]), 'Consumo de la casa'), kpi(fmt(fis.venta[k]), 'Venta por la red comercial'), kpi(fmt(fis.uso_interno[k]), 'A la compostera'), kpi(fmt(fis.merma[k]), 'Merma'),
    kpi(usd(eco.facturacion[k]), 'Facturación'), kpi(usd(eco.costos[k]), 'Costos de la especie'), kpi(mon(eco.margen[k]), 'Margen monetario'), kpi(usd(eco.ahorro[k]), 'Consumo valuado'));
  const elM = h('div', { class: 'chart' }), elY = h('div', { class: 'chart' });
  const tareas = es.g === 'huerta' ? TAREAS.filter(([t]) => t !== 'plantacion' && t !== 'poda').map(([t, n]) => [n, t === 'comercializacion' ? (x.venta_mes || []).map((v, j) => v > 0.5 ? j + 1 : 0).filter(Boolean) : [...new Set(es.ciclos.flatMap(c => (c.tareas || {})[t] || []))]]).filter(([, m]) => m.length)
    : TAREAS.filter(([t]) => ['plantacion', 'fertilizacion', 'riego', 'fitosanitario', 'poda', 'cosecha', 'comercializacion'].includes(t)).map(([t, n]) => [n, t === 'comercializacion' ? (x.venta_mes || []).map((v, j) => v > 0.5 ? j + 1 : 0).filter(Boolean) : fr.tareas[t] || [], t === 'plantacion' ? '(nuevas plantas y reposición)' : t === 'riego' ? '(de apoyo)' : '']).filter(([, m]) => m.length);
  const precios = tabla(['Precio', 'USD por kg', 'Uso en el modelo'], [['Productor o mayorista', usd(es.pprod, 2), 'Referencia, no usada: sin mayoristas supuestos'], ['Verdulerías, tiendas y restaurantes', usd(es.pv, 2), 'Precio al comercio'], ['Local propio', usd(es.pa, 2), 'Precio al consumidor; también valor del consumo de la casa']], { num: [1] });
  main.append(seccion(`Ficha de ${es.n.toLowerCase()}`, null,
    h('div', { class: 'fila' }, h('span', { class: 'nota', style: 'margin:0' }, 'Especie:'), sel), h('div', { class: 'kpis' }, ...ficha),
    h('h3', {}, 'Calendario de trabajo'), calendario(tareas),
    es.g === 'huerta' ? nota(`Sectores: ${es.ciclos.map(c => `${c.sector} (${fmt(c.m2)} m², ${c.trasplante ? `semillero en ${MES3[c.siembra - 1]} y trasplante en ${MES3[c.trasplante - 1]}` : `siembra en ${MES3[(c.siembra || c.campo[0]) - 1]}`}, cosecha ${c.cosecha.map(m => MES3[m - 1]).join('-')}, ${fmt(c.kg)} kg)`).join('; ')}. Riego en los meses en que la lluvia efectiva no cubre la demanda del cultivo.`)
      : nota(`Entrada en producción: ${fr.edad_prod === 0 ? 'en el primer año' : `desde el año ${fr.edad_prod + 1} de la planta`}. Vida productiva: ${fmt(fr.vida)} años${fr.vida <= 3 ? ', con un tercio del cultivo renovado cada año' : ''}. Costo de la planta: ${usd(fr.planta, 2)}. Insumos ${usd(fr.costo)} y ${fmt(fr.jor)} jornales por hectárea de la especie y por año.`),
    h('h3', {}, 'Destino mes a mes en régimen'), elM, h('h3', {}, 'Producción y destino por año'), elY,
    h('h3', {}, 'Precios y fuente'), precios, h('p', { class: 'nota', html: `${claseCert(es.clase).outerHTML} ${es.f} Clase de certeza: ${es.clase}. Estacionalidad: ${es.estac}. Merma comercial ${pct(es.merma, 0)} de lo que sale a la venta; acondicionamiento ${usd(es.acond, 2)} por kg; ${es.alm ? `conservación en la casa hasta ${es.alm} ${es.alm === 1 ? 'mes' : 'meses'} con 5 % de pérdida por mes` : 'se consume fresco, sin conservación en la casa'}. Demanda supuesta: ${fmt(es.dem, 1)} kg por persona y año en la casa. El mercado de cada localidad se dimensiona con ${fmt(es.q / 1000, 2)} kg por persona y año.` })));
  grafico(elM, { aria: `Destino mensual de ${es.n}`, legend: {}, xAxis: { type: 'category', data: MES3 }, yAxis: { type: 'value', name: 'kg' },
    series: [{ name: 'Consumo de la casa', type: 'bar', stack: 'm', data: x.casa_mes, color: COL.oro }, { name: 'Venta por la red comercial', type: 'bar', stack: 'm', data: x.venta_mes, color: COL.bosque },
      { name: 'Pérdida en la despensa', type: 'bar', stack: 'm', data: x.perdida_mes, color: COL.gris }, { name: 'Necesidad de la casa', type: 'line', data: x.dem_mes, color: COL.rojo, symbol: 'none', lineStyle: { type: 'dashed' } }] });
  grafico(elY, { aria: `Producción de ${es.n} por año`, legend: {}, xAxis: { type: 'category', data: D.meta.anios }, yAxis: { type: 'value', name: 'kg' },
    series: [{ name: 'Consumo de la casa', type: 'bar', stack: 'y', data: fis.autoconsumo, color: COL.oro }, { name: 'Venta', type: 'bar', stack: 'y', data: fis.venta, color: COL.bosque },
      { name: 'Compostera', type: 'bar', stack: 'y', data: fis.uso_interno, color: COL.tierra }, { name: 'Merma', type: 'bar', stack: 'y', data: fis.merma, color: COL.gris }] });

  // ---- cobertura mensual de la casa
  const elC = h('div', { class: 'chart' }), grupo = lst => MES3.map((_, j) => sum(lst.map(e => (reg(e).casa_mes || [])[j] || 0))), dem = lst => MES3.map((_, j) => sum(lst.map(e => (reg(e).dem_mes || [])[j] || 0)));
  main.append(seccion('Cobertura de la casa mes a mes', `Implementación ${i}, régimen. Kilos que la huerta y los frutales entregan a la casa cada mes frente a lo que necesita su población. En diciembre la casa está vacía. Los meses con brecha muestran dónde faltan siembras o especies.`, elC,
    nota(`Cobertura anual en régimen: hortalizas ${pct(sum(grupo(huertaE)) / Math.max(sum(dem(huertaE)), 1), 0)}, fruta ${pct(sum(grupo(frutaE)) / Math.max(sum(dem(frutaE)), 1), 0)} de la necesidad de la casa.`)));
  grafico(elC, { aria: 'Cobertura mensual de la casa', legend: {}, xAxis: { type: 'category', data: MES3 }, yAxis: { type: 'value', name: 'kg' },
    series: [{ name: 'Hortalizas a la casa', type: 'bar', data: grupo(huertaE), color: COL.bosque }, { name: 'Necesidad de hortalizas', type: 'line', data: dem(huertaE), color: COL.bosque, symbol: 'none', lineStyle: { type: 'dashed' } },
      { name: 'Fruta a la casa', type: 'bar', data: grupo(frutaE), color: COL.oro }, { name: 'Necesidad de fruta', type: 'line', data: dem(frutaE), color: COL.oro, symbol: 'none', lineStyle: { type: 'dashed' } }] });

  // ---- frutales: plan de plantación y curvas
  const elF = h('div', { class: 'chart' }), elK = h('div', { class: 'chart' });
  const nuevas = ag.fru_nuevas.map((v, j) => [D.meta.anios[j], v]).filter(([, v]) => v > 1e-3);
  main.append(seccion('Frutales: plantación, curvas y árboles existentes', `Implementación ${i}. Las plantaciones siguen el calendario aprobado: ${nuevas.map(([a, v]) => `${fmt(v, 2)} ha en ${a}`).join(', ')}. Cada hectárea nueva se reparte entre las siete especies con la proporción de la tabla. Papaya y maracuyá producen desde el primer año y se renuevan por tercios.`,
    tabla(['Especie', 'Parte del área', 'Marco', 'Plantas por ha de la especie', 'Entrada en producción', 'Producción adulta', 'Vida productiva', 'Meses de cosecha'],
      F.especies.map(f => [f.n, pct(f.share, 0), f.marco, fmt(f.dens), f.edad_prod === 0 ? 'primer año' : `año ${f.edad_prod + 1}`, f.kg_arbol ? `${fmt(f.kg_arbol)} kg por planta` : `${fmt(f.pico, 0)} t/ha en pico`, `${fmt(f.vida)} años`, f.cosecha.length === 12 ? 'todo el año' : f.cosecha.map(m => MES3[m - 1]).join(', ')]), { num: [3] }),
    elK, elF,
    nota(`${cert('pendiente').outerHTML} ${F.inventario.nota} Validación V11.`)));
  grafico(elK, { aria: 'Curva de producción por edad', legend: { type: 'scroll' }, xAxis: { type: 'category', name: 'Año de la planta', nameLocation: 'middle', nameGap: 28, data: Array.from({ length: 9 }, (_, j) => String(j + 1)) }, yAxis: { type: 'value', name: '% de la producción adulta', max: 1, axisLabel: { formatter: v => fmt(v * 100) } },
    series: F.especies.map(f => ({ name: f.n, type: 'line', data: Array.from({ length: 9 }, (_, j) => f.curva[Math.min(j, f.curva.length - 1)]), color: colEsp(E, f.e), symbol: 'none' })) });
  grafico(elF, { aria: 'Producción de fruta por especie y año', legend: { type: 'scroll' }, xAxis: { type: 'category', data: D.meta.anios }, yAxis: { type: 'value', name: 'kg' },
    series: frutaE.map(e => ({ name: E[e].n, type: 'bar', stack: 'f', data: M.fis[e] ? M.fis[e].produccion : [], color: colEsp(E, e) })) });

  // ---- agua y trabajo de la huerta
  const elA = h('div', { class: 'chart' });
  main.append(seccion('Agua y trabajo de la huerta', `Con la huerta completa. El riego sale del balance mensual: coeficiente del cultivo por evapotranspiración menos el 70 % de la lluvia, con 90 % de eficiencia de goteo. Los jornales incluyen preparación, siembra, labores, cosecha y el sector de semillero y compost. Total por año: ${fmt(H.jornales)} jornales y ${usd(H.insumos)} de insumos.`, elA));
  grafico(elA, { aria: 'Agua y jornales de la huerta por mes', legend: {}, xAxis: { type: 'category', data: MES3 }, yAxis: [{ type: 'value', name: 'm³ de riego' }, { type: 'value', name: 'jornales', splitLine: { show: false } }],
    series: [{ name: 'Riego, m³', type: 'bar', data: H.agua_mes, color: COL.agua }, { name: 'Jornales', type: 'line', yAxisIndex: 1, data: H.jor_mes, color: COL.tierra }] });

  // ---- especies evaluadas y no elegidas
  main.append(seccion('Especies evaluadas que no entran', null, tabla(['Especie', 'Motivo'], [...H.no_elegidas, ...F.no_elegidas].map(z => [z.n, z.por]))));

  // ---- antes y después
  const antesTxt = () => { const a = ag.antes.hort || {}, b = ag.antes.fruta || {}, S = (l, key) => sum(l.map(e => reg(e)[key] || 0));
    return `Implementación ${i}: con la misma superficie la huerta produce ${fmt(S(huertaE, 'prod') / 1000, 1)} t por año (antes ${fmt((a.prod || 0) / 1000, 1)} t) y la casa recibe ${fmt(S(huertaE, 'casa') / 1000, 1)} t (antes ${fmt((a.casa || 0) / 1000, 1)} t). La versión anterior daba por consumido en el año lo que se cosechaba en cualquier mes. Ahora la casa recibe solo lo que hay en cada mes y lo cosechado con la casa cubierta o vacía se vende. Los frutales dan ${fmt(S(frutaE, 'prod') / 1000, 1)} t (antes ${fmt((b.prod || 0) / 1000, 1)} t).`; };
  const fila = j => { const hj = D.impl[j].hist || D.impl[j], a = D.impl[j].agro.antes, r = hj.resumen, b = D.impl[j].antes_agro, s = hj.agro_especies || D.impl[j].agro.especies;
    const hE = Object.keys(s).filter(e => E[e].g === 'huerta'), fE = Object.keys(s).filter(e => E[e].g === 'fruta'), S = (l, key) => sum(l.map(e => s[e][key]));
    const ah = a.hort || {}, af = a.fruta || {};
    return [`<span class="impl-tag i${j.toLowerCase()}" aria-hidden="true">${j}</span>${hj.corto}`, `${fmt((ah.prod || 0) / 1000, 1)} → ${fmt(S(hE, 'prod') / 1000, 1)} t`, `${fmt((af.prod || 0) / 1000, 1)} → ${fmt(S(fE, 'prod') / 1000, 1)} t`,
      `${usd((ah.fact || 0) + (af.fact || 0))} → ${usd(S([...hE, ...fE], 'fact'))}`, `${mon((ah.margen || 0) + (af.margen || 0))} → ${mon(S([...hE, ...fE], 'margen'))}`, usdS(r.aporte - b.aporte), usdS(r.ext - b.ext), `${pct(b.cobertura)} → ${pct(r.cobertura)}`, fmt(r.jornales_reg - b.jornales)]; };
  main.append(seccion('Qué cambió frente a la versión anterior', 'Historial de la versión del 11/12/2026, implementaciones de entonces. Régimen. Antes: «hortalizas» a 30 t/ha y «fruta» a 8 t/ha con un precio promedio. Ahora: once hortalizas y siete frutales con sus parámetros. Aporte y efectivo externo incluyen también el efecto del suero en la ración porcina.',
    tabla(['Implementación', 'Hortalizas', 'Fruta', 'Facturación agrícola', 'Margen agrícola', 'Aporte', 'Efectivo externo', 'Cobertura', 'Jornales'], IMPLS.map(fila), { num: [5, 6, 8] }),
    nota(antesTxt())));
}

export function actualiza(st, p, ctx) { ctx.main.innerHTML = ''; render(ctx.main, ctx); }
