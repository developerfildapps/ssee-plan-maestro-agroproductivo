import { h, fmt, usd, state, seccion, nota, tabla, sum } from '../util.js';
import { grafico, IMPLCOL } from '../charts.js';
import { IMPLS } from './comun.js';

export function render(main, { D }) {
  const i = state.impl, d = D.impl[i], anios = D.meta.anios;
  main.append(h('div', { class: 'eyebrow' }, 'Trabajo y desarrollo humano'), h('h1', {}, 'El trabajo es un objetivo del proyecto'));
  main.append(h('p', { class: 'lede' }, 'El proyecto usa el trabajo de la Orden y contrata personas del lugar. La tecnología ayuda al trabajo: ventiladores, planta de alimento, frío. No se incorpora automatización para reemplazar trabajadores.'));
  const T = d.trabajo, y = state.anio, k = y - 2027;
  main.append(h('div', { class: 'kpis' }, ...[[fmt(T.reg.jornales + T.reg.adm_total), 'Jornales por año en régimen, con administración'], [fmt(T.reg.orden + Math.min(T.reg.adm_total, T.adm_orden)), 'Jornales de la Orden'],
    [fmt(T.reg.contratados + T.reg.adm_pagada), 'Jornales pagados'], [fmt(T.reg.puestos_pagados, 1), 'Puestos pagados equivalentes'], [fmt(T.reg.puestos_totales, 1), 'Puestos totales equivalentes']].map(([a, b]) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, a), h('div', { class: 'kpi-l' }, b)))));
  main.append(nota(`Valores de régimen, promedio de 2042 a 2051. Un puesto equivalente son 250 jornales por año: los puestos pagados suman los jornales contratados de campo y planta y la administración que excede los ${fmt(T.adm_orden)} jornales que cubre la Orden. Los puestos son proyectados, no existentes. La Orden aporta hasta 25 personas, unos 6.250 jornales por año: su disponibilidad real no está verificada.`));
  const el = h('div', { class: 'chart' });
  main.append(seccion('Jornales por año', 'Campo, granjas y planta, más administración.', el));
  const admOrden = T.adm_total.map((x, j) => x - T.adm_pagada[j]);
  grafico(el, { aria: 'Jornales de la Orden y pagados por año', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', name: 'jornales' }, series: [
    { name: 'De la Orden, producción', type: 'bar', stack: 'j', data: T.orden, color: '#6b7a3a' }, { name: 'De la Orden, administración', type: 'bar', stack: 'j', data: admOrden, color: '#a3ad7a' },
    { name: 'Pagados, producción', type: 'bar', stack: 'j', data: T.contratados, color: '#b8913a' }, { name: 'Pagados, administración', type: 'bar', stack: 'j', data: T.adm_pagada, color: '#dcc690' }] });
  const el2 = h('div', { class: 'chart alto' });
  const f = Object.entries(d.econ_act).map(([a, e]) => ({ n: (D.actividades.find(x => x.a === a) || {}).n || a, reg: e.reg.jornales, anio: e.anual.jornales[k] || 0 })).filter(x => x.reg > 1 || x.anio > 1).sort((a, b) => b.reg - a.reg);
  main.append(seccion('Jornales por actividad', `Barras oscuras: régimen. Barras claras: año ${y}. Incluye los jornales de operación y los de obra de la Orden de ese año. La administración no se asigna a actividades.`, el2));
  grafico(el2, { aria: 'Jornales por actividad', legend: {}, grid: { left: 260 }, xAxis: { type: 'value', name: 'jornales' }, yAxis: { type: 'category', data: f.map(x => x.n).reverse(), axisLabel: { width: 250, overflow: 'truncate' } },
    series: [{ name: 'Régimen', type: 'bar', data: f.map(x => x.reg).reverse(), color: '#1f3d2b' }, { name: `Año ${y}`, type: 'bar', data: f.map(x => x.anio).reverse(), color: '#b8c4a0' }] });
  const el3 = h('div', { class: 'chart' });
  main.append(seccion('Puestos pagados en las tres implementaciones', 'Jornales pagados de producción y administración de cada año, divididos por 250.', el3));
  grafico(el3, { aria: 'Puestos pagados por implementación', legend: {}, xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', name: 'puestos' }, series: IMPLS.map(x => ({ name: `${x} · ${D.impl[x].corto}`, type: 'line', color: IMPLCOL[x], symbol: 'none', data: D.impl[x].trabajo.puestos_pagados })) });
  main.append(seccion('Dónde está el trabajo', null, tabla(['Tipo de trabajo', 'Detalle'], [['Granja', 'Crianza de pollos y cerdos, ordeño, estanques, apiario'], ['Agroindustria', `Faena de pollos (unos ${fmt(D.avicola.conj.faena.puestos)} puestos en día de faena), despiece, chacinados, quesería, preservado de caña, planta de alimento`],
    ['Cultivos', 'Maíz, huerta, frutales, café, cacao, guadua'], ['Construcción', `Obras de la cuadrilla de la Orden; en galpones de caña, unos ${fmt(D.avicola.pres.jornales_total)} jornales por galpón`], ['Comercial', 'Responsable comercial, vendedores, facturación y cobranza, chofer, ayudante, encargados y vendedores de local'], ['Administración', 'Coordinación, registros y trámites']])));
}

export function actualiza(st, p, ctx) { ctx.main.innerHTML = ''; render(ctx.main, ctx); }
