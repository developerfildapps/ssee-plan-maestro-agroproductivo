import { h, fmt, usd, usdS, pct, state, seccion, nota, tabla, kpi, sum } from '../util.js';
import { grafico, ejeUSD } from '../charts.js';
import { IMPLS, tag } from './comun.js';

const PARTES = [['autoconsumo', 'Consumo del seminario', '#b8913a'], ['transformacion', 'Transformación propia', '#2f6f9f'], ['uso_interno', 'Uso interno', '#8b5e3c'],
  ['venta_red', 'Venta por la red comercial', '#1f3d2b'], ['venta_otros', 'Venta a otros compradores', '#3f7a5a'], ['merma', 'Merma', '#a7a08a']];
const USO_TXT = { leche: 'cría de los terneros', cana: 'obra de galpones', canap: 'obra de galpones', maiz: 'alimento de los animales' };
const USO_ESP = 'compostera: lo que la red comercial no coloca en el año';
const TRANS_TXT = { leche: 'queso', cerdo: 'chacinados', cana: 'caña preservada', manic: 'maní procesado' };
let prodSel = 'leche';

export function render(main, { D }) {
  const i = state.impl, y = state.anio, k = y - 2027, im = D.impl[i], M = im.matriz, P = D.productos;
  const nom = p => p === 'maiz' ? 'Maíz' : (P[p] || {}).n || p;
  const uni = p => p === 'maiz' ? 'kg' : (P[p] || {}).u_txt || '';
  const lista = Object.keys(M.fis).filter(p => Math.max(...M.fis[p].produccion) > 0.5).sort((a, b) => sum(M.eco[b].aporte.slice(15)) - sum(M.eco[a].aporte.slice(15)));
  if (!lista.includes(prodSel)) prodSel = lista[0];

  main.append(h('div', { class: 'eyebrow' }, 'La producción'), h('h1', {}, 'Destino de la producción'));
  main.append(h('p', { class: 'lede' }, 'Cada producto tiene un destino: la casa, una planta propia, un uso interno, la venta o una merma. Nada queda sin destino. La casa consume primero, según la población del seminario de cada año. Cuando la población crece, sube lo que consume la casa y baja lo que se vende.'));
  main.append(nota(`Implementación ${i} · ${im.nombre}, año ${y}. El año y la implementación se cambian arriba. Las cantidades van en la unidad de cada producto.`));

  // ---- un producto a lo largo de los años
  const sel = h('select', { 'aria-label': 'Producto' }, ...lista.map(p => h('option', { value: p, selected: p === prodSel ? true : null }, nom(p))));
  sel.addEventListener('change', () => { prodSel = sel.value; main.innerHTML = ''; render(main, { D }); });
  const f = M.fis[prodSel], e = M.eco[prodSel], nec = (M.dem[prodSel] || 0) * M.pe[k];
  const kp = [[`${fmt(f.produccion[k])}`, `Producción de ${y}, ${uni(prodSel)}`], [fmt(nec), `Necesidad del seminario en ${y}`], [fmt(f.autoconsumo[k]), 'Consumo del seminario'],
    [fmt(f.transformacion[k]), TRANS_TXT[prodSel] ? `A ${TRANS_TXT[prodSel]}` : 'Transformación propia'], [fmt(f.uso_interno[k]), USO_TXT[prodSel] ? `Uso interno: ${USO_TXT[prodSel]}` : D.agro.especies[prodSel] ? `Uso interno: ${USO_ESP}` : 'Uso interno'],
    [fmt(f.venta[k]), 'Venta'], [fmt(f.merma[k]), 'Merma'], [fmt(f.diferencia[k]), 'Sin destino'],
    [usd(e.facturacion[k]), 'Facturación'], [usd(e.ahorro[k]), 'Consumo valuado: ahorro de compras'], [usd(e.aporte[k]), 'Aporte económico del producto']];
  const el = h('div', { class: 'chart' });
  main.append(seccion('Un producto a lo largo de los años', 'Barras: destino de la producción de cada año. Línea: lo que necesita el seminario con su población de ese año. La casa consume hasta su necesidad y el resto va a las plantas, a la venta o a la merma.',
    h('div', { class: 'fila' }, h('span', { class: 'nota', style: 'margin:0' }, 'Producto:'), sel), h('div', { class: 'kpis' }, ...kp.map(([a, b]) => kpi(a, b))), el));
  grafico(el, { aria: `Destino de ${nom(prodSel)} por año`, legend: {}, xAxis: { type: 'category', data: D.meta.anios }, yAxis: { type: 'value', name: uni(prodSel) },
    series: [...PARTES.filter(([key]) => Math.max(...f[key]) > 0.5).map(([key, n, c]) => ({ name: n, type: 'bar', stack: 'd', data: f[key], color: c })),
      ...(M.dem[prodSel] ? [{ name: 'Necesidad del seminario', type: 'line', data: M.pe.map(x => x * M.dem[prodSel]), color: '#9b3b2f', symbol: 'none', lineStyle: { type: 'dashed' } }] : [])] });

  // ---- matriz física del año
  const fil = lista.filter(p => M.fis[p].produccion[k] + M.fis[p].entradas[k] > 0.5).map(p => { const g = M.fis[p]; return [nom(p), uni(p), fmt(g.produccion[k]), fmt(g.entradas[k]), fmt(g.autoconsumo[k]), fmt(g.transformacion[k]), fmt(g.uso_interno[k]), fmt(g.venta[k]), fmt(g.merma[k]), fmt(g.existencias[k]), fmt(g.diferencia[k], 1)]; });
  main.append(seccion(`Matriz física de ${y}`, 'Producción + entradas autorizadas = consumo del seminario + transformación + uso interno + venta + merma + variación de existencias. La última columna es lo que quedaría sin destino y vale cero en todos los productos y años.',
    tabla(['Producto', 'Unidad', 'Producción', 'Entradas', 'Casa', 'Transformación', 'Uso interno', 'Venta', 'Merma', 'Existencias', 'Sin destino'], fil, { num: [2, 3, 4, 5, 6, 7, 8, 9, 10], ordenable: true }),
    nota('Casa: consumo del seminario. Entradas: maíz comprado para el alimento y caña comprada para la obra. Existencias: variación de un año al otro, que es cero porque los perecederos se consumen o se venden en el año y el grano se guarda dentro del año. Solo figuran los productos con producción en el año elegido.')));

  // ---- conciliación económica del año
  const C = M.comunes, ef = lista.filter(p => Math.abs(M.eco[p].facturacion[k]) + Math.abs(M.eco[p].ahorro[k]) + Math.abs(M.eco[p].costos[k]) > 0.5).map(p => { const x = M.eco[p]; return [nom(p), usd(x.facturacion[k]), usd(x.ahorro[k]), usd(x.costos[k]), usd(x.margen[k]), usd(x.aporte[k])]; });
  const tot = key => sum(lista.map(p => M.eco[p][key][k]));
  const com = [['Teca de lindero', usd(C.teca[k]), '', '', usd(C.teca[k]), usd(C.teca[k])], ['Sistema comercial: logística, locales, incobrables y gastos de venta', '', '', usd(C.canales[k]), usdS(-C.canales[k]), usdS(-C.canales[k])], ['Crédito a clientes y stock comercial', '', '', usd((C.ctc || [])[k] || 0), usdS(-((C.ctc || [])[k] || 0)), usdS(-((C.ctc || [])[k] || 0))],
    ['Nitrógeno del estiércol que reemplaza fertilizante', '', '', usdS(C.credito_N[k]), usdS(-C.credito_N[k]), usdS(-C.credito_N[k])], ['Mano de obra contratada', '', '', usd(C.mano_obra[k]), usdS(-C.mano_obra[k]), usdS(-C.mano_obra[k])],
    ['Estructura y coordinación', '', '', usd(C.estructura[k]), usdS(-C.estructura[k]), usdS(-C.estructura[k])], ['Inversión y reposición', '', '', usd(C.inversion[k]), usdS(-C.inversion[k]), usdS(-C.inversion[k])]];
  const apTot = tot('aporte') + C.teca[k] - C.canales[k] - C.otras_actividades[k] - C.credito_N[k] - C.mano_obra[k] - C.estructura[k] - C.inversion[k] - ((C.ctc || [])[k] || 0);
  main.append(seccion(`Conciliación económica de ${y}`, 'Costos de cada producto: insumos de sus actividades con imprevistos, maíz y acondicionamiento. La materia prima propia que se transforma lleva su costo al producto transformado y no se factura. Los costos comunes se restan una sola vez.',
    tabla(['Producto', 'Facturación', 'Consumo valuado', 'Costos directos', 'Margen monetario', 'Aporte económico'],
      [...ef, ...com.map(r => Object.assign(r, { _cls: 'mute' })), Object.assign(['<b>Aporte del año</b>', `<b>${usd(tot('facturacion') + C.teca[k])}</b>`, `<b>${usd(tot('ahorro'))}</b>`, '', '', `<b>${usd(apTot)}</b>`], { _cls: 'total' })],
      { num: [1, 2, 3, 4, 5], ordenable: false }),
    nota(`Aporte del año en el modelo: ${usd(im.anual.aporte[k])}. Diferencia de la conciliación: ${usd(apTot - im.anual.aporte[k], 2)}.`)));

  // ---- antes y después en las implementaciones
  const ab = IMPLS.map(x => { const a = D.impl[x].antes_destino, r = (D.impl[x].hist || D.impl[x]).resumen;
    return [`<span class="impl-tag i${x.toLowerCase()}" aria-hidden="true">${x}</span>${(D.impl[x].hist || D.impl[x]).corto}`, usdS(r.ventas - a.ventas), usdS(r.costos_reg - a.costos), usdS(r.caja - a.caja), usdS(r.aporte - a.aporte),
      usdS(r.ext - a.ext), pct(r.cobertura), `${a.anio100 || 'no llega'} → ${r.anio100 || 'no llega'}`, fmt(r.jornales_reg - a.jornales)]; });
  main.append(seccion('Qué cambió con la corrección de destinos', 'Historial de la versión del 11/12/2026: diferencias en régimen, promedio de 2042 a 2051, frente a la versión publicada antes de esta corrección. Las escalas, las superficies, las obras y los calendarios no cambian.',
    tabla(['Implementación', 'Facturación', 'Costos', 'Flujo monetario', 'Aporte', 'Efectivo externo', 'Cobertura', 'Año del 100 %', 'Jornales'], ab, { num: [1, 2, 3, 4, 5, 6, 8] }),
    nota('El ahorro alimentario no cambia: el consumo de la casa sigue la misma población. Jornales: diferencia por año en régimen.')));

  // ---- productos que quedaban sin destino
  main.append(seccion('Productos que quedaban sin destino', 'Antes de esta corrección el modelo dejaba estas cantidades sin destino en algunos años. Hoy cada una tiene el destino de la última columna.',
    tabla(['Producto', 'Implementación', 'Años', 'Período', 'Máximo de un año', 'Total 2027-2046', 'Destino asignado'],
      D.destinos.incons.flatMap(c => c.por_impl.map((x, j) => [j ? '' : c.n, x.impl, fmt(x.anios), `${x.desde} a ${x.hasta}`, `${fmt(x.maximo)} ${c.u}`, `${fmt(x.total)} ${c.u}`, j ? '' : c.destino])), { num: [2, 4, 5] })));

  // ---- ventas condicionadas
  const cn = IMPLS.map(x => { const c = D.impl[x].condicionado; return [`<span class="impl-tag i${x.toLowerCase()}" aria-hidden="true">${x}</span>${D.impl[x].corto}`, usd(c.total.pollo_mayorista), usd(c.total.legumbres), usd(c.total.mani_cascara), usd(sum(Object.values(c.reg)))]; });
  main.append(seccion('Ventas condicionadas a conseguir compradores', 'Están en la proyección y no tienen comprador confirmado. Si no se consiguen, el pollo se ajusta con menos lotes en esos años, las legumbres quedan para la casa y el maní en cáscara se guarda como semilla. Validación V9.',
    tabla(['Implementación', 'Pollo mayorista', 'Legumbres', 'Maní en cáscara', 'Por año en régimen'], cn, { num: [1, 2, 3, 4] }), nota('Pollo, legumbres y maní: facturación sumada de 2027 a 2046. Última columna: promedio anual de 2042 a 2046.')));

  // ---- parámetros nuevos
  main.append(seccion('Parámetros que faltaban', 'Cada uno es modificable en la base de parámetros del modelo (P14).',
    tabla(['Parámetro', 'Valor', 'Unidad', 'Clase', 'Origen'], D.destinos.param.map(x => [x.n, x.v === null ? 'ver origen' : fmt(x.v, Number.isInteger(x.v) ? 0 : 2), x.u, x.clase, x.f]), { num: [1] })));

  // ---- subproductos
  const SB = M.sub || {};
  main.append(seccion(`Subproductos de ${y}`, 'Estimados con coeficientes técnicos. Tienen destino y no se facturan.',
    tabla(['Subproducto', 'Cantidad', 'Destino', 'Nota'], Object.values(SB).map(s => [s.n, `${fmt(s.cantidad[k])} ${s.u}`, s.destino, s.nota]), { num: [1] })));
  main.append(seccion('Reglas de destino', null, h('ul', {}, ...D.destinos.reglas.map(t => h('li', {}, t)))));
  main.append(seccion('Pendiente de validar', null, h('ul', {}, ...D.destinos.pendientes.map(t => h('li', {}, t)))));
}

export function actualiza(st, p, ctx) { ctx.main.innerHTML = ''; render(ctx.main, ctx); }
