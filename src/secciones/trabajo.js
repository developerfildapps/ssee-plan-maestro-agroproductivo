import { h, fmt, usd, state, seccion, nota, tabla, sum } from '../util.js';
import { grafico, IMPLCOL } from '../charts.js';
import { IMPLS } from './comun.js';

export function render(main, { D }) {
  const i = state.impl, d = D.impl[i], A = d.anual, anios = D.meta.anios, r = d.resumen;
  main.append(h('div', { class: 'eyebrow' }, 'Trabajo y desarrollo humano'), h('h1', {}, 'El trabajo es un objetivo del proyecto'));
  main.append(h('p', { class: 'lede' }, 'El proyecto usa el trabajo de la Orden y contrata personas del lugar. La tecnología ayuda al trabajo: ventiladores, planta de alimento, frío. No se incorpora automatización para reemplazar trabajadores.'));
  const orden = A.jornales.map((x, k) => x - A.jor_contratados[k]);
  main.append(h('div', { class: 'kpis' }, ...[[fmt(r.jor), 'Jornales por año en régimen'], [fmt(r.jor - r.jorc), 'Jornales de la Orden'], [fmt(r.jorc), 'Jornales pagados'], [fmt(r.emp, 1), 'Puestos equivalentes pagados']].map(([a, b]) => h('div', { class: 'kpi' }, h('div', { class: 'kpi-v' }, a), h('div', { class: 'kpi-l' }, b)))));
  main.append(nota('Un puesto equivalente son 250 jornales por año. Los puestos son proyectados, no existentes. La Orden aporta hasta 25 personas, unos 6.250 jornales por año: su disponibilidad real no está verificada.'));
  const el = h('div', { class: 'chart' });
  main.append(seccion('Jornales por año', null, el));
  grafico(el, { aria: 'Jornales de la Orden y pagados por año', xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', name: 'jornales' }, series: [{ name: 'De la Orden', type: 'bar', stack: 'j', data: orden, color: '#6b7a3a' }, { name: 'Pagados', type: 'bar', stack: 'j', data: A.jor_contratados, color: '#b8913a' }] });
  const el2 = h('div', { class: 'chart alto' });
  const f = d.fichas.filter(x => x.jornales > 1).sort((a, b) => b.jornales - a.jornales);
  main.append(seccion('Jornales por actividad en régimen', null, el2));
  grafico(el2, { aria: 'Jornales por actividad', legend: { show: false }, grid: { left: 280 }, xAxis: { type: 'value', name: 'jornales' }, yAxis: { type: 'category', data: f.map(x => x.n).reverse() }, series: [{ type: 'bar', data: f.map(x => x.jornales).reverse(), color: '#1f3d2b' }] });
  const el3 = h('div', { class: 'chart' });
  main.append(seccion('Puestos pagados en las cuatro implementaciones', 'Jornales pagados de cada año divididos por 250.', el3));
  grafico(el3, { aria: 'Puestos pagados por implementación', xAxis: { type: 'category', data: anios }, yAxis: { type: 'value', name: 'puestos' }, series: IMPLS.map(x => ({ name: `${x} · ${D.impl[x].corto}`, type: 'line', color: IMPLCOL[x], symbol: 'none', data: D.impl[x].anual.jor_contratados.map(j => +(j / 250).toFixed(1)) })) });
  main.append(seccion('Dónde está el trabajo', null, tabla(['Tipo de trabajo', 'Detalle'], [['Granja', 'Crianza de pollos y cerdos, ordeño, estanques, apiario'], ['Agroindustria', `Faena de pollos (unos ${fmt(D.avicola.conj.faena.puestos)} puestos en día de faena), despiece, chacinados, quesería, preservado de caña, planta de alimento`],
    ['Cultivos', 'Maíz, huerta, frutales, café, cacao, guadua'], ['Construcción', `Obras de la cuadrilla de la Orden; en galpones de caña, unos ${fmt(D.avicola.pres.jornales_total)} jornales por galpón`], ['Comercial', 'Toma de pedidos, armado y reparto'], ['Administración', 'Coordinación, registros y trámites']])));
}
